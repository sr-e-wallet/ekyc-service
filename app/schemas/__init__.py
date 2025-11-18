"""Schemas module initialization."""
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserInDB
from app.schemas.document import (
    DocumentUpload, DocumentVerify, DocumentResponse, DocumentUploadResponse,
    DocumentExtractedData, DocumentInDB
)
from app.schemas.face import (
    FaceDetectRequest, FaceDetectResponse,
    FaceCompareRequest, FaceCompareResponse,
    FaceVerifyRequest, FaceVerificationResponse,
    LivenessCheckRequest, LivenessCheckResponse,
    LivenessChallengeRequest, LivenessChallengeResponse
)
from app.schemas.verification import (
    VerificationStartRequest, VerificationStartResponse,
    VerificationFullRequest, VerificationStatusResponse,
    VerificationResponse, VerificationCompleteRequest,
    VerificationCompleteResponse
)

__all__ = [
    # User schemas
    "UserCreate", "UserUpdate", "UserResponse", "UserInDB",
    # Document schemas
    "DocumentUpload", "DocumentVerify", "DocumentResponse", "DocumentUploadResponse",
    "DocumentExtractedData", "DocumentInDB",
    # Face schemas
    "FaceDetectRequest", "FaceDetectResponse",
    "FaceCompareRequest", "FaceCompareResponse",
    "FaceVerifyRequest", "FaceVerificationResponse",
    "LivenessCheckRequest", "LivenessCheckResponse",
    "LivenessChallengeRequest", "LivenessChallengeResponse",
    # Verification schemas
    "VerificationStartRequest", "VerificationStartResponse",
    "VerificationFullRequest", "VerificationStatusResponse",
    "VerificationResponse", "VerificationCompleteRequest",
    "VerificationCompleteResponse"
]
