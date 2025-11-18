"""
Custom exceptions for eKYC service.
"""


class EKYCException(Exception):
    """Base exception for eKYC service."""
    def __init__(self, message: str, code: str = "EKYC_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ValidationError(EKYCException):
    """Validation error exception."""
    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")


class DocumentNotFoundError(EKYCException):
    """Document not found exception."""
    def __init__(self, document_id: str):
        message = f"Document not found: {document_id}"
        super().__init__(message, "DOCUMENT_NOT_FOUND")


class UserNotFoundError(EKYCException):
    """User not found exception."""
    def __init__(self, user_id: str):
        message = f"User not found: {user_id}"
        super().__init__(message, "USER_NOT_FOUND")


class FaceNotDetectedError(EKYCException):
    """Face not detected in image exception."""
    def __init__(self, message: str = "No face detected in image"):
        super().__init__(message, "FACE_NOT_DETECTED")


class FaceMatchError(EKYCException):
    """Face matching failed exception."""
    def __init__(self, message: str = "Face matching failed"):
        super().__init__(message, "FACE_MATCH_ERROR")


class LivenessCheckFailedError(EKYCException):
    """Liveness check failed exception."""
    def __init__(self, message: str = "Liveness check failed"):
        super().__init__(message, "LIVENESS_CHECK_FAILED")


class OCRExtractionError(EKYCException):
    """OCR extraction failed exception."""
    def __init__(self, message: str = "OCR extraction failed"):
        super().__init__(message, "OCR_EXTRACTION_ERROR")


class StorageError(EKYCException):
    """Storage operation failed exception."""
    def __init__(self, message: str = "Storage operation failed"):
        super().__init__(message, "STORAGE_ERROR")


class CacheError(EKYCException):
    """Cache operation failed exception."""
    def __init__(self, message: str = "Cache operation failed"):
        super().__init__(message, "CACHE_ERROR")


class InvalidFileTypeError(EKYCException):
    """Invalid file type exception."""
    def __init__(self, file_type: str, allowed_types: list):
        message = f"Invalid file type: {file_type}. Allowed types: {', '.join(allowed_types)}"
        super().__init__(message, "INVALID_FILE_TYPE")


class FileTooLargeError(EKYCException):
    """File too large exception."""
    def __init__(self, size: int, max_size: int):
        message = f"File size {size} bytes exceeds maximum {max_size} bytes"
        super().__init__(message, "FILE_TOO_LARGE")


class VerificationNotFoundError(EKYCException):
    """Verification session not found exception."""
    def __init__(self, session_id: str):
        message = f"Verification session not found: {session_id}"
        super().__init__(message, "VERIFICATION_NOT_FOUND")


class VerificationExpiredError(EKYCException):
    """Verification session expired exception."""
    def __init__(self, session_id: str):
        message = f"Verification session expired: {session_id}"
        super().__init__(message, "VERIFICATION_EXPIRED")


class DocumentAlreadyVerifiedError(EKYCException):
    """Document already verified exception."""
    def __init__(self, document_id: str):
        message = f"Document already verified: {document_id}"
        super().__init__(message, "DOCUMENT_ALREADY_VERIFIED")
