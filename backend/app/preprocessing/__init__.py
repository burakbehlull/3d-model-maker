"""Image preprocessing pipeline"""

from app.preprocessing.background_removal import BackgroundRemover
from app.preprocessing.image_utils import ImagePreprocessor

__all__ = ["BackgroundRemover", "ImagePreprocessor"]
