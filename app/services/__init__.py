"""Services module initialization."""
from app.services.ocr_service import ocr_service, OCRService
from app.services.face_service import face_service, FaceService
from app.services.liveness_service import liveness_service, LivenessService
from app.services.storage_service import storage_service, StorageService
from app.services.cache_service import cache_service, CacheService

__all__ = [
    "ocr_service", "OCRService",
    "face_service", "FaceService",
    "liveness_service", "LivenessService",
    "storage_service", "StorageService",
    "cache_service", "CacheService"
]
