"""3D Engine information endpoints"""

from fastapi import APIRouter, HTTPException
from typing import List
from pydantic import BaseModel

from app.engines import list_engines, get_engine
from app.engines.base import EngineCapabilities

router = APIRouter()


class EngineInfo(BaseModel):
    """Engine information"""
    name: str
    display_name: str
    capabilities: EngineCapabilities


def _resolve_capabilities(engine) -> EngineCapabilities:
    caps = getattr(engine, "capabilities", None)
    if isinstance(caps, EngineCapabilities):
        return caps
    if callable(getattr(engine, "get_capabilities", None)):
        raw = engine.get_capabilities()
        if isinstance(raw, EngineCapabilities):
            return raw
        if isinstance(raw, dict):
            return EngineCapabilities(
                supported_formats=raw.get("supported_formats", ["glb", "obj", "stl"]),
                max_resolution=raw.get("max_resolution", 2048),
                supports_texture=raw.get("supports_textures", raw.get("supports_texture", True)),
                supports_image_input=raw.get("supports_image_input", True),
                gpu_required=raw.get("requires_gpu", raw.get("gpu_required", True)),
            )
    return EngineCapabilities(
        supported_formats=["glb", "obj", "stl", "ply"],
        max_resolution=2048,
        supports_texture=True,
        supports_image_input=True,
        gpu_required=True,
    )


@router.get("", response_model=List[EngineInfo])
async def list_available_engines():
    """List all available 3D engines"""
    engines = list_engines()
    
    return [
        EngineInfo(
            name=engine.name,
            display_name=engine.display_name,
            capabilities=_resolve_capabilities(engine),
        )
        for engine in engines
    ]


@router.get("/{engine_name}", response_model=EngineInfo)
async def get_engine_info(engine_name: str):
    """Get information about a specific engine"""
    engine = get_engine(engine_name)
    
    if not engine:
        raise HTTPException(status_code=404, detail="Engine not found")
    
    return EngineInfo(
        name=engine.name,
        display_name=engine.display_name,
        capabilities=_resolve_capabilities(engine),
    )
