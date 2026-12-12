"""Hardware detection and profiling"""

import psutil
from typing import List, Optional
from loguru import logger

from app.models.hardware import HardwareInfo, HardwareProfile, GPUInfo, ProfileSettings
from app.config import settings
from app.core.memory_manager import memory_manager


class HardwareDetector:
    """Detect and profile hardware capabilities"""
    
    @staticmethod
    def get_gpu_info() -> List[GPUInfo]:
        """Detect available GPUs with VRAM information"""
        gpus = []
        
        # Try PyTorch CUDA detection first (most reliable for VRAM)
        try:
            import torch
            if torch.cuda.is_available():
                for i in range(torch.cuda.device_count()):
                    props = torch.cuda.get_device_properties(i)
                    name = torch.cuda.get_device_name(i)
                    
                    # Get current memory usage
                    allocated = torch.cuda.memory_allocated(i)
                    reserved = torch.cuda.memory_reserved(i)
                    total = props.total_memory
                    
                    gpus.append(GPUInfo(
                        name=name,
                        memory_total=total,
                        memory_used=allocated,
                        memory_free=total - allocated,
                        uuid=f"cuda:{i}",
                        driver_version=torch.version.cuda or "unknown",
                    ))
                
                logger.info(f"Detected {len(gpus)} GPU(s) via PyTorch CUDA")
                return gpus
                
        except ImportError:
            logger.debug("PyTorch not available, trying GPUtil")
        except Exception as e:
            logger.warning(f"PyTorch GPU detection failed: {e}")
        
        # Fallback to GPUtil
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
            
            logger.info(f"Detected {len(gpus)} GPU(s) via GPUtil")
            
        except Exception as e:
            logger.warning(f"GPUtil detection failed: {e}")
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
        """
        Determine recommended hardware profile based on VRAM
        
        VRAM Guidelines:
        - <= 8GB: low_vram (conservative, slower but stable)
        - 10-12GB: balanced (good quality and performance)
        - >= 16GB: high_detail (maximum quality)
        """
        
        # If manual override is set
        if settings.hardware_profile != "auto":
            try:
                return HardwareProfile(settings.hardware_profile)
            except ValueError:
                logger.warning(f"Invalid hardware_profile '{settings.hardware_profile}', using auto")
        
        # No GPU detected - use low_vram profile for CPU fallback
        if not gpus:
            logger.info("No GPU detected - using low_vram profile (CPU mode)")
            return HardwareProfile.LOW_VRAM
        
        # Calculate total VRAM across all GPUs
        total_vram = sum(gpu.memory_total for gpu in gpus)
        vram_gb = total_vram / (1024 ** 3)
        ram_gb = total_ram / (1024 ** 3)
        
        logger.info(f"Hardware detected: {vram_gb:.1f}GB VRAM, {ram_gb:.1f}GB System RAM, {len(gpus)} GPU(s)")
        
        # Determine profile based on VRAM thresholds
        if vram_gb >= 16.0:  # High-end GPUs (RTX 4080, A100, etc.)
            profile = HardwareProfile.HIGH_DETAIL
            logger.info(f"Profile: HIGH_DETAIL ({vram_gb:.1f}GB VRAM >= 16GB)")
        elif vram_gb >= 10.0:  # Mid-range GPUs (RTX 3080, 4070, etc.)
            profile = HardwareProfile.BALANCED
            logger.info(f"Profile: BALANCED (10GB <= {vram_gb:.1f}GB VRAM < 16GB)")
        else:  # Low VRAM GPUs (< 10GB)
            profile = HardwareProfile.LOW_VRAM
            logger.info(f"Profile: LOW_VRAM ({vram_gb:.1f}GB VRAM < 10GB)")
        
        # Warning for very low VRAM
        if vram_gb < 6.0:
            logger.warning(
                f"Very low VRAM detected ({vram_gb:.1f}GB). "
                "Consider using CPU mode or expect reduced performance."
            )
        
        return profile
    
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
