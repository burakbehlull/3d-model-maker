"""Abstract base classes for 3D generation pipelines"""

from abc import ABC, abstractmethod
from typing import List, Callable, Optional, Dict, Any
from pydantic import BaseModel

from app.models.job import JobParameters, JobResult


class Base3DGenerator(ABC):
    """
    Abstract base class for 3D mesh generation engines
    
    This interface should be implemented by any engine that generates
    3D models from images or other inputs (not prompts).
    
    Examples: Image-to-3D, Multi-view-to-3D, Depth-to-3D
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for this generator"""
        pass
    
    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable name"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Brief description of what this generator does"""
        pass
    
    @abstractmethod
    async def validate_input(self, params: JobParameters) -> None:
        """
        Validate input parameters before generation
        
        Args:
            params: Job parameters to validate
            
        Raises:
            ValueError: If parameters are invalid
        """
        pass
    
    @abstractmethod
    async def preprocess(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Preprocess input data (images, etc.)
        
        Args:
            params: Job parameters
            progress_callback: Optional callback(progress: 0.0-1.0, message: str)
            
        Returns:
            Dictionary with preprocessed data
        """
        pass
    
    @abstractmethod
    async def generate_mesh(
        self,
        preprocessed_data: Dict[str, Any],
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Generate 3D mesh from preprocessed data
        
        Args:
            preprocessed_data: Output from preprocess()
            params: Job parameters
            progress_callback: Optional callback(progress: 0.0-1.0, message: str)
            
        Returns:
            Dictionary with mesh data (vertices, faces, etc.)
        """
        pass
    
    @abstractmethod
    async def generate_texture(
        self,
        mesh_data: Dict[str, Any],
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Generate or extract textures for the mesh
        
        Args:
            mesh_data: Output from generate_mesh()
            params: Job parameters
            progress_callback: Optional callback(progress: 0.0-1.0, message: str)
            
        Returns:
            Dictionary with texture data
        """
        pass
    
    @abstractmethod
    async def export_model(
        self,
        mesh_data: Dict[str, Any],
        texture_data: Optional[Dict[str, Any]],
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> JobResult:
        """
        Export the 3D model to requested format
        
        Args:
            mesh_data: Output from generate_mesh()
            texture_data: Output from generate_texture() (can be None)
            params: Job parameters
            progress_callback: Optional callback(progress: 0.0-1.0, message: str)
            
        Returns:
            JobResult with output file path and metadata
        """
        pass
    
    async def generate(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str, Optional[str]], None]] = None
    ) -> JobResult:
        """
        Full generation pipeline with stage tracking
        
        This is the main entry point that coordinates all stages.
        Override this only if you need custom pipeline logic.
        
        Args:
            params: Job parameters
            progress_callback: Optional callback(progress: 0.0-1.0, message: str, stage: str)
            
        Returns:
            JobResult with output file path and metadata
        """
        # Validate
        await self.validate_input(params)
        
        # Helper to call progress with stage info
        def report_progress(progress: float, message: str, stage: str):
            if progress_callback:
                progress_callback(progress, message, stage)
        
        # Stage 1: Preprocessing (0-20%)
        report_progress(0.0, "Starting preprocessing...", "preprocessing")
        preprocessed = await self.preprocess(params, progress_callback)
        report_progress(0.2, "Preprocessing complete", "preprocessing")
        
        # Stage 2: Mesh generation (20-60%)
        report_progress(0.2, "Generating 3D mesh...", "generating_mesh")
        mesh_data = await self.generate_mesh(preprocessed, params, progress_callback)
        report_progress(0.6, "Mesh generation complete", "generating_mesh")
        
        # Stage 3: Texturing (60-85%)
        texture_data = None
        if params.with_texture:
            report_progress(0.6, "Generating textures...", "texturing")
            texture_data = await self.generate_texture(mesh_data, params, progress_callback)
            report_progress(0.85, "Texturing complete", "texturing")
        else:
            report_progress(0.85, "Skipping textures", "texturing")
        
        # Stage 4: Export (85-100%)
        report_progress(0.85, f"Exporting to {params.output_format}...", "exporting")
        result = await self.export_model(mesh_data, texture_data, params, progress_callback)
        report_progress(1.0, "Export complete", "exporting")
        
        return result


class BasePromptToImage(ABC):
    """
    Abstract base class for prompt-to-image generation
    
    This interface should be implemented by any engine that generates
    images from text prompts (e.g., Stable Diffusion, DALL-E).
    
    These can be chained with Base3DGenerator implementations for
    full prompt-to-3D pipelines.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for this generator"""
        pass
    
    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable name"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Brief description of capabilities"""
        pass
    
    @abstractmethod
    async def validate_prompt(self, params: JobParameters) -> None:
        """
        Validate prompt parameters
        
        Args:
            params: Job parameters with prompt, negative_prompt, etc.
            
        Raises:
            ValueError: If prompt parameters are invalid
        """
        pass
    
    @abstractmethod
    async def generate_images(
        self,
        params: JobParameters,
        num_images: int = 1,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> List[str]:
        """
        Generate images from text prompt
        
        Args:
            params: Job parameters with prompt settings
            num_images: Number of images to generate
            progress_callback: Optional callback(progress: 0.0-1.0, message: str)
            
        Returns:
            List of paths to generated image files
        """
        pass
    
    @abstractmethod
    async def refine_image(
        self,
        image_path: str,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> str:
        """
        Refine or upscale a generated image (optional step)
        
        Args:
            image_path: Path to image to refine
            params: Job parameters
            progress_callback: Optional callback(progress: 0.0-1.0, message: str)
            
        Returns:
            Path to refined image file
        """
        pass


class PromptTo3DPipeline(ABC):
    """
    Abstract base class for complete prompt-to-3D pipelines
    
    This combines BasePromptToImage and Base3DGenerator to create
    a full text-to-3D pipeline.
    """
    
    def __init__(
        self,
        prompt_to_image: BasePromptToImage,
        image_to_3d: Base3DGenerator
    ):
        """
        Initialize pipeline with component generators
        
        Args:
            prompt_to_image: Prompt-to-image generator
            image_to_3d: Image-to-3D generator
        """
        self.prompt_to_image = prompt_to_image
        self.image_to_3d = image_to_3d
    
    async def generate_from_prompt(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str, Optional[str]], None]] = None
    ) -> JobResult:
        """
        Generate 3D model from text prompt
        
        Args:
            params: Job parameters with prompt
            progress_callback: Optional callback(progress, message, stage)
            
        Returns:
            JobResult with 3D model
        """
        # Stage 1: Generate image from prompt (0-40%)
        if progress_callback:
            progress_callback(0.0, "Generating image from prompt...", "prompt_to_image")
        
        images = await self.prompt_to_image.generate_images(params, num_images=1)
        
        if not images:
            raise ValueError("No images generated from prompt")
        
        if progress_callback:
            progress_callback(0.4, "Image generated successfully", "prompt_to_image")
        
        # Stage 2: Convert image to 3D (40-100%)
        # Update params with generated image
        params.input_images = images
        
        result = await self.image_to_3d.generate(params, progress_callback)
        
        return result
