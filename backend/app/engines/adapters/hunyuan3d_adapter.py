"""Hunyuan3D (Tencent) adapter"""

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


class Hunyuan3DAdapter(Base3DGenerator):
    """
    Adapter for Hunyuan3D - Tencent's unified 3D content generation
    
    Paper: https://github.com/Tencent/Hunyuan3D-1
    
    Supports:
    - Single image to 3D
    - Text to 3D (via text-to-image + image-to-3D)
    - High-quality textures
    - Multiple output formats
    """
    
    _model_loaded: bool = False
    _pipeline = None
    
    @property
    def name(self) -> str:
        return "hunyuan3d"
    
    @property
    def display_name(self) -> str:
        return "Hunyuan3D (Tencent)"
    
    @property
    def description(self) -> str:
        return "Tencent's unified 3D content generation with high-quality textures"
    
    def _get_config_for_profile(self, profile: HardwareProfile) -> Dict[str, Any]:
        """Get Hunyuan3D configuration based on hardware profile"""
        
        configs = {
            HardwareProfile.LOW_VRAM: {
                "image_resolution": 512,
                "inference_steps": 15,
                "guidance_scale": 5.0,
                "octree_depth": 6,
                "texture_resolution": 512,
                "enable_pbr": False,
                "use_half_precision": True,
            },
            HardwareProfile.BALANCED: {
                "image_resolution": 1024,
                "inference_steps": 25,
                "guidance_scale": 7.5,
                "octree_depth": 7,
                "texture_resolution": 1024,
                "enable_pbr": True,
                "use_half_precision": True,
            },
            HardwareProfile.HIGH_DETAIL: {
                "image_resolution": 1024,
                "inference_steps": 50,
                "guidance_scale": 7.5,
                "octree_depth": 8,
                "texture_resolution": 2048,
                "enable_pbr": True,
                "use_half_precision": False,
            },
        }
        
        return configs.get(profile, configs[HardwareProfile.BALANCED])
    
    def _load_model(self, device: str = "cuda", use_half_precision: bool = True):
        """Lazy load Hunyuan3D model"""
        if self._model_loaded:
            return self._pipeline
        
        try:
            logger.info("Loading Hunyuan3D pipeline...")
            
            # Try importing Hunyuan3D
            from hunyuan3d import Hunyuan3DPipeline
            
            # Load pipeline
            model_path = "tencent/Hunyuan3D-1"
            
            self._pipeline = Hunyuan3DPipeline.from_pretrained(
                model_path,
                torch_dtype="float16" if use_half_precision else "float32"
            )
            
            # Move to device
            if device == "cuda":
                import torch
                if torch.cuda.is_available():
                    self._pipeline = self._pipeline.to("cuda")
                    if use_half_precision:
                        self._pipeline = self._pipeline.half()
                else:
                    logger.warning("CUDA requested but not available, using CPU")
                    self._pipeline = self._pipeline.to("cpu")
            else:
                self._pipeline = self._pipeline.to("cpu")
            
            self._model_loaded = True
            logger.info(f"Hunyuan3D pipeline loaded on {device}")
            
            return self._pipeline
            
        except ImportError as e:
            logger.error(f"Failed to import Hunyuan3D: {e}")
            raise ValueError(
                "Hunyuan3D not installed. Install from: "
                "https://github.com/Tencent/Hunyuan3D-1"
            )
        except Exception as e:
            logger.error(f"Failed to load Hunyuan3D model: {e}")
            raise
    
    async def validate_input(self, params: JobParameters) -> None:
        """Validate input parameters"""
        if not params.input_images or len(params.input_images) == 0:
            raise ValueError("At least one input image is required for Hunyuan3D")
        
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
        logger.info(f"Using Hunyuan3D config for profile {profile.value}: {config}")
        
        # Preprocess first image
        input_image_path = params.input_images[0]
        
        if progress_callback:
            progress_callback(0.3, "Preprocessing image...")
        
        # Preprocess image
        preprocessor = ImagePreprocessor()
        processed_path = settings.storage_cache / f"hunyuan3d_preprocessed_{Path(input_image_path).name}"
        
        preprocessor.preprocess_for_3d(
            input_image_path,
            str(processed_path),
            target_size=config["image_resolution"],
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
        """Generate 3D mesh using Hunyuan3D"""
        
        image = preprocessed_data["image"]
        config = preprocessed_data["config"]
        
        if progress_callback:
            progress_callback(0.0, "Initializing Hunyuan3D pipeline...")
        
        # Determine device
        device = "cuda"  # Hunyuan3D typically requires CUDA
        
        try:
            # Load model
            pipeline = self._load_model(device, config["use_half_precision"])
            
            if progress_callback:
                progress_callback(0.1, "Running 3D reconstruction...")
            
            # Custom progress callback for pipeline
            def pipeline_progress(step: int, total_steps: int):
                progress = 0.1 + (step / total_steps) * 0.7  # 10% to 80%
                if progress_callback:
                    progress_callback(progress, f"Reconstruction step {step}/{total_steps}")
            
            # Run Hunyuan3D pipeline
            outputs = pipeline(
                image=image,
                num_inference_steps=config["inference_steps"],
                guidance_scale=config["guidance_scale"],
                octree_depth=config["octree_depth"],
                callback=pipeline_progress,
            )
            
            if progress_callback:
                progress_callback(0.9, "Extracting mesh...")
            
            # Extract mesh
            mesh = outputs.mesh
            
            if progress_callback:
                progress_callback(1.0, "Mesh generation complete")
            
            return {
                "mesh": mesh,
                "config": config,
                "outputs": outputs,
            }
            
        except Exception as e:
            logger.error(f"Hunyuan3D mesh generation failed: {e}")
            
            # Check for OOM error
            if "out of memory" in str(e).lower():
                raise ValueError(
                    "GPU out of memory. Try:\n"
                    "1. Using a lower hardware profile (low_vram)\n"
                    "2. Reducing image resolution\n"
                    "3. Closing other GPU applications"
                )
            
            raise ValueError(f"Failed to generate mesh with Hunyuan3D: {str(e)}")
    
    async def generate_texture(
        self,
        mesh_data: Dict[str, Any],
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """Generate textures"""
        
        if not params.with_texture:
            return {"textures": None}
        
        config = mesh_data["config"]
        
        if progress_callback:
            progress_callback(0.0, "Generating textures...")
        
        try:
            # Hunyuan3D includes texture in output
            outputs = mesh_data["outputs"]
            
            # Extract textures
            textures = {
                "albedo": outputs.texture_map,
                "normal": outputs.normal_map if config["enable_pbr"] else None,
                "roughness": outputs.roughness_map if config["enable_pbr"] else None,
                "metallic": outputs.metallic_map if config["enable_pbr"] else None,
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
        output_file = output_dir / f"hunyuan3d_{timestamp}.{params.output_format}"
        
        try:
            # Export based on format
            import trimesh
            
            # Convert to trimesh if needed
            if not isinstance(mesh, trimesh.Trimesh):
                # Assuming mesh has vertices and faces
                mesh = trimesh.Trimesh(
                    vertices=mesh.vertices,
                    faces=mesh.faces
                )
            
            # Export
            mesh.export(str(output_file))
            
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
                    "image_resolution": config["image_resolution"],
                    "inference_steps": config["inference_steps"],
                    "guidance_scale": config["guidance_scale"],
                    "octree_depth": config["octree_depth"],
                    "pbr_enabled": config.get("enable_pbr", False),
                }
            )
            
        except Exception as e:
            logger.error(f"Export failed: {e}")
            raise ValueError(f"Failed to export model: {str(e)}")
