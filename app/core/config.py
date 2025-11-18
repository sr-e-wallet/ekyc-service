"""
Core configuration module for eKYC service.
Loads environment variables and defines application settings.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "eKYC Service"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = False
    SECRET_KEY: str = Field(..., min_length=32)
    API_V1_PREFIX: str = "/api/v1"
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = False
    WORKERS: int = 4
    
    # Database
    DATABASE_URL: str = Field(..., description="PostgreSQL connection URL")
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 0
    DB_ECHO: bool = False
    
    # Redis
    REDIS_URL: str = Field(..., description="Redis connection URL")
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0
    REDIS_MAX_CONNECTIONS: int = 10
    
    # MinIO Storage
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "ekyc-documents"
    MINIO_SECURE: bool = False
    
    # AI Models
    OCR_MODEL_PATH: str = "models/ocr"
    FACE_MODEL_PATH: str = "models/insightface"
    LIVENESS_MODEL_PATH: str = "models/liveness"
    
    # Model Thresholds
    FACE_MATCH_THRESHOLD: float = Field(0.6, ge=0.0, le=1.0)
    LIVENESS_THRESHOLD: float = Field(0.8, ge=0.0, le=1.0)
    OCR_CONFIDENCE_THRESHOLD: float = Field(0.7, ge=0.0, le=1.0)
    
    # API Limits
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_IMAGE_TYPES: str = "image/jpeg,image/png"
    ALLOWED_VIDEO_TYPES: str = "video/mp4,video/avi"
    MAX_VIDEO_DURATION: int = 30  # seconds
    
    # Session
    SESSION_EXPIRE_MINUTES: int = 30
    TOKEN_EXPIRE_MINUTES: int = 60
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8080"
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: str = "*"
    CORS_ALLOW_HEADERS: str = "*"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE: str = "logs/ekyc.log"
    
    @property
    def allowed_image_types_list(self) -> List[str]:
        """Get list of allowed image MIME types."""
        return [t.strip() for t in self.ALLOWED_IMAGE_TYPES.split(",")]
    
    @property
    def allowed_video_types_list(self) -> List[str]:
        """Get list of allowed video MIME types."""
        return [t.strip() for t in self.ALLOWED_VIDEO_TYPES.split(",")]
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get list of allowed CORS origins."""
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]
    
    @validator("DATABASE_URL", pre=True)
    def validate_database_url(cls, v):
        """Validate database URL format."""
        if not v.startswith(("postgresql://", "postgresql+psycopg2://")):
            raise ValueError("DATABASE_URL must be a valid PostgreSQL connection string")
        return v
    
    @validator("REDIS_URL", pre=True)
    def validate_redis_url(cls, v):
        """Validate Redis URL format."""
        if not v.startswith("redis://"):
            raise ValueError("REDIS_URL must be a valid Redis connection string")
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()


# Constants
class DocumentType:
    """Document type constants."""
    CCCD = "cccd"
    PASSPORT = "passport"
    DRIVER_LICENSE = "driver_license"
    
    ALL_TYPES = [CCCD, PASSPORT, DRIVER_LICENSE]


class VerificationStatus:
    """Verification status constants."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    VERIFIED = "verified"
    REJECTED = "rejected"
    FAILED = "failed"
    
    ALL_STATUSES = [PENDING, IN_PROGRESS, VERIFIED, REJECTED, FAILED]


class LivenessStatus:
    """Liveness check status constants."""
    LIVE = "live"
    SPOOF = "spoof"
    UNCERTAIN = "uncertain"
    
    ALL_STATUSES = [LIVE, SPOOF, UNCERTAIN]
