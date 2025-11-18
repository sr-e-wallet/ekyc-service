"""
Script to download required AI models.
Run this once before starting the application.
"""
import os
import sys
from pathlib import Path
from loguru import logger

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.config import settings


def download_models():
    """Download and setup required AI models."""
    logger.info("Starting model download...")
    
    # Create model directories
    os.makedirs(settings.OCR_MODEL_PATH, exist_ok=True)
    os.makedirs(settings.FACE_MODEL_PATH, exist_ok=True)
    os.makedirs(settings.LIVENESS_MODEL_PATH, exist_ok=True)
    
    logger.info("Model directories created")
    
    # PaddleOCR models
    try:
        logger.info("Downloading PaddleOCR models...")
        from paddleocr import PaddleOCR
        
        # Initialize will download models automatically
        ocr = PaddleOCR(use_angle_cls=True, lang='vi', show_log=False)
        logger.info("PaddleOCR models downloaded")
        
        ocr_en = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
        logger.info("PaddleOCR English models downloaded")
    except Exception as e:
        logger.error(f"Failed to download PaddleOCR models: {e}")
    
    # InsightFace models
    try:
        logger.info("Downloading InsightFace models...")
        from insightface.app import FaceAnalysis
        
        app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'])
        app.prepare(ctx_id=0, det_size=(640, 640))
        logger.info("InsightFace models downloaded")
    except Exception as e:
        logger.error(f"Failed to download InsightFace models: {e}")
    
    logger.info("Model download completed!")
    logger.info(f"Models stored in:")
    logger.info(f"  - OCR: {settings.OCR_MODEL_PATH}")
    logger.info(f"  - Face: {settings.FACE_MODEL_PATH}")
    logger.info(f"  - Liveness: {settings.LIVENESS_MODEL_PATH}")


if __name__ == "__main__":
    download_models()
