"""3D Engine registry and management"""

from typing import Dict, Optional, List
from loguru import logger

from app.engines.base import BaseEngine
from app.engines.abstract_generators import Base3DGenerator, BasePromptToImage, PromptTo3DPipeline
from app.engines.mock import MockEngine

# Registry of available engines
_engines: Dict[str, BaseEngine] = {}


def register_engine(engine: BaseEngine):
    """Register a 3D engine"""
    _engines[engine.name] = engine
    logger.info(f"Registered engine: {engine.display_name} ({engine.name})")


def get_engine(name: str) -> Optional[BaseEngine]:
    """Get an engine by name"""
    return _engines.get(name)


def list_engines() -> List[BaseEngine]:
    """List all registered engines"""
    return list(_engines.values())


# Register built-in engines
register_engine(MockEngine())

# Future engines can be registered here:
# register_engine(PromptToMeshEngine())
# register_engine(Image23DEngine())
# register_engine(NeRFEngine())


__all__ = [
    "register_engine",
    "get_engine",
    "list_engines",
    "BaseEngine",
    "Base3DGenerator",
    "BasePromptToImage",
    "PromptTo3DPipeline",
]
