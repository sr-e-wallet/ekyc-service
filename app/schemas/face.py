"""
Pydantic schemas for Face verification and Liveness detection.
Defines request/response models for face-related API endpoints.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class FaceDetectRequest(BaseModel):
    """Schema for face detection request."""
    image_url: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_url": "https://storage.example.com/images/face.jpg"
            }
        }


class FaceDetectResponse(BaseModel):
    """Schema for face detection response."""
    faces_detected: int
    bounding_boxes: List[List[float]]
    confidence_scores: List[float]
    landmarks: Optional[List[Dict[str, Any]]] = None


class FaceCompareRequest(BaseModel):
    """Schema for face comparison request."""
    image1_url: Optional[str] = None
    image2_url: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "image1_url": "https://storage.example.com/images/face1.jpg",
                "image2_url": "https://storage.example.com/images/face2.jpg"
            }
        }


class FaceCompareResponse(BaseModel):
    """Schema for face comparison response."""
    similarity_score: float = Field(..., ge=0.0, le=1.0)
    is_match: bool
    confidence: float
    threshold_used: float


class FaceVerifyRequest(BaseModel):
    """Schema for face verification against document request."""
    user_id: UUID
    document_id: UUID


class LivenessCheckRequest(BaseModel):
    """Schema for liveness check request."""
    video_url: Optional[str] = None
    challenge_type: Optional[str] = Field(None, description="Type of challenge (blink, turn_head, etc.)")


class LivenessCheckResponse(BaseModel):
    """Schema for liveness check response."""
    is_live: bool
    liveness_score: float = Field(..., ge=0.0, le=1.0)
    liveness_status: str
    checks_performed: Dict[str, Any]
    confidence: float


class LivenessChallengeRequest(BaseModel):
    """Schema for liveness challenge generation request."""
    challenge_types: Optional[List[str]] = Field(default=["blink", "turn_head"], description="Types of challenges to generate")


class LivenessChallengeResponse(BaseModel):
    """Schema for liveness challenge response."""
    session_id: str
    challenges: List[str]
    instructions: Dict[str, str]
    expires_at: datetime


class FaceVerificationInDB(BaseModel):
    """Schema for face verification in database."""
    id: UUID
    user_id: UUID
    document_id: UUID
    selfie_image_url: str
    document_face_image_url: Optional[str] = None
    similarity_score: Optional[float] = None
    is_match: bool
    liveness_score: Optional[float] = None
    liveness_status: Optional[str] = None
    face_embedding: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    verified_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class FaceVerificationResponse(FaceVerificationInDB):
    """Schema for face verification API response."""
    pass
