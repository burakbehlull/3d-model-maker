"""AI Analyzer & Model Management API endpoints"""

import tempfile
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, File, UploadFile, HTTPException, Query
from loguru import logger

from app.ai_analyzer import (
    AIProviderConfig,
    AIConfigResponse,
    ConnectionTestResult,
    ImageAnalysisResult,
    ModelAnalysisResult,
    ai_analyzer_service,
)
from app.ai_analyzer.schemas import ConnectionTestRequest

router = APIRouter()


@router.get("/config", response_model=AIConfigResponse)
async def get_ai_config():
    """Get active AI analyzer & 3D cloud API configuration (keys masked)."""
    return ai_analyzer_service.get_public_config()


@router.post("/config", response_model=AIConfigResponse)
async def save_ai_config(config: AIProviderConfig):
    """Save AI analyzer & 3D cloud API configuration."""
    return ai_analyzer_service.save_config(config)


@router.get("/ollama-models")
async def list_ollama_models(base_url: Optional[str] = Query(None)):
    """Fetch installed models from local Ollama instance."""
    try:
        models = await ai_analyzer_service.list_ollama_models(base_url)
        return {"connected": True, "models": models}
    except Exception as e:
        return {"connected": False, "models": [], "error": str(e)}


@router.post("/test-connection", response_model=ConnectionTestResult)
async def test_ai_connection(req: ConnectionTestRequest):
    """Test provider connectivity and verify real image perception (Vision)."""
    return await ai_analyzer_service.test_connection(req)


@router.post("/analyze-image", response_model=ImageAnalysisResult)
async def analyze_image(image: UploadFile = File(...)):
    """Analyze an uploaded image for object type, patterns, materials, and PBR hints."""
    try:
        content = await image.read()
        mime = image.content_type or "image/png"
        return await ai_analyzer_service.analyze_image(content, mime)
    except Exception as e:
        logger.error(f"Image AI analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Görsel analizi başarısız: {str(e)}")


@router.post("/analyze-model", response_model=ModelAnalysisResult)
async def analyze_model(
    model: UploadFile = File(...),
    preview_image: Optional[UploadFile] = File(None),
):
    """Inspect an uploaded 3D model (.glb/.obj/.stl/.ply) and optionally run VLM review on a preview image."""
    suffix = Path(model.filename or "model.glb").suffix or ".glb"
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await model.read())
            tmp_path = Path(tmp.name)

        preview_bytes = await preview_image.read() if preview_image else None
        preview_mime = (preview_image.content_type or "image/png") if preview_image else "image/png"

        return await ai_analyzer_service.analyze_3d_model(
            file_path=tmp_path,
            preview_image_bytes=preview_bytes,
            preview_mime_type=preview_mime,
        )
    except Exception as e:
        logger.error(f"3D model analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"3D model analizi başarısız: {str(e)}")
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
