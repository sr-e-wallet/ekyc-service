"""
Validation utilities for eKYC service.
"""
from typing import Optional
import re
from datetime import datetime
from fastapi import UploadFile

from app.core.config import settings
from app.utils.exceptions import ValidationError, InvalidFileTypeError, FileTooLargeError


def validate_email(email: str) -> bool:
    """
    Validate email format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If email is invalid
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationError(f"Invalid email format: {email}")
    return True


def validate_phone(phone: str) -> bool:
    """
    Validate Vietnamese phone number.
    
    Args:
        phone: Phone number to validate
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If phone is invalid
    """
    # Remove spaces and dashes
    clean_phone = phone.replace(' ', '').replace('-', '')
    
    # Vietnamese phone pattern: starts with 0 or +84, followed by 9-10 digits
    pattern = r'^(\+84|0)[1-9][0-9]{8,9}$'
    
    if not re.match(pattern, clean_phone):
        raise ValidationError(f"Invalid phone number format: {phone}")
    return True


def validate_cccd_number(cccd: str) -> bool:
    """
    Validate Vietnamese CCCD number (12 digits).
    
    Args:
        cccd: CCCD number to validate
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If CCCD is invalid
    """
    pattern = r'^\d{12}$'
    if not re.match(pattern, cccd):
        raise ValidationError(f"Invalid CCCD number: {cccd}. Must be 12 digits.")
    return True


def validate_date_format(date_str: str, format: str = "%d/%m/%Y") -> bool:
    """
    Validate date string format.
    
    Args:
        date_str: Date string to validate
        format: Expected date format
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If date format is invalid
    """
    try:
        datetime.strptime(date_str, format)
        return True
    except ValueError:
        raise ValidationError(f"Invalid date format: {date_str}. Expected format: {format}")


async def validate_upload_file(
    file: UploadFile,
    allowed_types: Optional[list] = None,
    max_size: Optional[int] = None
) -> bool:
    """
    Validate uploaded file.
    
    Args:
        file: UploadFile object
        allowed_types: List of allowed MIME types
        max_size: Maximum file size in bytes
        
    Returns:
        True if valid
        
    Raises:
        InvalidFileTypeError: If file type is not allowed
        FileTooLargeError: If file is too large
    """
    # Check file type
    if allowed_types is None:
        allowed_types = settings.allowed_image_types_list
    
    if file.content_type not in allowed_types:
        raise InvalidFileTypeError(file.content_type, allowed_types)
    
    # Check file size
    if max_size is None:
        max_size = settings.MAX_FILE_SIZE
    
    # Read file to check size
    file_content = await file.read()
    file_size = len(file_content)
    
    # Reset file pointer
    await file.seek(0)
    
    if file_size > max_size:
        raise FileTooLargeError(file_size, max_size)
    
    return True


def validate_image_file(file: UploadFile) -> bool:
    """
    Validate image file specifically.
    
    Args:
        file: UploadFile object
        
    Returns:
        True if valid
    """
    return validate_upload_file(file, settings.allowed_image_types_list)


def validate_video_file(file: UploadFile) -> bool:
    """
    Validate video file specifically.
    
    Args:
        file: UploadFile object
        
    Returns:
        True if valid
    """
    return validate_upload_file(file, settings.allowed_video_types_list)


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent security issues.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove path components
    filename = filename.split('/')[-1].split('\\')[-1]
    
    # Remove potentially dangerous characters
    filename = re.sub(r'[^\w\s.-]', '', filename)
    
    # Limit length
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:250] + ('.' + ext if ext else '')
    
    return filename


def validate_uuid(uuid_str: str) -> bool:
    """
    Validate UUID format.
    
    Args:
        uuid_str: UUID string to validate
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If UUID is invalid
    """
    pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    if not re.match(pattern, uuid_str.lower()):
        raise ValidationError(f"Invalid UUID format: {uuid_str}")
    return True
