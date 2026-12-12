"""Background removal with BiRefNet and rembg fallback"""

import os
from pathlib import Path
from typing import Optional
from PIL import Image
from loguru import logger
import numpy as np


class BackgroundRemover:
    """
    Remove background from images using BiRefNet (preferred) or rembg (fallback)
    """
    
    _birefnet_available: Optional[bool] = None
    _rembg_available: Optional[bool] = None
    _birefnet_model = None
    _rembg_session = None
    
    @classmethod
    def _check_birefnet(cls) -> bool:
        """Check if BiRefNet is available"""
        if cls._birefnet_available is None:
            try:
                # Try importing BiRefNet dependencies
                import torch
                from transformers import AutoModelForImageSegmentation
                
                cls._birefnet_available = True
                logger.info("BiRefNet dependencies available")
            except ImportError as e:
                cls._birefnet_available = False
                logger.info(f"BiRefNet not available: {e}")
        
        return cls._birefnet_available
    
    @classmethod
    def _check_rembg(cls) -> bool:
        """Check if rembg is available"""
        if cls._rembg_available is None:
            try:
                from rembg import remove, new_session
                cls._rembg_available = True
                logger.info("rembg library available")
            except ImportError as e:
                cls._rembg_available = False
                logger.warning(f"rembg not available: {e}")
        
        return cls._rembg_available
    
    @classmethod
    def _load_birefnet_model(cls, device: str = "cuda"):
        """Lazy load BiRefNet model"""
        if cls._birefnet_model is None and cls._check_birefnet():
            try:
                import torch
                from transformers import AutoModelForImageSegmentation
                
                logger.info("Loading BiRefNet model...")
                
                # Use a lightweight BiRefNet model
                model_name = "ZhengPeng7/BiRefNet"
                
                cls._birefnet_model = AutoModelForImageSegmentation.from_pretrained(
                    model_name,
                    trust_remote_code=True
                )
                
                # Move to device
                if device == "cuda" and torch.cuda.is_available():
                    cls._birefnet_model = cls._birefnet_model.to("cuda")
                else:
                    cls._birefnet_model = cls._birefnet_model.to("cpu")
                    device = "cpu"
                
                cls._birefnet_model.eval()
                logger.info(f"BiRefNet model loaded on {device}")
                
            except Exception as e:
                logger.error(f"Failed to load BiRefNet model: {e}")
                cls._birefnet_model = None
                cls._birefnet_available = False
        
        return cls._birefnet_model
    
    @classmethod
    def _load_rembg_session(cls):
        """Lazy load rembg session"""
        if cls._rembg_session is None and cls._check_rembg():
            try:
                from rembg import new_session
                
                logger.info("Creating rembg session...")
                # Use u2net model (good balance of speed and quality)
                cls._rembg_session = new_session("u2net")
                logger.info("rembg session created")
                
            except Exception as e:
                logger.error(f"Failed to create rembg session: {e}")
                cls._rembg_session = None
                cls._rembg_available = False
        
        return cls._rembg_session
    
    @classmethod
    def remove_background(
        cls,
        image_path: str,
        output_path: str,
        method: str = "auto",
        alpha_matting: bool = False,
        device: str = "cuda"
    ) -> str:
        """
        Remove background from an image
        
        Args:
            image_path: Path to input image
            output_path: Path to save output image (with alpha channel)
            method: "auto", "birefnet", or "rembg"
            alpha_matting: Enable alpha matting for better edges (rembg only)
            device: "cuda" or "cpu" for BiRefNet
            
        Returns:
            Path to output image
            
        Raises:
            ValueError: If no background removal method is available
        """
        # Load input image
        input_image = Image.open(image_path).convert("RGB")
        logger.info(f"Processing image: {image_path} ({input_image.size})")
        
        output_image = None
        method_used = None
        
        # Try BiRefNet first (if available and not explicitly using rembg)
        if method in ["auto", "birefnet"] and cls._check_birefnet():
            try:
                output_image = cls._remove_with_birefnet(input_image, device)
                method_used = "birefnet"
                logger.info("Background removed using BiRefNet")
            except Exception as e:
                logger.warning(f"BiRefNet failed: {e}, falling back to rembg")
                output_image = None
        
        # Fallback to rembg
        if output_image is None and cls._check_rembg():
            try:
                output_image = cls._remove_with_rembg(
                    input_image,
                    alpha_matting=alpha_matting
                )
                method_used = "rembg"
                logger.info("Background removed using rembg")
            except Exception as e:
                logger.error(f"rembg failed: {e}")
                output_image = None
        
        # If both failed, raise error
        if output_image is None:
            raise ValueError(
                "No background removal method available. "
                "Install either BiRefNet (transformers, torch) or rembg."
            )
        
        # Save output
        output_image.save(output_path, "PNG")
        logger.info(f"Saved background-removed image to: {output_path} (method: {method_used})")
        
        return output_path
    
    @classmethod
    def _remove_with_birefnet(cls, image: Image.Image, device: str = "cuda") -> Image.Image:
        """Remove background using BiRefNet"""
        import torch
        from torchvision import transforms
        
        model = cls._load_birefnet_model(device)
        if model is None:
            raise RuntimeError("BiRefNet model not available")
        
        # Prepare image
        transform = transforms.Compose([
            transforms.Resize((1024, 1024)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        input_tensor = transform(image).unsqueeze(0)
        
        if device == "cuda" and torch.cuda.is_available():
            input_tensor = input_tensor.to("cuda")
        
        # Run inference
        with torch.no_grad():
            output = model(input_tensor)
            mask = torch.sigmoid(output[0, 0]).cpu().numpy()
        
        # Resize mask to original image size
        mask_image = Image.fromarray((mask * 255).astype(np.uint8))
        mask_image = mask_image.resize(image.size, Image.Resampling.LANCZOS)
        
        # Apply mask
        image_array = np.array(image)
        mask_array = np.array(mask_image)
        
        # Create RGBA image
        rgba = np.dstack((image_array, mask_array))
        result = Image.fromarray(rgba, "RGBA")
        
        return result
    
    @classmethod
    def _remove_with_rembg(cls, image: Image.Image, alpha_matting: bool = False) -> Image.Image:
        """Remove background using rembg"""
        from rembg import remove
        
        session = cls._load_rembg_session()
        
        # Convert PIL Image to bytes
        import io
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        # Remove background
        output_bytes = remove(
            img_byte_arr.read(),
            session=session,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=240,
            alpha_matting_background_threshold=10,
        )
        
        # Convert back to PIL Image
        result = Image.open(io.BytesIO(output_bytes))
        
        return result
    
    @classmethod
    def cleanup_models(cls):
        """Clean up loaded models to free memory"""
        if cls._birefnet_model is not None:
            try:
                import torch
                del cls._birefnet_model
                cls._birefnet_model = None
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                logger.info("BiRefNet model cleaned up")
            except Exception as e:
                logger.warning(f"Error cleaning up BiRefNet: {e}")
        
        if cls._rembg_session is not None:
            try:
                del cls._rembg_session
                cls._rembg_session = None
                logger.info("rembg session cleaned up")
            except Exception as e:
                logger.warning(f"Error cleaning up rembg: {e}")


# Singleton instance
background_remover = BackgroundRemover()
