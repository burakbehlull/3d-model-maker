"""Hardware information endpoints"""

from fastapi import APIRouter
from app.core.hardware import hardware_detector
from app.core.memory_manager import memory_manager
from app.models.hardware import HardwareInfo, ProfileSettings

router = APIRouter()


@router.get("/info", response_model=HardwareInfo)
async def get_hardware_info():
    """Get complete hardware information"""
    return hardware_detector.get_hardware_info()


@router.get("/profile", response_model=ProfileSettings)
async def get_profile_settings():
    """Get current hardware profile settings"""
    return hardware_detector.get_profile_settings()


@router.get("/memory")
async def get_memory_stats():
    """Get current GPU and system memory statistics"""
    cuda_stats = memory_manager.get_cuda_memory_stats()
    
    import psutil
    mem = psutil.virtual_memory()
    
    return {
        "system_memory": {
            "total_mb": mem.total / (1024**2),
            "available_mb": mem.available / (1024**2),
            "used_mb": mem.used / (1024**2),
            "percent": mem.percent,
        },
        "cuda": cuda_stats,
    }


@router.post("/memory/cleanup")
async def trigger_memory_cleanup():
    """Manually trigger aggressive memory cleanup"""
    memory_manager.aggressive_cleanup()
    return {"status": "cleanup_triggered", "message": "Memory cleanup performed"}
