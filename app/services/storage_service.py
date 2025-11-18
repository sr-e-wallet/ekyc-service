"""
Storage Service using MinIO for file storage.
Handles document and image uploads to S3-compatible storage.
"""
from typing import Optional, BinaryIO
from minio import Minio
from minio.error import S3Error
from loguru import logger
import os
from datetime import timedelta
import uuid

from app.core.config import settings


class StorageService:
    """
    Storage service for managing file uploads to MinIO.
    Provides S3-compatible object storage operations.
    """
    
    def __init__(self):
        """Initialize MinIO client."""
        try:
            self.client = Minio(
                settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE
            )
            
            # Create bucket if it doesn't exist
            self._ensure_bucket_exists()
            
            logger.info(f"Storage Service initialized with bucket: {settings.MINIO_BUCKET_NAME}")
            
        except Exception as e:
            logger.error(f"Failed to initialize Storage Service: {e}")
            raise
    
    def _ensure_bucket_exists(self):
        """Create bucket if it doesn't exist."""
        try:
            if not self.client.bucket_exists(settings.MINIO_BUCKET_NAME):
                self.client.make_bucket(settings.MINIO_BUCKET_NAME)
                logger.info(f"Created bucket: {settings.MINIO_BUCKET_NAME}")
        except S3Error as e:
            logger.error(f"Failed to create bucket: {e}")
            raise
    
    def upload_file(
        self,
        file_path: str,
        object_name: Optional[str] = None,
        content_type: Optional[str] = None
    ) -> str:
        """
        Upload file to storage.
        
        Args:
            file_path: Local path to file
            object_name: Optional custom object name in storage
            content_type: Optional MIME type
            
        Returns:
            URL to uploaded file
        """
        try:
            # Generate object name if not provided
            if object_name is None:
                ext = os.path.splitext(file_path)[1]
                object_name = f"{uuid.uuid4()}{ext}"
            
            # Detect content type if not provided
            if content_type is None:
                content_type = self._detect_content_type(file_path)
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Upload file
            with open(file_path, 'rb') as file_data:
                self.client.put_object(
                    settings.MINIO_BUCKET_NAME,
                    object_name,
                    file_data,
                    file_size,
                    content_type=content_type
                )
            
            # Generate URL
            url = self._get_object_url(object_name)
            
            logger.info(f"Uploaded file: {object_name}")
            return url
            
        except Exception as e:
            logger.error(f"File upload failed: {e}")
            raise
    
    def upload_file_object(
        self,
        file_data: BinaryIO,
        object_name: str,
        file_size: int,
        content_type: Optional[str] = None
    ) -> str:
        """
        Upload file from file object (e.g., FastAPI UploadFile).
        
        Args:
            file_data: File-like object
            object_name: Name for object in storage
            file_size: Size of file in bytes
            content_type: Optional MIME type
            
        Returns:
            URL to uploaded file
        """
        try:
            self.client.put_object(
                settings.MINIO_BUCKET_NAME,
                object_name,
                file_data,
                file_size,
                content_type=content_type or 'application/octet-stream'
            )
            
            url = self._get_object_url(object_name)
            
            logger.info(f"Uploaded file object: {object_name}")
            return url
            
        except Exception as e:
            logger.error(f"File object upload failed: {e}")
            raise
    
    def download_file(self, object_name: str, file_path: str) -> str:
        """
        Download file from storage.
        
        Args:
            object_name: Name of object in storage
            file_path: Local path to save file
            
        Returns:
            Local file path
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Download file
            self.client.fget_object(
                settings.MINIO_BUCKET_NAME,
                object_name,
                file_path
            )
            
            logger.info(f"Downloaded file: {object_name} to {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"File download failed: {e}")
            raise
    
    def delete_file(self, object_name: str) -> bool:
        """
        Delete file from storage.
        
        Args:
            object_name: Name of object to delete
            
        Returns:
            True if successful
        """
        try:
            self.client.remove_object(settings.MINIO_BUCKET_NAME, object_name)
            logger.info(f"Deleted file: {object_name}")
            return True
            
        except Exception as e:
            logger.error(f"File deletion failed: {e}")
            return False
    
    def get_presigned_url(
        self,
        object_name: str,
        expires: timedelta = timedelta(hours=1)
    ) -> str:
        """
        Get presigned URL for temporary access.
        
        Args:
            object_name: Name of object
            expires: Expiration time
            
        Returns:
            Presigned URL
        """
        try:
            url = self.client.presigned_get_object(
                settings.MINIO_BUCKET_NAME,
                object_name,
                expires=expires
            )
            return url
            
        except Exception as e:
            logger.error(f"Failed to generate presigned URL: {e}")
            raise
    
    def _get_object_url(self, object_name: str) -> str:
        """
        Get permanent URL for object.
        
        Args:
            object_name: Name of object
            
        Returns:
            Object URL
        """
        protocol = 'https' if settings.MINIO_SECURE else 'http'
        return f"{protocol}://{settings.MINIO_ENDPOINT}/{settings.MINIO_BUCKET_NAME}/{object_name}"
    
    def _detect_content_type(self, file_path: str) -> str:
        """
        Detect content type from file extension.
        
        Args:
            file_path: Path to file
            
        Returns:
            MIME type string
        """
        ext = os.path.splitext(file_path)[1].lower()
        
        content_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.pdf': 'application/pdf',
            '.mp4': 'video/mp4',
            '.avi': 'video/avi',
            '.mov': 'video/quicktime'
        }
        
        return content_types.get(ext, 'application/octet-stream')
    
    def object_exists(self, object_name: str) -> bool:
        """
        Check if object exists in storage.
        
        Args:
            object_name: Name of object
            
        Returns:
            True if exists
        """
        try:
            self.client.stat_object(settings.MINIO_BUCKET_NAME, object_name)
            return True
        except S3Error:
            return False


# Singleton instance
storage_service = StorageService()
