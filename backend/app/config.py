"""Application configuration"""

from pydantic_settings import BaseSettings
from typing import List
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Server
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    backend_workers: int = 4
    
    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:1420,tauri://localhost"
    
    # Hardware
    hardware_profile: str = "auto"  # auto, low_vram, balanced, high_detail
    force_cpu: bool = False
    low_vram_threshold: float = 8.0  # GB - Below this uses low_vram profile
    balanced_vram_threshold: float = 10.0  # GB - deprecated, kept for compatibility  
    high_vram_threshold: float = 16.0  # GB - Above this uses high_detail profile
    
    # Job Queue
    max_concurrent_jobs: int = 2
    job_timeout: int = 300  # seconds
    
    # Storage
    storage_uploads: Path = Path("./storage/uploads")
    storage_cache: Path = Path("./storage/cache")
    storage_outputs: Path = Path("./storage/outputs")
    
    # 3D Engine
    default_output_format: str = "glb"
    supported_formats: str = "glb,stl,3mf,obj,ply"
    mock_3d_engine: bool = False  # Use only mock engine for testing
    
    # Logging
    log_level: str = "INFO"
    log_file: Path = Path("./logs/app.log")
    
    # Development
    debug: bool = False
    hot_reload: bool = True
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into list"""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    @property
    def supported_formats_list(self) -> List[str]:
        """Parse supported formats into list"""
        return [fmt.strip() for fmt in self.supported_formats.split(",")]
    
    def ensure_directories(self):
        """Create storage directories if they don't exist"""
        self.storage_uploads.mkdir(parents=True, exist_ok=True)
        self.storage_cache.mkdir(parents=True, exist_ok=True)
        self.storage_outputs.mkdir(parents=True, exist_ok=True)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
settings.ensure_directories()
