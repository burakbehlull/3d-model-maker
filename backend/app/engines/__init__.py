"""3D Engine registry and management"""

import os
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

# Register real engines if available and not in mock mode
MOCK_MODE = os.getenv("MOCK_3D_ENGINE", "false").lower() == "true"

if not MOCK_MODE:
    # Try to register TripoSR (GPU required)
    try:
        from app.engines.adapters.triposr_adapter import TripoSRAdapter
        register_engine(TripoSRAdapter())
    except Exception as e:
        logger.info(f"TripoSR adapter not available: {e}")
    
    # Try to register Trellis
    try:
        from app.engines.adapters.trellis_adapter import TrellisAdapter
        register_engine(TrellisAdapter())
    except Exception as e:
        logger.info(f"Trellis adapter not available: {e}")
    
    # Try to register Hunyuan3D
    try:
        from app.engines.adapters.hunyuan3d_adapter import Hunyuan3DAdapter
        register_engine(Hunyuan3DAdapter())
    except Exception as e:
        logger.info(f"Hunyuan3D adapter not available: {e}")

    # Register Cloud 3D API adapter (Tripo / Meshy)
    try:
        from app.engines.adapters.cloud_3d_adapter import Cloud3DEngineAdapter
        register_engine(Cloud3DEngineAdapter())
    except Exception as e:
        logger.info(f"Cloud 3D adapter not available: {e}")

    # Register AI Direct Procedural 3D adapter (Qwen / Gemini / GPT / Claude)
    try:
        from app.engines.adapters.ai_procedural_adapter import AIProceduralEngineAdapter
        register_engine(AIProceduralEngineAdapter())
    except Exception as e:
        logger.info(f"AI Procedural 3D adapter not available: {e}")
else:
    logger.info("MOCK_3D_ENGINE=true: Only MockEngine will be available")


__all__ = [
    "register_engine",
    "get_engine",
    "list_engines",
    "BaseEngine",
    "Base3DGenerator",
    "BasePromptToImage",
    "PromptTo3DPipeline",
]
