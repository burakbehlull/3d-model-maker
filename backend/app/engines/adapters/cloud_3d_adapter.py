"""Cloud 3D Engine Adapter (Tripo AI / Meshy AI) using keys configured in AI Modeller settings."""

import asyncio
import time
from pathlib import Path
from typing import Optional, Callable
import httpx
from loguru import logger

from app.engines.base import BaseEngine, EngineCapabilities
from app.models.job import JobParameters, JobResult
from app.ai_analyzer import ai_analyzer_service
from app.config import settings


class Cloud3DEngineAdapter(BaseEngine):
    """
    Cloud 3D Engine Adapter supporting Tripo AI API & Meshy AI API.
    Uses API keys saved in the Modeller / AI Config panel.
    """

    @property
    def name(self) -> str:
        return "cloud_3d"

    @property
    def display_name(self) -> str:
        return "Cloud 3D (Tripo AI / Meshy AI API)"

    @property
    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supported_formats=["glb", "obj", "fbx"],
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
        cfg = ai_analyzer_service.get_config()

        if not cfg.tripo_api_key and not cfg.meshy_api_key:
            raise RuntimeError(
                "Cloud 3D API anahtarı bulunamadı. Lütfen 'Modeller' sekmesinden Tripo AI veya Meshy AI API anahtarınızı girin."
            )

        if not params.input_images:
            raise ValueError("Cloud 3D üretimi için en az bir görsel gereklidir.")

        image_path = Path(params.input_images[0])

        if cfg.tripo_api_key:
            output_path = await self._run_tripo(image_path, cfg.tripo_api_key, progress_callback)
            provider_used = "tripo_api"
        else:
            raise RuntimeError(
                "Şu an doğrudan dosya yükleme ile Tripo AI API destekleniyor; Meshy AI için genel URL gereklidir."
            )

        generation_time = time.time() - start_time
        return JobResult(
            output_file=str(output_path),
            format="glb",
            file_size=output_path.stat().st_size,
            generation_time=generation_time,
            metadata={"engine": provider_used, "pbr": True},
        )

    async def _run_tripo(
        self,
        image_path: Path,
        api_key: str,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> Path:
        headers = {"Authorization": f"Bearer {api_key}"}

        if progress_callback:
            progress_callback(0.1, "Tripo AI'ya görsel yükleniyor...")

        async with httpx.AsyncClient(timeout=120.0) as client:
            with open(image_path, "rb") as f:
                upload_resp = await client.post(
                    "https://api.tripo3d.ai/v2/openapi/upload",
                    headers=headers,
                    files={"file": (image_path.name, f, "image/png")},
                )
            upload_resp.raise_for_status()
            image_token = upload_resp.json()["data"]["image_token"]

            if progress_callback:
                progress_callback(0.25, "Tripo AI 3D üretim görevi başlatılıyor...")

            task_resp = await client.post(
                "https://api.tripo3d.ai/v2/openapi/task",
                headers=headers,
                json={
                    "type": "image_to_model",
                    "file": {"type": "png", "file_token": image_token},
                },
            )
            task_resp.raise_for_status()
            task_id = task_resp.json()["data"]["task_id"]

            # Poll task status
            model_url = None
            for _ in range(90):
                await asyncio.sleep(2.0)
                status_resp = await client.get(
                    f"https://api.tripo3d.ai/v2/openapi/task/{task_id}",
                    headers=headers,
                )
                status_resp.raise_for_status()
                task_data = status_resp.json()["data"]
                status = task_data.get("status")
                prog = task_data.get("progress", 0)
                if progress_callback:
                    progress_callback(0.25 + 0.65 * (prog / 100.0), f"Tripo AI üretiyor ({prog}%)...")
                if status == "success":
                    model_url = task_data.get("output", {}).get("model") or task_data.get("output", {}).get("pbr_model")
                    break
                if status in ("failed", "cancelled"):
                    raise RuntimeError(f"Tripo AI görevi başarısız: {task_data}")

            if not model_url:
                raise RuntimeError("Tripo AI zaman aşımına uğradı.")

            if progress_callback:
                progress_callback(0.95, "3D model indiriliyor...")

            dl = await client.get(model_url)
            dl.raise_for_status()
            output_path = settings.storage_outputs / f"tripo_{int(time.time())}.glb"
            output_path.write_bytes(dl.content)
            if progress_callback:
                progress_callback(1.0, "Tamamlandı!")
            return output_path
