"""Hardware information endpoints"""

from fastapi import APIRouter
from app.core.hardware import hardware_detector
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
