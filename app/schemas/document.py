"""
Pydantic schemas for Document model.
Defines request/response models for document-related API endpoints.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from app.core.config import DocumentType, VerificationStatus


class DocumentBase(BaseModel):
    """Base document schema."""
    document_type: str = Field(..., description="Type of document")
    
    @validator('document_type')
    def validate_document_type(cls, v):
        if v not in DocumentType.ALL_TYPES:
            raise ValueError(f'Invalid document type. Must be one of: {DocumentType.ALL_TYPES}')
        return v


class DocumentUpload(BaseModel):
    """Schema for document upload request."""
    user_id: UUID
    document_type: str
    
    @validator('document_type')
    def validate_document_type(cls, v):
        if v not in DocumentType.ALL_TYPES:
            raise ValueError(f'Invalid document type. Must be one of: {DocumentType.ALL_TYPES}')
        return v


class DocumentExtractedData(BaseModel):
    """Schema for OCR extracted data."""
    # Common fields
    document_number: Optional[str] = None
    full_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    nationality: Optional[str] = None
    sex: Optional[str] = None
    
    # CCCD specific
    place_of_origin: Optional[str] = None
    place_of_residence: Optional[str] = None
    expiry_date: Optional[str] = None
    issue_date: Optional[str] = None
    
    # Passport specific
    passport_number: Optional[str] = None
    country_code: Optional[str] = None
    
    # Driver license specific
    license_class: Optional[str] = None
    
    # Confidence scores
    confidence_scores: Optional[Dict[str, float]] = None
    raw_text: Optional[Dict[str, Any]] = None


class DocumentVerify(BaseModel):
    """Schema for document verification request."""
    document_id: UUID


class DocumentInDB(DocumentBase):
    """Schema for document in database."""
    id: UUID
    user_id: UUID
    front_image_url: str
    back_image_url: Optional[str] = None
    extracted_data: Optional[Dict[str, Any]] = None
    verification_status: str
    rejection_reason: Optional[str] = None
    ocr_confidence: Optional[float] = None
    verified_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DocumentResponse(DocumentInDB):
    """Schema for document API response."""
    pass


class DocumentUploadResponse(BaseModel):
    """Schema for document upload response."""
    document_id: UUID
    message: str
    front_image_url: str
    back_image_url: Optional[str] = None
    status: str
