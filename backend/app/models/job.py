"""Job-related models"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum
from datetime import datetime
import uuid


class JobStatus(str, Enum):
    """Job status states"""
    PENDING = "pending"
    RUNNING = "running"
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
    
    # Input files
    input_file: Optional[str] = None
    reference_image: Optional[str] = None
    
    # Output settings
    resolution: Optional[int] = 1024
    with_texture: bool = True
    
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
    status: JobStatus = JobStatus.PENDING
    parameters: JobParameters
    result: Optional[JobResult] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    progress: float = 0.0  # 0.0 to 1.0
    message: Optional[str] = None
    error: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "pending",
                "parameters": {
                    "engine": "mock",
                    "output_format": "glb",
                    "prompt": "A red cube",
                },
                "progress": 0.0,
            }
        }
