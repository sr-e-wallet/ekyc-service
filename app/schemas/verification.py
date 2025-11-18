"""
Pydantic schemas for complete verification flow.
Defines request/response models for verification API endpoints.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class VerificationStartRequest(BaseModel):
    """Schema for starting verification session."""
    user_id: UUID
    document_type: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "document_type": "cccd"
            }
        }


class VerificationStartResponse(BaseModel):
    """Schema for verification start response."""
    session_id: str
    verification_id: UUID
    status: str
    next_step: str
    message: str


class VerificationFullRequest(BaseModel):
    """Schema for complete eKYC verification request."""
    user_id: UUID
    document_type: str
    document_front_url: Optional[str] = None
    document_back_url: Optional[str] = None
    selfie_url: Optional[str] = None
    video_url: Optional[str] = None


class VerificationStatusResponse(BaseModel):
    """Schema for verification status response."""
    session_id: str
    status: str
    document_verified: bool
    face_verified: bool
    liveness_verified: bool
    overall_score: Optional[float] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class VerificationInDB(BaseModel):
    """Schema for verification in database."""
    id: UUID
    user_id: UUID
    session_id: str
    status: str
    document_verified: bool
    face_verified: bool
    liveness_verified: bool
    overall_score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class VerificationResponse(VerificationInDB):
    """Schema for verification API response."""
    pass


class VerificationCompleteRequest(BaseModel):
    """Schema for completing verification."""
    session_id: str
    final_check: bool = True


class VerificationCompleteResponse(BaseModel):
    """Schema for verification completion response."""
    session_id: str
    status: str
    is_verified: bool
    overall_score: float
    document_score: Optional[float] = None
    face_score: Optional[float] = None
    liveness_score: Optional[float] = None
    completed_at: datetime
    message: str
    user_verified: bool
