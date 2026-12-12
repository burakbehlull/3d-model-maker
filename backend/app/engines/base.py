"""Base 3D engine interface"""

from abc import ABC, abstractmethod
from typing import List, Callable, Optional
from pydantic import BaseModel

from app.models.job import JobParameters, JobResult


class EngineCapabilities(BaseModel):
    """Engine capabilities description"""
    supported_formats: List[str]
    max_resolution: int
    supports_texture: bool
    supports_prompt: bool = False  # For future prompt-to-3D
    supports_image_input: bool = False
    gpu_required: bool = False


class BaseEngine(ABC):
    """Base class for all 3D generation engines"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Engine name identifier"""
        pass
    
    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable engine name"""
        pass
    
    @property
    @abstractmethod
    def capabilities(self) -> EngineCapabilities:
        """Engine capabilities"""
        pass
    
    @abstractmethod
    async def generate(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> JobResult:
        """
        Generate a 3D model based on parameters
        
        Args:
            params: Job parameters
            progress_callback: Optional callback for progress updates (progress: 0.0-1.0, message: str)
        
        Returns:
            JobResult with output file path and metadata
        """
        pass
    
    def validate_parameters(self, params: JobParameters) -> None:
        """Validate parameters against engine capabilities"""
        
        if params.output_format not in self.capabilities.supported_formats:
            raise ValueError(
                f"Format '{params.output_format}' not supported by {self.name}. "
                f"Supported: {', '.join(self.capabilities.supported_formats)}"
            )
        
        if params.resolution and params.resolution > self.capabilities.max_resolution:
            raise ValueError(
                f"Resolution {params.resolution} exceeds maximum {self.capabilities.max_resolution}"
            )
