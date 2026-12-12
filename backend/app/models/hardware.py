"""Hardware-related models"""

from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class HardwareProfile(str, Enum):
    """Hardware performance profiles"""
    LOW_VRAM = "low_vram"
    BALANCED = "balanced"
    HIGH_DETAIL = "high_detail"


class GPUInfo(BaseModel):
    """GPU information"""
    name: str
    memory_total: int  # bytes
    memory_used: int
    memory_free: int
    uuid: Optional[str] = None
    driver_version: Optional[str] = None


class HardwareInfo(BaseModel):
    """Complete hardware information"""
    cpu_count: int
    cpu_freq_max: float  # MHz
    total_memory: int  # bytes
    available_memory: int
    gpus: List[GPUInfo]
    recommended_profile: HardwareProfile
    can_use_gpu: bool
    

class ProfileSettings(BaseModel):
    """Settings for a hardware profile"""
    profile: HardwareProfile
    max_resolution: int
    max_concurrent_jobs: int
    use_gpu: bool
    batch_size: int
    texture_quality: str  # low, medium, high
