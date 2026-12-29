"""AI Analyzer Service: config persistence, image pattern/PBR analysis, and 3D model inspection."""

import base64
import json
import re
from pathlib import Path
from typing import Optional, List
import trimesh
from loguru import logger

from app.config import settings
from app.ai_analyzer.schemas import (
    AIProviderConfig,
    AIConfigResponse,
    AIProviderType,
    ConnectionTestRequest,
    ConnectionTestResult,
    ImageAnalysisResult,
    MaterialSpec,
    MeshStats,
    ModelAnalysisResult,
)
from app.ai_analyzer.providers import get_vision_provider, OllamaVisionProvider


ANALYSIS_PROMPT = """Sen uzman bir 3D Teknik Sanatçı ve PBR Materyal Analistisin.
Verilen görseli 3D model üretimi (Image-to-3D) açısından analiz et.
Yanıtını SADECE geçerli bir JSON objesi olarak ver (ekstra açıklama veya markdown dışında metin yazma).

JSON şeması:
{
  "object_category": "string (ör: mobilya, karakter, silah, araç, takı, mimari)",
  "summary": "string (Türkçe kısa özet)",
  "symmetry": "bilateral | radial | asymmetric",
  "materials": [
    {
      "name": "string (ör: Eskitilmiş Meşe Ahşap)",
      "surface_type": "matte | glossy | metallic | fabric | organic",
      "estimated_roughness": 0.0-1.0,
      "estimated_metallic": 0.0-1.0,
      "notes": "string"
    }
  ],
  "surface_patterns": ["string (desen, oyma, dikiş, kabartma, yazı detayları)"],
  "quality_warnings": ["string (arka plan karmaşası, sert gölge, eksik açı vb. uyarılar)"],
  "recommended_3d_settings": {
    "texture_resolution": 1024 veya 2048,
    "enable_pbr": true veya false,
    "background_removal": true,
    "normal_map_strength": "low | medium | high"
  }
}"""


def _mask_key(key: Optional[str]) -> Optional[str]:
    if not key:
        return None
    if len(key) <= 8:
        return "*" * len(key)
    return f"{key[:4]}...{key[-4:]}"


def _extract_json(raw_text: str) -> dict:
    """Robustly parse JSON from LLM output."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        brace_match = re.search(r"\{[\s\S]*\}", cleaned)
        if brace_match:
            return json.loads(brace_match.group(0))
        raise


class AIAnalyzerService:
    def __init__(self):
        self.config_path = settings.storage_cache.parent / "ai_config.json"
        self._config: AIProviderConfig = self._load_config()

    def _load_config(self) -> AIProviderConfig:
        if self.config_path.exists():
            try:
                data = json.loads(self.config_path.read_text(encoding="utf-8"))
                return AIProviderConfig(**data)
            except Exception as e:
                logger.warning(f"Failed to load ai_config.json, using defaults: {e}")
        return AIProviderConfig()

    def save_config(self, new_config: AIProviderConfig) -> AIConfigResponse:
        # Preserve existing keys if omitted during update
        if new_config.api_key is None and new_config.provider == self._config.provider:
            new_config.api_key = self._config.api_key
        if new_config.tripo_api_key is None:
            new_config.tripo_api_key = self._config.tripo_api_key
        if new_config.meshy_api_key is None:
            new_config.meshy_api_key = self._config.meshy_api_key

        self._config = new_config
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(
            json.dumps(self._config.model_dump(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return self.get_public_config()

    def get_config(self) -> AIProviderConfig:
        return self._config

    def get_public_config(self) -> AIConfigResponse:
        return AIConfigResponse(
            provider=self._config.provider,
            model=self._config.model,
            base_url=self._config.base_url,
            has_api_key=bool(self._config.api_key),
            api_key_masked=_mask_key(self._config.api_key),
            has_tripo_key=bool(self._config.tripo_api_key),
            tripo_api_key_masked=_mask_key(self._config.tripo_api_key),
            has_meshy_key=bool(self._config.meshy_api_key),
            meshy_api_key_masked=_mask_key(self._config.meshy_api_key),
        )

    async def test_connection(self, req: ConnectionTestRequest) -> ConnectionTestResult:
        api_key = req.api_key
        if not api_key and req.use_saved_key and req.provider == self._config.provider:
            api_key = self._config.api_key

        cfg = AIProviderConfig(
            provider=req.provider,
            model=req.model,
            api_key=api_key,
            base_url=req.base_url or self._config.base_url,
        )
        provider = get_vision_provider(cfg)
        return await provider.test_connection_and_vision()

    async def list_ollama_models(self, base_url: Optional[str] = None) -> List[str]:
        cfg = AIProviderConfig(
            provider=AIProviderType.OLLAMA,
            model=self._config.model,
            base_url=base_url or self._config.base_url or "http://localhost:11434",
        )
        provider = OllamaVisionProvider(cfg)
        return await provider.list_models()

    async def analyze_image(
        self,
        image_bytes: bytes,
        mime_type: str = "image/png",
        custom_prompt: Optional[str] = None,
    ) -> ImageAnalysisResult:
        provider = get_vision_provider(self._config)
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        prompt = custom_prompt or ANALYSIS_PROMPT
        raw = await provider.analyze_image(b64, mime_type, prompt)

        try:
            parsed = _extract_json(raw)
            materials = [MaterialSpec(**m) for m in parsed.get("materials", [])]
            return ImageAnalysisResult(
                object_category=parsed.get("object_category", "Genel Obje"),
                summary=parsed.get("summary", raw[:300]),
                symmetry=parsed.get("symmetry", "unknown"),
                materials=materials,
                surface_patterns=parsed.get("surface_patterns", []),
                quality_warnings=parsed.get("quality_warnings", []),
                recommended_3d_settings=parsed.get("recommended_3d_settings", {}),
                provider=self._config.provider.value,
                model=self._config.model,
                raw_response=raw,
            )
        except Exception as e:
            logger.warning(f"AI JSON parse fallback: {e}")
            return ImageAnalysisResult(
                object_category="Analiz Edildi",
                summary=raw[:500],
                symmetry="unknown",
                materials=[],
                surface_patterns=[],
                quality_warnings=["Yapılandırılmış JSON yerine serbest metin döndü."],
                recommended_3d_settings={"texture_resolution": 1024, "enable_pbr": True},
                provider=self._config.provider.value,
                model=self._config.model,
                raw_response=raw,
            )

    async def analyze_3d_model(
        self,
        file_path: Path,
        preview_image_bytes: Optional[bytes] = None,
        preview_mime_type: str = "image/png",
    ) -> ModelAnalysisResult:
        scene_or_mesh = trimesh.load(str(file_path))
        if isinstance(scene_or_mesh, trimesh.Scene):
            geometries = list(scene_or_mesh.geometry.values())
            mesh = trimesh.util.concatenate(geometries) if geometries else trimesh.Trimesh()
        else:
            mesh = scene_or_mesh

        visual = getattr(mesh, "visual", None)
        has_uvs = bool(getattr(visual, "uv", None) is not None and len(getattr(visual, "uv", [])) > 0)
        has_vertex_colors = bool(getattr(visual, "vertex_colors", None) is not None)
        has_materials = bool(getattr(visual, "material", None) is not None)

        extents = [round(float(x), 4) for x in mesh.extents] if len(mesh.vertices) > 0 else [0.0, 0.0, 0.0]

        stats = MeshStats(
            vertices=int(len(mesh.vertices)),
            faces=int(len(mesh.faces)),
            is_watertight=bool(mesh.is_watertight) if len(mesh.vertices) > 0 else False,
            has_uvs=has_uvs,
            has_vertex_colors=has_vertex_colors,
            has_materials=has_materials,
            bounding_box=extents,
            file_format=file_path.suffix.lstrip(".").lower(),
        )

        tips: List[str] = []
        if not stats.has_uvs:
            tips.append("Modelde UV haritası bulunamadı; yüksek çözünürlüklü desen/PBR boyama için UV açılması önerilir.")
        if not stats.is_watertight:
            tips.append("Mesh su geçirmez (watertight) değil; 3D baskı veya temiz gölgelendirme için delik kapatma önerilir.")
        if stats.faces < 5000:
            tips.append("Poligon sayısı düşük (<5k); ince yüzey desenleri için daha yüksek çözünürlüklü motor (TRELLIS / Hunyuan3D) önerilir.")
        if stats.has_vertex_colors and not stats.has_materials:
            tips.append("Model yalnızca Vertex Color içeriyor (TripoSR çıktısı gibi); gerçekçi parlaklık/kabartma için PBR Normal + Roughness haritası eklenmelidir.")

        ai_review = None
        if preview_image_bytes:
            review_prompt = (
                ANALYSIS_PROMPT
                + f"\n\nNot: Bu görsel bir 3D modelin ({stats.file_format}, {stats.faces} yüz, UV={stats.has_uvs}) render önizlemesidir. "
                "Desen kalitesi, yüzey hataları ve PBR materyal iyileştirmelerini de değerlendir."
            )
            ai_review = await self.analyze_image(preview_image_bytes, preview_mime_type, review_prompt)

        return ModelAnalysisResult(
            mesh_stats=stats,
            ai_review=ai_review,
            improvement_tips=tips,
        )


ai_analyzer_service = AIAnalyzerService()
