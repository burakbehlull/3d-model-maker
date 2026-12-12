"""GPU and system memory management utilities"""

import gc
from typing import Optional
from loguru import logger


class MemoryManager:
    """Manages GPU and system memory cleanup"""
    
    _torch_available: Optional[bool] = None
    _torch = None
    
    @classmethod
    def _check_torch(cls) -> bool:
        """Check if PyTorch is available"""
        if cls._torch_available is None:
            try:
                import torch
                cls._torch = torch
                cls._torch_available = True
                logger.info("PyTorch detected - GPU memory management enabled")
            except ImportError:
                cls._torch_available = False
                logger.info("PyTorch not available - GPU memory management disabled")
        
        return cls._torch_available
    
    @classmethod
    def cleanup_stage(cls, stage_name: str = ""):
        """
        Clean up memory after a processing stage
        
        Args:
            stage_name: Name of the stage that just completed (for logging)
        """
        # Python garbage collection
        collected = gc.collect()
        
        log_msg = f"Memory cleanup after stage '{stage_name}'" if stage_name else "Memory cleanup"
        logger.debug(f"{log_msg}: collected {collected} objects")
        
        # CUDA cache cleanup if available
        if cls._check_torch() and cls._torch.cuda.is_available():
            try:
                # Empty CUDA cache
                cls._torch.cuda.empty_cache()
                
                # Synchronize to ensure cleanup is complete
                cls._torch.cuda.synchronize()
                
                # Get memory stats
                for device_id in range(cls._torch.cuda.device_count()):
                    allocated = cls._torch.cuda.memory_allocated(device_id) / (1024**2)  # MB
                    reserved = cls._torch.cuda.memory_reserved(device_id) / (1024**2)  # MB
                    
                    logger.debug(
                        f"GPU {device_id} after {stage_name}: "
                        f"{allocated:.1f}MB allocated, {reserved:.1f}MB reserved"
                    )
                
            except Exception as e:
                logger.warning(f"CUDA cleanup error: {e}")
    
    @classmethod
    def get_cuda_memory_stats(cls) -> dict:
        """Get current CUDA memory statistics"""
        if not cls._check_torch() or not cls._torch.cuda.is_available():
            return {"available": False}
        
        stats = {"available": True, "devices": []}
        
        try:
            for device_id in range(cls._torch.cuda.device_count()):
                device_stats = {
                    "id": device_id,
                    "name": cls._torch.cuda.get_device_name(device_id),
                    "allocated_mb": cls._torch.cuda.memory_allocated(device_id) / (1024**2),
                    "reserved_mb": cls._torch.cuda.memory_reserved(device_id) / (1024**2),
                    "total_mb": cls._torch.cuda.get_device_properties(device_id).total_memory / (1024**2),
                }
                
                # Calculate free memory
                device_stats["free_mb"] = device_stats["total_mb"] - device_stats["allocated_mb"]
                
                stats["devices"].append(device_stats)
        
        except Exception as e:
            logger.error(f"Error getting CUDA memory stats: {e}")
            stats["error"] = str(e)
        
        return stats
    
    @classmethod
    def aggressive_cleanup(cls):
        """
        Perform aggressive memory cleanup
        Use this when encountering OOM errors or before heavy operations
        """
        logger.info("Performing aggressive memory cleanup")
        
        # Multiple passes of garbage collection
        for _ in range(3):
            gc.collect()
        
        if cls._check_torch() and cls._torch.cuda.is_available():
            try:
                # Empty cache
                cls._torch.cuda.empty_cache()
                
                # Reset peak memory stats
                cls._torch.cuda.reset_peak_memory_stats()
                
                # Synchronize all devices
                cls._torch.cuda.synchronize()
                
                logger.info("CUDA aggressive cleanup completed")
                
            except Exception as e:
                logger.warning(f"CUDA aggressive cleanup error: {e}")


# Singleton instance
memory_manager = MemoryManager()
