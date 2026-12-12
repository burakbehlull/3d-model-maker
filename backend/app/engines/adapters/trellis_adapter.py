"""Trellis (VAST) 3D generation adapter"""

import os
import time
from pathlib import Path
from typing import Optional, Callable, Dict, Any
from loguru import logger
from PIL import Image

from app.engines.abstract_generators import Base3DGenerator
from app.models.job import JobParameters, JobResult
from app.models.hardware import HardwareProfile
from app.core.hardware import hardware_detector
from app.preprocessing import ImagePreprocessor
from app.config import settings


class TrellisAdapter(Base3DGenerator):
    """
    Adapter for Trellis (VAST) - Versatile Gaussian Splatting for 3D Generation
    
    Paper: https://trellis3d.github.io/
    
    Supports:
    - Image-to-3D with Gaussian Splatting
    - High-quality mesh extraction
    - PBR texture generation
    """
    
    _model_loaded: bool = False
    _pipeline = None
    
    @property
    def name(self) -> str:
        return "trellis"
    
    @property
    def display_name(self) -> str:
        return "Trellis (VAST Gaussian Splatting)"
    
    @property
    def description(self) -> str:
        return "High-quality 3D generation using Gaussian Splatting with mesh extraction"
    
    def _get_config_for_profile(self, profile: HardwareProfile) -> Dict[str, Any]:
        """Get Trellis configuration based on hardware profile"""
        
        configs = {
            HardwareProfile.LOW_VRAM: {
                "resolution": 512,
                "sparse_steps": 8,
                "slat_steps": 12,
                "mesh_resolution": 128,
                "texture_size": 512,
                "enable_pbr": False,
                "batch_size": 1,
            },
            HardwareProfile.BALANCED: {
                "resolution": 1024,
                "sparse_steps": 12,
                "slat_steps": 20,
                "mesh_resolution": 256,
                "texture_size": 1024,
                "enable_pbr": True,
                "batch_size": 1,
            },
            HardwareProfile.HIGH_DETAIL: {
                "resolution": 1024,
                "sparse_steps": 16,
                "slat_steps": 30,
                "mesh_resolution": 512,
                "texture_size": 2048,
                "enable_pbr": True,
                "batch_size": 1,
            },
        }
        
        return configs.get(profile, configs[HardwareProfile.BALANCED])
    
    def _load_model(self, device: str = "cuda"):
        """Lazy load Trellis model"""
        if self._model_loaded:
            return self._pipeline
        
        try:
            logger.info("Loading Trellis pipeline...")
            
            # Try importing Trellis
            from trellis.pipelines import TrellisImageTo3DPipeline
            from trellis.utils import render_utils, postprocessing_utils
            
            # Load pipeline
            self._pipeline = TrellisImageTo3DPipeline.from_pretrained(
                "JeffreyXiang/TRELLIS-image-large"
            )
            
            # Move to device
            if device == "cuda":
                import torch
                if torch.cuda.is_available():
                    self._pipeline = self._pipeline.to("cuda")
                else:
                    logger.warning("CUDA requested but not available, using CPU")
                    self._pipeline = self._pipeline.to("cpu")
            else:
                self._pipeline = self._pipeline.to("cpu")
            
            self._model_loaded = True
            logger.info(f"Trellis pipeline loaded on {device}")
            
            return self._pipeline
            
        except ImportError as e:
            logger.error(f"Failed to import Trellis: {e}")
            raise ValueError(
                "Trellis not installed. Install with: pip install trellis-3d"
            )
        except Exception as e:
            logger.error(f"Failed to load Trellis model: {e}")
            raise
    
    async def validate_input(self, params: JobParameters) -> None:
        """Validate input parameters"""
        if not params.input_images or len(params.input_images) == 0:
            raise ValueError("At least one input image is required for Trellis")
        
        # Check if file exists
        for img_path in params.input_images:
            if not Path(img_path).exists():
                raise ValueError(f"Input image not found: {img_path}")
    
    async def preprocess(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """Preprocess input images"""
        
        if progress_callback:
            progress_callback(0.0, "Starting preprocessing...")
        
        # Get hardware profile
        hw_info = hardware_detector.get_hardware_info()
        profile = hw_info.recommended_profile
        
        # Override if specified
        if params.hardware_profile:
            try:
                profile = HardwareProfile(params.hardware_profile)
            except ValueError:
                logger.warning(f"Invalid hardware profile: {params.hardware_profile}")
        
        config = self._get_config_for_profile(profile)
        logger.info(f"Using Trellis config for profile {profile.value}: {config}")
        
        # Preprocess first image (Trellis uses single image)
        input_image_path = params.input_images[0]
        
        if progress_callback:
            progress_callback(0.3, "Preprocessing image...")
        
        # Preprocess image
        preprocessor = ImagePreprocessor()
        processed_path = settings.storage_cache / f"trellis_preprocessed_{Path(input_image_path).name}"
        
        preprocessor.preprocess_for_3d(
            input_image_path,
            str(processed_path),
            target_size=config["resolution"],
            remove_background=True,
            center_object=True,
            normalize_light=True
        )
        
        if progress_callback:
            progress_callback(0.7, "Loading image...")
        
        # Load preprocessed image
        image = Image.open(processed_path).convert("RGBA")
        
        if progress_callback:
            progress_callback(1.0, "Preprocessing complete")
        
        return {
            "image": image,
            "config": config,
            "profile": profile,
            "processed_path": str(processed_path),
        }
    
    async def generate_mesh(
        self,
        preprocessed_data: Dict[str, Any],
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """Generate 3D mesh using Trellis"""
        
        image = preprocessed_data["image"]
        config = preprocessed_data["config"]
        
        if progress_callback:
            progress_callback(0.0, "Initializing Trellis pipeline...")
        
        # Determine device
        device = "cuda" if config.get("batch_size", 1) > 0 else "cpu"
        
        try:
            # Load model
            pipeline = self._load_model(device)
            
            if progress_callback:
                progress_callback(0.2, "Generating sparse structure...")
            
            # Run Trellis pipeline
            outputs = pipeline.run(
                image,
                sparse_steps=config["sparse_steps"],
                slat_steps=config["slat_steps"],
                mesh_resolution=config["mesh_resolution"],
            )
            
            if progress_callback:
                progress_callback(0.8, "Extracting mesh...")
            
            # Extract mesh from Gaussian Splatting
            mesh = outputs['mesh']
            
            if progress_callback:
                progress_callback(1.0, "Mesh generation complete")
            
            return {
                "mesh": mesh,
                "config": config,
                "outputs": outputs,
            }
            
        except Exception as e:
            logger.error(f"Trellis mesh generation failed: {e}")
            raise ValueError(f"Failed to generate mesh with Trellis: {str(e)}")
    
    async def generate_texture(
        self,
        mesh_data: Dict[str, Any],
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """Generate textures (PBR if enabled)"""
        
        if not params.with_texture:
            return {"textures": None}
        
        config = mesh_data["config"]
        
        if progress_callback:
            progress_callback(0.0, "Generating textures...")
        
        try:
            # Trellis includes texture in mesh output
            outputs = mesh_data["outputs"]
            
            # Extract textures
            textures = {
                "albedo": outputs.get("albedo"),
                "normal": outputs.get("normal") if config["enable_pbr"] else None,
                "roughness": outputs.get("roughness") if config["enable_pbr"] else None,
                "metallic": outputs.get("metallic") if config["enable_pbr"] else None,
            }
            
            if progress_callback:
                progress_callback(1.0, "Texture generation complete")
            
            return {"textures": textures, "config": config}
            
        except Exception as e:
            logger.warning(f"Texture generation failed: {e}, continuing without textures")
            return {"textures": None}
    
    async def export_model(
        self,
        mesh_data: Dict[str, Any],
        texture_data: Optional[Dict[str, Any]],
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> JobResult:
        """Export 3D model to file"""
        
        if progress_callback:
            progress_callback(0.0, f"Exporting to {params.output_format}...")
        
        mesh = mesh_data["mesh"]
        config = mesh_data["config"]
        
        # Create output filename
        output_dir = settings.storage_outputs
        timestamp = int(time.time())
        output_file = output_dir / f"trellis_{timestamp}.{params.output_format}"
        
        try:
            # Export based on format
            if params.output_format == "glb":
                mesh.export(str(output_file), file_type="glb")
            elif params.output_format == "obj":
                mesh.export(str(output_file), file_type="obj")
            elif params.output_format == "ply":
                mesh.export(str(output_file), file_type="ply")
            elif params.output_format == "stl":
                mesh.export(str(output_file), file_type="stl")
            else:
                raise ValueError(f"Unsupported format: {params.output_format}")
            
            if progress_callback:
                progress_callback(1.0, "Export complete")
            
            # Get file size
            file_size = output_file.stat().st_size
            
            return JobResult(
                output_file=str(output_file),
                format=params.output_format,
                file_size=file_size,
                generation_time=0.0,  # Will be calculated by job queue
                metadata={
                    "engine": self.name,
                    "profile": mesh_data.get("profile", "unknown").value if hasattr(mesh_data.get("profile"), "value") else "unknown",
                    "resolution": config["resolution"],
                    "mesh_resolution": config["mesh_resolution"],
                    "sparse_steps": config["sparse_steps"],
                    "slat_steps": config["slat_steps"],
                    "pbr_enabled": config.get("enable_pbr", False),
                }
            )
            
        except Exception as e:
            logger.error(f"Export failed: {e}")
            raise ValueError(f"Failed to export model: {str(e)}")
