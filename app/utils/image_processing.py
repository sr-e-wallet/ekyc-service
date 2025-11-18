"""
Image processing utilities for eKYC service.
"""
from typing import Tuple, Optional
import cv2
import numpy as np
from PIL import Image
import io


def resize_image(
    image_path: str,
    max_width: int = 1024,
    max_height: int = 1024,
    output_path: Optional[str] = None
) -> str:
    """
    Resize image while maintaining aspect ratio.
    
    Args:
        image_path: Path to input image
        max_width: Maximum width
        max_height: Maximum height
        output_path: Optional output path (defaults to overwrite)
        
    Returns:
        Path to resized image
    """
    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    
    # Calculate scaling factor
    scale = min(max_width / w, max_height / h, 1.0)
    
    if scale < 1.0:
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    output = output_path or image_path
    cv2.imwrite(output, img)
    
    return output


def crop_image(
    image_path: str,
    bbox: Tuple[int, int, int, int],
    output_path: Optional[str] = None
) -> str:
    """
    Crop image to bounding box.
    
    Args:
        image_path: Path to input image
        bbox: Bounding box (x1, y1, x2, y2)
        output_path: Optional output path
        
    Returns:
        Path to cropped image
    """
    img = cv2.imread(image_path)
    x1, y1, x2, y2 = bbox
    
    cropped = img[y1:y2, x1:x2]
    
    output = output_path or image_path.replace('.', '_cropped.')
    cv2.imwrite(output, cropped)
    
    return output


def enhance_image(image_path: str, output_path: Optional[str] = None) -> str:
    """
    Enhance image quality for better OCR/face detection.
    
    Args:
        image_path: Path to input image
        output_path: Optional output path
        
    Returns:
        Path to enhanced image
    """
    img = cv2.imread(image_path)
    
    # Convert to LAB color space
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    
    # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    
    # Merge channels
    enhanced_lab = cv2.merge([l, a, b])
    enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
    
    # Denoise
    enhanced = cv2.fastNlMeansDenoisingColored(enhanced, None, 10, 10, 7, 21)
    
    output = output_path or image_path
    cv2.imwrite(output, enhanced)
    
    return output


def convert_to_grayscale(image_path: str, output_path: Optional[str] = None) -> str:
    """
    Convert image to grayscale.
    
    Args:
        image_path: Path to input image
        output_path: Optional output path
        
    Returns:
        Path to grayscale image
    """
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    output = output_path or image_path.replace('.', '_gray.')
    cv2.imwrite(output, gray)
    
    return output


def rotate_image(
    image_path: str,
    angle: float,
    output_path: Optional[str] = None
) -> str:
    """
    Rotate image by specified angle.
    
    Args:
        image_path: Path to input image
        angle: Rotation angle in degrees (positive = counterclockwise)
        output_path: Optional output path
        
    Returns:
        Path to rotated image
    """
    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    center = (w // 2, h // 2)
    
    # Get rotation matrix
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    
    # Rotate image
    rotated = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    
    output = output_path or image_path
    cv2.imwrite(output, rotated)
    
    return output


def get_image_dimensions(image_path: str) -> Tuple[int, int]:
    """
    Get image dimensions.
    
    Args:
        image_path: Path to image
        
    Returns:
        Tuple of (width, height)
    """
    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    return (w, h)


def image_to_bytes(image_path: str, format: str = 'JPEG') -> bytes:
    """
    Convert image to bytes.
    
    Args:
        image_path: Path to image
        format: Output format (JPEG, PNG, etc.)
        
    Returns:
        Image bytes
    """
    img = Image.open(image_path)
    img_bytes = io.BytesIO()
    img.save(img_bytes, format=format)
    return img_bytes.getvalue()


def bytes_to_image(image_bytes: bytes, output_path: str) -> str:
    """
    Convert bytes to image file.
    
    Args:
        image_bytes: Image bytes
        output_path: Path to save image
        
    Returns:
        Output path
    """
    img = Image.open(io.BytesIO(image_bytes))
    img.save(output_path)
    return output_path


def detect_blur(image_path: str, threshold: float = 100.0) -> Tuple[bool, float]:
    """
    Detect if image is blurry using Laplacian variance.
    
    Args:
        image_path: Path to image
        threshold: Blur threshold (lower = more blurry)
        
    Returns:
        Tuple of (is_blurry, variance)
    """
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    variance = cv2.Laplacian(gray, cv2.CV_64F).var()
    is_blurry = variance < threshold
    
    return (is_blurry, float(variance))


def add_padding(
    image_path: str,
    padding: int = 20,
    output_path: Optional[str] = None
) -> str:
    """
    Add padding around image.
    
    Args:
        image_path: Path to input image
        padding: Padding size in pixels
        output_path: Optional output path
        
    Returns:
        Path to padded image
    """
    img = cv2.imread(image_path)
    
    padded = cv2.copyMakeBorder(
        img,
        padding, padding, padding, padding,
        cv2.BORDER_CONSTANT,
        value=[255, 255, 255]
    )
    
    output = output_path or image_path
    cv2.imwrite(output, padded)
    
    return output
