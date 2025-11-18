"""
Document model for database.
Stores uploaded documents and OCR extraction results.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Float, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.core.database import Base


class Document(Base):
    """
    Document model representing uploaded identity documents.
    
    Attributes:
        id: Unique document identifier
        user_id: Reference to User
        document_type: Type of document (cccd, passport, driver_license)
        front_image_url: URL to front image in storage
        back_image_url: URL to back image in storage
        extracted_data: JSON containing OCR results
        verification_status: Current verification status
        rejection_reason: Reason if rejected
        ocr_confidence: Overall OCR confidence score
        verified_at: Timestamp of verification
        created_at: Timestamp of upload
        updated_at: Timestamp of last update
    """
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    document_type = Column(String(50), nullable=False, index=True)
    front_image_url = Column(String(500), nullable=False)
    back_image_url = Column(String(500), nullable=True)
    extracted_data = Column(JSON, nullable=True)
    verification_status = Column(String(50), default="pending", nullable=False, index=True)
    rejection_reason = Column(Text, nullable=True)
    ocr_confidence = Column(Float, nullable=True)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="documents")
    face_verifications = relationship("FaceVerification", back_populates="document", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Document(id={self.id}, type={self.document_type}, status={self.verification_status})>"
