"""Pydantic schemas for AI Analyzer & Model Management"""

from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class AIProviderType(str, Enum):
    OLLAMA = "ollama"
    GEMINI = "gemini"
    OPENAI = "openai"
    CLAUDE = "claude"


class AIProviderConfig(BaseModel):
    provider: AIProviderType = AIProviderType.OLLAMA
    model: str = "qwen2.5vl:7b"
    api_key: Optional[str] = None
    base_url: Optional[str] = "http://localhost:11434"
    # Optional 3D Cloud Engine API keys
    tripo_api_key: Optional[str] = None
    meshy_api_key: Optional[str] = None


class AIConfigResponse(BaseModel):
    provider: AIProviderType
    model: str
    base_url: Optional[str] = None
    has_api_key: bool = False
    api_key_masked: Optional[str] = None
    has_tripo_key: bool = False
    tripo_api_key_masked: Optional[str] = None
    has_meshy_key: bool = False
    meshy_api_key_masked: Optional[str] = None


class ConnectionTestRequest(BaseModel):
    provider: AIProviderType
    model: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    use_saved_key: bool = True


class ConnectionTestResult(BaseModel):
    connected: bool
    provider: AIProviderType
    model: str
    supports_vision: bool
    vision_verified: bool
    latency_ms: Optional[float] = None
    message: str
    details: Optional[str] = None


class MaterialSpec(BaseModel):
    name: str
    surface_type: str = "matte"
    estimated_roughness: float = Field(0.5, ge=0.0, le=1.0)
    estimated_metallic: float = Field(0.0, ge=0.0, le=1.0)
    notes: Optional[str] = None


class ImageAnalysisResult(BaseModel):
    object_category: str
    summary: str
    symmetry: str = "unknown"
    materials: List[MaterialSpec] = Field(default_factory=list)
    surface_patterns: List[str] = Field(default_factory=list)
    quality_warnings: List[str] = Field(default_factory=list)
    recommended_3d_settings: Dict[str, Any] = Field(default_factory=dict)
    provider: str
    model: str
    raw_response: Optional[str] = None


class MeshStats(BaseModel):
    vertices: int
    faces: int
    is_watertight: bool
    has_uvs: bool
    has_vertex_colors: bool
    has_materials: bool
    bounding_box: List[float] = Field(default_factory=list)
    file_format: str


class ModelAnalysisResult(BaseModel):
    mesh_stats: MeshStats
    ai_review: Optional[ImageAnalysisResult] = None
    improvement_tips: List[str] = Field(default_factory=list)
