"""Job-related models"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime
import uuid


class JobStatus(str, Enum):
    """Job status states"""
    QUEUED = "queued"
    PREPROCESSING = "preprocessing"
    GENERATING_MESH = "generating_mesh"
    TEXTURING = "texturing"
    EXPORTING = "exporting"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobParameters(BaseModel):
    """Parameters for a 3D generation job"""
    engine: str = "mock"  # Which 3D engine to use
    output_format: str = "glb"
    
    # Future prompt-to-3D parameters
    prompt: Optional[str] = None
    negative_prompt: Optional[str] = None
    guidance_scale: Optional[float] = 7.5
    num_inference_steps: Optional[int] = 50
    
    # Image-to-3D parameters
    input_images: Optional[List[str]] = None  # Multiple images support
    reference_image: Optional[str] = None
    
    # Quality settings
    quality: str = "medium"  # low, medium, high, ultra
    texture_resolution: Optional[int] = 1024
    mesh_detail: str = "medium"  # low, medium, high
    
    # Output settings
    resolution: Optional[int] = 1024
    with_texture: bool = True
    
    # Hardware profile override (optional)
    hardware_profile: Optional[str] = None  # low_vram, balanced, high_detail
    
    # Additional engine-specific params
    extra_params: Dict[str, Any] = Field(default_factory=dict)


class JobResult(BaseModel):
    """Result of a completed job"""
    output_file: str
    format: str
    file_size: int  # bytes
    generation_time: float  # seconds
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Job(BaseModel):
    """Job model"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: JobStatus = JobStatus.QUEUED
    parameters: JobParameters
    result: Optional[JobResult] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    progress: float = 0.0  # 0.0 to 1.0
    current_stage: Optional[str] = None  # Current processing stage
    message: Optional[str] = None
    error: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "queued",
                "parameters": {
                    "engine": "mock",
                    "output_format": "glb",
                    "prompt": "A red cube",
                },
                "progress": 0.0,
            }
        }
