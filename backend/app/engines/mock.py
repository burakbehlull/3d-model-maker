"""Mock 3D engine for testing"""

import asyncio
import time
from pathlib import Path
from typing import Optional, Callable

from app.engines.base import BaseEngine, EngineCapabilities
from app.models.job import JobParameters, JobResult
from app.config import settings


class MockEngine(BaseEngine):
    """Mock engine that generates simple test models"""
    
    @property
    def name(self) -> str:
        return "mock"
    
    @property
    def display_name(self) -> str:
        return "Mock Engine (Testing)"
    
    @property
    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supported_formats=["glb", "obj", "stl"],
            max_resolution=2048,
            supports_texture=True,
            supports_prompt=True,
            supports_image_input=False,
            gpu_required=False,
        )
    
    async def generate(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str, Optional[str]], None]] = None
    ) -> JobResult:
        """Generate a mock 3D model with stage tracking"""
        
        self.validate_parameters(params)
        
        start_time = time.time()
        
        # Helper function for progress reporting with stage
        def report_progress(progress: float, message: str, stage: str):
            if progress_callback:
                # Try new signature with stage parameter
                try:
                    progress_callback(progress, message, stage)
                except TypeError:
                    # Fallback to old signature if stage parameter not supported
                    progress_callback(progress, message)
        
        # Stage 1: Preprocessing (0-20%)
        report_progress(0.0, "Preprocessing input...", "preprocessing")
        await asyncio.sleep(0.5)
        report_progress(0.2, "Preprocessing complete", "preprocessing")
        
        # Stage 2: Generating mesh (20-60%)
        report_progress(0.2, "Generating 3D mesh...", "generating_mesh")
        await asyncio.sleep(1.0)
        report_progress(0.4, "Building geometry...", "generating_mesh")
        await asyncio.sleep(0.5)
        report_progress(0.6, "Mesh generation complete", "generating_mesh")
        
        # Stage 3: Texturing (60-85%) - only if with_texture
        if params.with_texture:
            report_progress(0.6, "Generating textures...", "texturing")
            await asyncio.sleep(0.8)
            report_progress(0.75, "Applying materials...", "texturing")
            await asyncio.sleep(0.3)
            report_progress(0.85, "Texturing complete", "texturing")
        else:
            report_progress(0.85, "Skipping textures", "texturing")
        
        # Stage 4: Exporting (85-100%)
        report_progress(0.85, f"Exporting to {params.output_format}...", "exporting")
        await asyncio.sleep(0.4)
        
        # Create a simple output file
        output_dir = settings.storage_outputs
        output_file = output_dir / f"mock_model_{int(time.time())}.{params.output_format}"
        
        # Write a minimal file (in production, this would be actual 3D data)
        content = [
            f"Mock {params.output_format.upper()} file",
            f"Prompt: {params.prompt or 'N/A'}",
            f"Images: {len(params.input_images or [])}",
            f"Quality: {params.quality}",
            f"Mesh Detail: {params.mesh_detail}",
            f"With Texture: {params.with_texture}",
        ]
        output_file.write_text("\n".join(content))
        
        report_progress(1.0, "Export complete", "exporting")
        
        generation_time = time.time() - start_time
        
        return JobResult(
            output_file=str(output_file),
            format=params.output_format,
            file_size=output_file.stat().st_size,
            generation_time=generation_time,
            metadata={
                "engine": self.name,
                "prompt": params.prompt,
                "quality": params.quality,
                "is_mock": True,
            }
        )
