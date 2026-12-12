"""3D Model-related models"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
import uuid


class ModelMetadata(BaseModel):
    """Metadata for a 3D model"""
    vertices: Optional[int] = None
    faces: Optional[int] = None
    has_texture: bool = False
    has_normals: bool = False
    has_colors: bool = False
    bounding_box: Optional[Dict[str, Any]] = None
    

class Model3D(BaseModel):
    """3D model record"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    format: str
    file_path: str
    file_size: int  # bytes
    
    job_id: Optional[str] = None
    metadata: ModelMetadata = Field(default_factory=ModelMetadata)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Generation info
    engine: Optional[str] = None
    generation_time: Optional[float] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "model-123",
                "name": "red_cube.glb",
                "format": "glb",
                "file_size": 102400,
                "metadata": {
                    "vertices": 8,
                    "faces": 12,
                    "has_texture": True,
                },
            }
        }
