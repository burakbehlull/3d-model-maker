"""AI Procedural 3D Engine: Uses active Vision AI (Qwen-VL, Gemini, GPT, Claude) to generate a multi-part 3D model directly from an image."""

import base64
import json
import re
import time
from pathlib import Path
from typing import Optional, Callable, List, Dict, Any
import numpy as np
import trimesh
from loguru import logger

from app.engines.base import BaseEngine, EngineCapabilities
from app.models.job import JobParameters, JobResult
from app.ai_analyzer import ai_analyzer_service
from app.ai_analyzer.providers import get_vision_provider
from app.config import settings


PROCEDURAL_3D_PROMPT = """Sen uzman bir 3D Teknik Sanatçı ve Prosedürel 3D Modelleme Mühendisisin.
Verilen görsele bakarak bu objeyi oluşturan ana 3D parçaları (primitifler: box, cylinder, sphere, cone, capsule) ve her parçanın konum, boyut, döndürme ve renk/PBR bilgilerini çıkar.
Amaç, objenin silüetini ve ana parçalarını (örneğin bir silahsa: namlu, gövde/sürgü, kabza, tetik korkuluğu, şarjör, nişangah; bir mobilyaysa: ayaklar, tabla, sırtlık vb.) en doğru oranlarla 3D sahne olarak oluşturmaktır.

YANITINI SADECE GEÇERLİ BİR JSON OLARAK VER:
{
  "name": "obje_adi",
  "parts": [
    {
      "name": "parca_adi",
      "shape": "box | cylinder | sphere | cone | capsule",
      "size": [width_x, height_y, depth_z],
      "position": [x, y, z],
      "rotation_deg": [rx, ry, rz],
      "color": [r, g, b],
      "metallic": 0.0,
      "roughness": 0.5
    }
  ]
}

Kurallar:
- Tüm ölçüler metre/birim cinsinden orantılı olsun (obje toplamda yaklaşık 1.0 - 2.0 birim uzunlukta olsun).
- En az 6, en fazla 25 parça üret; detayları (namlu ucu, kabza eğimi, nişangah, düğmeler vb.) ayrı parçalarla modelle.
- `color` 0-255 arası RGB tam sayı dizisi olsun.
- `cylinder` ve `capsule` için `size[0]` çap, `size[1]` yükseklik (uzunluk) olarak kullanılır; yatay namlu gibi parçalar için `rotation_deg` ile [0, 0, 90] veya [90, 0, 0] döndür."""


def _extract_json(raw_text: str) -> dict:
    cleaned = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        cleaned = fence.group(1).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        m = re.search(r"\{[\s\S]*\}", cleaned)
        if m:
            return json.loads(m.group(0))
        raise


def _build_primitive(part: Dict[str, Any]) -> trimesh.Trimesh:
    shape = str(part.get("shape", "box")).lower()
    size = part.get("size", [0.2, 0.2, 0.2])
    if not isinstance(size, list) or len(size) < 3:
        size = [0.2, 0.2, 0.2]
    sx, sy, sz = [max(float(v), 0.01) for v in size[:3]]

    if shape == "cylinder":
        mesh = trimesh.creation.cylinder(radius=sx / 2.0, height=sy, sections=24)
    elif shape == "sphere":
        mesh = trimesh.creation.icosphere(subdivisions=3, radius=sx / 2.0)
        mesh.apply_scale([1.0, sy / sx, sz / sx])
    elif shape == "cone":
        mesh = trimesh.creation.cone(radius=sx / 2.0, height=sy, sections=24)
    elif shape == "capsule":
        mesh = trimesh.creation.capsule(height=sy, radius=sx / 2.0)
    else:
        mesh = trimesh.creation.box(extents=[sx, sy, sz])

    # Apply rotation (degrees)
    rot = part.get("rotation_deg", [0, 0, 0])
    if isinstance(rot, list) and len(rot) == 3:
        rx, ry, rz = [np.deg2rad(float(a)) for a in rot]
        mat = trimesh.transformations.euler_matrix(rx, ry, rz, "sxyz")
        mesh.apply_transform(mat)

    # Apply translation
    pos = part.get("position", [0, 0, 0])
    if isinstance(pos, list) and len(pos) == 3:
        mesh.apply_translation([float(p) for p in pos])

    # Apply vertex color & PBR material
    color = part.get("color", [160, 160, 165])
    if not isinstance(color, list) or len(color) < 3:
        color = [160, 160, 165]
    rgba = [int(max(0, min(255, c))) for c in color[:3]] + [255]
    mesh.visual.vertex_colors = np.tile(np.array(rgba, dtype=np.uint8), (len(mesh.vertices), 1))
    return mesh


class AIProceduralEngineAdapter(BaseEngine):
    """Generates a multi-part 3D GLB directly using the configured Vision AI (Qwen-VL, Gemini, GPT, Claude)."""

    @property
    def name(self) -> str:
        return "ai_procedural"

    @property
    def display_name(self) -> str:
        return "AI Direct 3D (Qwen / Gemini / GPT / Claude)"

    @property
    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supported_formats=["glb", "obj", "stl", "ply"],
            max_resolution=2048,
            supports_texture=True,
            supports_image_input=True,
            gpu_required=False,
        )

    async def generate(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> JobResult:
        start_time = time.time()
        if not params.input_images:
            raise ValueError("AI Direct 3D için en az bir görsel gereklidir.")

        if progress_callback:
            progress_callback(0.15, "Görsel aktif AI modeline gönderiliyor...")

        cfg = ai_analyzer_service.get_config()
        provider = get_vision_provider(cfg)

        img_path = Path(params.input_images[0])
        b64 = base64.b64encode(img_path.read_bytes()).decode("utf-8")
        mime = "image/png" if img_path.suffix.lower() == ".png" else "image/jpeg"

        prompt = PROCEDURAL_3D_PROMPT
        if params.prompt:
            prompt += f"\n\nÖnceki AI Analiz Özeti (bunu referans al): {params.prompt}"

        raw = await provider.analyze_image(b64, mime, prompt)

        if progress_callback:
            progress_callback(0.6, "AI 3D parça planı mesh'e dönüştürülüyor...")

        spec = _extract_json(raw)
        parts_data: List[Dict[str, Any]] = spec.get("parts", [])
        if not parts_data:
            raise RuntimeError("AI modelinden geçerli 3D parça listesi alınamadı.")

        meshes = [_build_primitive(p) for p in parts_data]
        scene = trimesh.Scene()
        for idx, m in enumerate(meshes):
            part_name = str(parts_data[idx].get("name", f"part_{idx}"))
            scene.add_geometry(m, node_name=part_name, geom_name=part_name)

        if progress_callback:
            progress_callback(0.85, "GLB dosyası dışa aktarılıyor...")

        ext = params.output_format.lower()
        output_path = settings.storage_outputs / f"ai_3d_{int(time.time())}.{ext}"
        if ext == "glb":
            scene.export(str(output_path))
        else:
            combined = trimesh.util.concatenate(meshes)
            combined.export(str(output_path))

        combined_stats = trimesh.util.concatenate(meshes)
        generation_time = time.time() - start_time

        if progress_callback:
            progress_callback(1.0, "Tamamlandı!")

        return JobResult(
            output_file=str(output_path),
            format=ext,
            file_size=output_path.stat().st_size,
            generation_time=generation_time,
            metadata={
                "engine": "ai_procedural",
                "ai_provider": cfg.provider.value,
                "ai_model": cfg.model,
                "parts_count": len(meshes),
                "vertices": int(len(combined_stats.vertices)),
                "faces": int(len(combined_stats.faces)),
            },
        )
