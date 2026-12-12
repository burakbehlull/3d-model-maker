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


@router.get("", response_model=List[EngineInfo])
async def list_available_engines():
    """List all available 3D engines"""
    engines = list_engines()
    
    return [
        EngineInfo(
            name=engine.name,
            display_name=engine.display_name,
            capabilities=engine.capabilities,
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
        capabilities=engine.capabilities,
    )
