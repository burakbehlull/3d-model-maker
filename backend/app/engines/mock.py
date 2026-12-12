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
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> JobResult:
        """Generate a mock 3D model"""
        
        self.validate_parameters(params)
        
        start_time = time.time()
        
        # Simulate generation with progress updates
        steps = 5
        for i in range(steps):
            if progress_callback:
                progress = (i + 1) / steps
                progress_callback(progress, f"Step {i + 1}/{steps}")
            
            await asyncio.sleep(0.5)  # Simulate work
        
        # Create a simple output file
        output_dir = settings.storage_outputs
        output_file = output_dir / f"mock_model_{int(time.time())}.{params.output_format}"
        
        # Write a minimal file (in production, this would be actual 3D data)
        output_file.write_text(f"Mock {params.output_format.upper()} file\nPrompt: {params.prompt or 'N/A'}")
        
        generation_time = time.time() - start_time
        
        return JobResult(
            output_file=str(output_file),
            format=params.output_format,
            file_size=output_file.stat().st_size,
            generation_time=generation_time,
            metadata={
                "engine": self.name,
                "prompt": params.prompt,
                "is_mock": True,
            }
        )
