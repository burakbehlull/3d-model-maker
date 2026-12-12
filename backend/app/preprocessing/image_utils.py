"""Image preprocessing utilities"""

from pathlib import Path
from typing import Tuple, Optional
from PIL import Image, ImageOps
import numpy as np
from loguru import logger


class ImagePreprocessor:
    """Image preprocessing utilities for 3D generation"""
    
    @staticmethod
    def center_and_crop(
        image: Image.Image,
        target_size: int = 512,
        padding: int = 20
    ) -> Image.Image:
        """
        Center the object and crop to square with padding
        
        Args:
            image: Input image (should have alpha channel for best results)
            target_size: Target square size
            padding: Padding around object in pixels
            
        Returns:
            Centered and cropped image
        """
        # Ensure RGBA
        if image.mode != "RGBA":
            image = image.convert("RGBA")
        
        # Get the bounding box of non-transparent pixels
        bbox = image.getbbox()
        
        if bbox:
            # Crop to bounding box
            cropped = image.crop(bbox)
            
            # Calculate square size with padding
            width, height = cropped.size
            max_dim = max(width, height) + 2 * padding
            
            # Create new square image
            centered = Image.new("RGBA", (max_dim, max_dim), (0, 0, 0, 0))
            
            # Paste cropped image in center
            x_offset = (max_dim - width) // 2
            y_offset = (max_dim - height) // 2
            centered.paste(cropped, (x_offset, y_offset))
            
            # Resize to target size
            result = centered.resize((target_size, target_size), Image.Resampling.LANCZOS)
            
            logger.debug(f"Centered image: {image.size} -> {bbox} -> {result.size}")
            
        else:
            # No non-transparent pixels found, just resize
            result = image.resize((target_size, target_size), Image.Resampling.LANCZOS)
            logger.warning("No bounding box found, image might be fully transparent")
        
        return result
    
    @staticmethod
    def normalize_lighting(image: Image.Image) -> Image.Image:
        """
        Normalize lighting conditions
        
        Args:
            image: Input image
            
        Returns:
            Image with normalized lighting
        """
        # Convert to RGB for processing
        rgb = image.convert("RGB")
        
        # Auto-contrast to improve lighting
        rgb = ImageOps.autocontrast(rgb, cutoff=1)
        
        # If original had alpha, restore it
        if image.mode == "RGBA":
            alpha = image.split()[3]
            rgb.putalpha(alpha)
        
        return rgb
    
    @staticmethod
    def ensure_minimum_resolution(
        image: Image.Image,
        min_size: int = 512
    ) -> Image.Image:
        """
        Ensure image meets minimum resolution requirement
        
        Args:
            image: Input image
            min_size: Minimum width/height
            
        Returns:
            Upscaled image if needed
        """
        width, height = image.size
        
        if width < min_size or height < min_size:
            # Calculate scale factor
            scale = max(min_size / width, min_size / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            logger.info(f"Upscaling image from {image.size} to ({new_width}, {new_height})")
            
            # Use high-quality resampling
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return image
    
    @staticmethod
    def create_views(
        image: Image.Image,
        num_views: int = 4
    ) -> list[Image.Image]:
        """
        Create multiple views of the same image with slight rotations
        (Placeholder for multi-view generation)
        
        Args:
            image: Input image
            num_views: Number of views to generate
            
        Returns:
            List of images (currently just returns the same image)
        """
        # For now, just return the same image
        # In future, this could generate rotated views or use a view synthesis model
        logger.info(f"Creating {num_views} views (currently returning same image)")
        return [image] * num_views
    
    @staticmethod
    def save_preprocessing_debug(
        original: Image.Image,
        processed: Image.Image,
        output_dir: Path,
        prefix: str = "debug"
    ):
        """
        Save debug images for preprocessing pipeline
        
        Args:
            original: Original input image
            processed: Processed output image
            output_dir: Directory to save debug images
            prefix: Filename prefix
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        original.save(output_dir / f"{prefix}_original.png")
        processed.save(output_dir / f"{prefix}_processed.png")
        
        logger.debug(f"Saved preprocessing debug images to {output_dir}")
    
    @staticmethod
    def preprocess_for_3d(
        image_path: str,
        output_path: str,
        target_size: int = 512,
        remove_background: bool = True,
        center_object: bool = True,
        normalize_light: bool = True
    ) -> str:
        """
        Full preprocessing pipeline for 3D generation
        
        Args:
            image_path: Path to input image
            output_path: Path to save processed image
            target_size: Target resolution
            remove_background: Whether to remove background
            center_object: Whether to center and crop object
            normalize_light: Whether to normalize lighting
            
        Returns:
            Path to processed image
        """
        from app.preprocessing.background_removal import background_remover
        
        logger.info(f"Preprocessing image: {image_path}")
        
        # Load image
        image = Image.open(image_path)
        
        # Ensure minimum resolution
        image = ImagePreprocessor.ensure_minimum_resolution(image, target_size)
        
        # Remove background if requested
        if remove_background:
            temp_path = Path(output_path).parent / f"temp_nobg_{Path(image_path).name}"
            try:
                background_remover.remove_background(
                    image_path,
                    str(temp_path),
                    method="auto"
                )
                image = Image.open(temp_path)
                temp_path.unlink()  # Clean up temp file
            except Exception as e:
                logger.warning(f"Background removal failed: {e}, using original image")
        
        # Center and crop object
        if center_object:
            image = ImagePreprocessor.center_and_crop(image, target_size)
        else:
            image = image.resize((target_size, target_size), Image.Resampling.LANCZOS)
        
        # Normalize lighting
        if normalize_light:
            image = ImagePreprocessor.normalize_lighting(image)
        
        # Save processed image
        image.save(output_path, "PNG")
        logger.info(f"Saved preprocessed image to: {output_path}")
        
        return output_path


# Singleton instance
image_preprocessor = ImagePreprocessor()
