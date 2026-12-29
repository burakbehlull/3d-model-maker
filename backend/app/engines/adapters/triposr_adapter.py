"""TripoSR (Stability AI) 3D generation adapter"""

import os
import time
import torch
import numpy as np
from pathlib import Path
from typing import Optional, Callable
from loguru import logger
from PIL import Image

from app.engines.base import BaseEngine, EngineCapabilities
from app.models.job import JobParameters, JobResult
from app.config import settings


class TripoSRAdapter(BaseEngine):
    """
    TripoSR (Stability AI) - Fast image-to-3D generation
    
    Features:
    - GPU-accelerated
    - Fast inference (~5-30 seconds)
    - Good quality meshes
    - Lower VRAM requirements (4-8 GB)
    
    GitHub: https://github.com/VAST-AI-Research/TripoSR
    """
    
    _model_loaded: bool = False
    _model = None
    _device = None
    
    @property
    def name(self) -> str:
        return "triposr"
    
    @property
    def display_name(self) -> str:
        return "TripoSR (Stability AI - GPU)"
    
    @property
    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supported_formats=["glb", "obj", "stl", "ply"],
            max_resolution=2048,
            supports_texture=True,
            supports_image_input=True,
            gpu_required=True,
        )
    
    def _check_gpu(self) -> str:
        """Check GPU availability and return device"""
        if not torch.cuda.is_available():
            raise RuntimeError(
                "CUDA not available. TripoSR requires GPU.\n"
                "Solutions:\n"
                "1. Install PyTorch with CUDA: pip install torch --index-url https://download.pytorch.org/whl/cu118\n"
                "2. Update NVIDIA drivers\n"
                "3. Use Cloud API instead (no GPU required)"
            )
        
        device = "cuda"
        gpu_name = torch.cuda.get_device_name(0)
        vram_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
        
        logger.info(f"Using GPU: {gpu_name} ({vram_gb:.1f} GB VRAM)")
        
        return device
    
    def _load_model(self):
        """Load TripoSR model"""
        if self._model_loaded:
            return
        
        try:
            logger.info("Loading TripoSR model...")
            
            # Check GPU
            self._device = self._check_gpu()
            
            # Import TripoSR
            try:
                from tsr.system import TSR
            except ImportError:
                raise ImportError(
                    "TripoSR not installed. Install with:\n"
                    "  pip install git+https://github.com/VAST-AI-Research/TripoSR.git\n"
                    "or run:\n"
                    "  setup-triposr.bat"
                )
            
            # Load model from HuggingFace
            logger.info("Downloading TripoSR model from HuggingFace (first time only)...")
            self._model = TSR.from_pretrained(
                "stabilityai/TripoSR",
                config_name="config.yaml",
                weight_name="model.ckpt",
            )
            
            # Set chunk size for memory efficiency
            self._model.renderer.set_chunk_size(8192)
            self._model.to(self._device)
            
            self._model_loaded = True
            logger.info("✓ TripoSR model loaded successfully")
        
        except Exception as e:
            logger.error(f"Failed to load TripoSR: {e}")
            raise RuntimeError(f"TripoSR initialization failed: {str(e)}")
    
    async def generate(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> JobResult:
        """Generate 3D model from image using TripoSR"""
        
        start_time = time.time()
        
        try:
            # Load model
            if progress_callback:
                progress_callback(0.05, "Loading AI model...")
            
            self._load_model()
            
            # Preprocess image
            if progress_callback:
                progress_callback(0.15, "Preprocessing image...")
            
            image_path = params.input_images[0]
            image = Image.open(image_path).convert("RGB")
            
            # Background removal for clean 3D geometry
            if getattr(params, "with_background_removal", True):
                try:
                    from app.preprocessing import BackgroundRemover
                    remover = BackgroundRemover()
                    rgba = remover.remove_background(image)
                    bg = Image.new("RGB", rgba.size, (127, 127, 127))
                    bg.paste(rgba, mask=rgba.split()[3] if rgba.mode == "RGBA" else None)
                    image = bg
                    logger.info("Applied background removal before TripoSR inference")
                except Exception as bg_err:
                    logger.warning(f"Background removal skipped: {bg_err}")
            
            # Resize to optimal size
            max_size = 512  # TripoSR optimal input
            image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            
            logger.info(f"Processing image: {image.size}")
            
            # Generate 3D
            if progress_callback:
                progress_callback(0.3, "Generating 3D representation...")
            
            with torch.no_grad():
                # Run inference
                scene_codes = self._model([image], device=self._device)
            
            if progress_callback:
                progress_callback(0.6, "Extracting mesh...")
            
            # Extract mesh
            meshes = self._model.extract_mesh(scene_codes, resolution=256)
            mesh = meshes[0]
            
            # Clean mesh
            if progress_callback:
                progress_callback(0.8, "Optimizing mesh...")
            
            # Remove unreferenced vertices
            mesh = mesh.apply_transform(np.eye(4))  # Normalize
            
            # Save mesh
            if progress_callback:
                progress_callback(0.9, "Saving model...")
            
            output_path = settings.storage_outputs / f"triposr_{int(time.time())}.{params.output_format}"
            mesh.export(str(output_path))
            
            generation_time = time.time() - start_time
            
            if progress_callback:
                progress_callback(1.0, "Complete!")
            
            logger.info(f"✓ Generation complete in {generation_time:.1f}s")
            
            return JobResult(
                output_file=str(output_path),
                format=params.output_format,
                file_size=output_path.stat().st_size,
                generation_time=generation_time,
                metadata={
                    "engine": "triposr",
                    "device": self._device,
                    "gpu": torch.cuda.get_device_name(0),
                    "vertices": len(mesh.vertices),
                    "faces": len(mesh.faces),
                    "quality": params.quality,
                }
            )
        
        except Exception as e:
            logger.error(f"TripoSR generation failed: {e}")
            raise RuntimeError(f"3D generation failed: {str(e)}")
