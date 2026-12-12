"""Hardware detection and profiling"""

import psutil
from typing import List, Optional
from loguru import logger

from app.models.hardware import HardwareInfo, HardwareProfile, GPUInfo, ProfileSettings
from app.config import settings


class HardwareDetector:
    """Detect and profile hardware capabilities"""
    
    @staticmethod
    def get_gpu_info() -> List[GPUInfo]:
        """Detect available GPUs"""
        gpus = []
        
        try:
            import GPUtil
            gpu_list = GPUtil.getGPUs()
            
            for gpu in gpu_list:
                gpus.append(GPUInfo(
                    name=gpu.name,
                    memory_total=int(gpu.memoryTotal * 1024 * 1024),  # Convert MB to bytes
                    memory_used=int(gpu.memoryUsed * 1024 * 1024),
                    memory_free=int(gpu.memoryFree * 1024 * 1024),
                    uuid=gpu.uuid,
                    driver_version=gpu.driver,
                ))
            
            logger.info(f"Detected {len(gpus)} GPU(s)")
            
        except Exception as e:
            logger.warning(f"GPU detection failed: {e}")
            # Return empty list - will fall back to CPU
        
        return gpus
    
    @staticmethod
    def get_hardware_info() -> HardwareInfo:
        """Get complete hardware information"""
        cpu_count = psutil.cpu_count(logical=True)
        cpu_freq = psutil.cpu_freq()
        mem = psutil.virtual_memory()
        
        gpus = HardwareDetector.get_gpu_info()
        
        # Determine if we can use GPU
        can_use_gpu = len(gpus) > 0 and not settings.force_cpu
        
        # Calculate recommended profile
        recommended = HardwareDetector.determine_profile(gpus, mem.total)
        
        return HardwareInfo(
            cpu_count=cpu_count,
            cpu_freq_max=cpu_freq.max if cpu_freq else 0.0,
            total_memory=mem.total,
            available_memory=mem.available,
            gpus=gpus,
            recommended_profile=recommended,
            can_use_gpu=can_use_gpu,
        )
    
    @staticmethod
    def determine_profile(gpus: List[GPUInfo], total_ram: int) -> HardwareProfile:
        """Determine recommended hardware profile"""
        
        # If manual override is set
        if settings.hardware_profile != "auto":
            try:
                return HardwareProfile(settings.hardware_profile)
            except ValueError:
                logger.warning(f"Invalid hardware_profile '{settings.hardware_profile}', using auto")
        
        # Calculate total VRAM
        total_vram = sum(gpu.memory_total for gpu in gpus)
        vram_gb = total_vram / (1024 ** 3)
        ram_gb = total_ram / (1024 ** 3)
        
        logger.info(f"Hardware: {vram_gb:.1f}GB VRAM, {ram_gb:.1f}GB RAM")
        
        # Determine profile based on VRAM
        if vram_gb >= settings.high_vram_threshold:
            return HardwareProfile.HIGH_DETAIL
        elif vram_gb >= settings.low_vram_threshold:
            return HardwareProfile.BALANCED
        else:
            return HardwareProfile.LOW_VRAM
    
    @staticmethod
    def get_profile_settings(profile: Optional[HardwareProfile] = None) -> ProfileSettings:
        """Get settings for a hardware profile"""
        
        if profile is None:
            hw_info = HardwareDetector.get_hardware_info()
            profile = hw_info.recommended_profile
        
        settings_map = {
            HardwareProfile.LOW_VRAM: ProfileSettings(
                profile=HardwareProfile.LOW_VRAM,
                max_resolution=512,
                max_concurrent_jobs=1,
                use_gpu=False,
                batch_size=1,
                texture_quality="low",
            ),
            HardwareProfile.BALANCED: ProfileSettings(
                profile=HardwareProfile.BALANCED,
                max_resolution=1024,
                max_concurrent_jobs=2,
                use_gpu=True,
                batch_size=2,
                texture_quality="medium",
            ),
            HardwareProfile.HIGH_DETAIL: ProfileSettings(
                profile=HardwareProfile.HIGH_DETAIL,
                max_resolution=2048,
                max_concurrent_jobs=4,
                use_gpu=True,
                batch_size=4,
                texture_quality="high",
            ),
        }
        
        return settings_map[profile]


# Singleton instance
hardware_detector = HardwareDetector()
