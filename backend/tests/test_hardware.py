"""Hardware detection tests"""
import pytest
from app.core.hardware import HardwareDetector
from app.models.hardware import HardwareProfile


def test_hardware_info_structure():
    """Test hardware info returns valid structure"""
    detector = HardwareDetector()
    info = detector.get_hardware_info()
    
    assert info.cpu_count > 0
    assert info.total_memory > 0
    assert info.available_memory > 0
    assert isinstance(info.gpus, list)
    assert info.recommended_profile in [
        HardwareProfile.LOW_VRAM,
        HardwareProfile.BALANCED,
        HardwareProfile.HIGH_DETAIL
    ]


def test_profile_determination():
    """Test hardware profile determination logic"""
    detector = HardwareDetector()
    
    # Mock GPU with 2GB VRAM
    class MockGPU:
        memory_total = 2 * 1024 * 1024 * 1024  # 2GB
    
    profile = detector.determine_profile([MockGPU()], 8 * 1024 * 1024 * 1024)
    assert profile == HardwareProfile.LOW_VRAM
    
    # Mock GPU with 8GB VRAM
    class MockGPU8:
        memory_total = 8 * 1024 * 1024 * 1024  # 8GB
    
    profile = detector.determine_profile([MockGPU8()], 16 * 1024 * 1024 * 1024)
    assert profile == HardwareProfile.BALANCED


def test_profile_settings():
    """Test profile settings return valid configuration"""
    detector = HardwareDetector()
    settings = detector.get_profile_settings(HardwareProfile.BALANCED)
    
    assert settings.profile == HardwareProfile.BALANCED
    assert settings.max_resolution > 0
    assert settings.max_concurrent_jobs > 0
    assert isinstance(settings.use_gpu, bool)
