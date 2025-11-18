"""
Face verification and liveness detection models.
Stores face matching and liveness check results.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Float, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.core.database import Base


class FaceVerification(Base):
    """
    Face verification model for storing face matching results.
    
    Attributes:
        id: Unique verification identifier
        user_id: Reference to User
        document_id: Reference to Document
        selfie_image_url: URL to selfie image
        document_face_image_url: URL to face extracted from document
        similarity_score: Face similarity score (0-1)
        is_match: Whether faces match
        liveness_score: Liveness detection score (0-1)
        liveness_status: Status of liveness check
        face_embedding: JSON containing face embedding vector
        metadata: Additional metadata (device info, etc.)
        verified_at: Timestamp of verification
        created_at: Timestamp of creation
    """
    __tablename__ = "face_verifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    selfie_image_url = Column(String(500), nullable=False)
    document_face_image_url = Column(String(500), nullable=True)
    similarity_score = Column(Float, nullable=True)
    is_match = Column(Boolean, default=False, nullable=False)
    liveness_score = Column(Float, nullable=True)
    liveness_status = Column(String(50), nullable=True)
    face_embedding = Column(JSON, nullable=True)
    metadata = Column(JSON, nullable=True)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="face_verifications")
    document = relationship("Document", back_populates="face_verifications")
    
    def __repr__(self):
        return f"<FaceVerification(id={self.id}, is_match={self.is_match}, liveness={self.liveness_status})>"


class Verification(Base):
    """
    Complete eKYC verification session.
    
    Attributes:
        id: Unique session identifier
        user_id: Reference to User
        session_id: Session tracking ID
        status: Current verification status
        document_verified: Whether document is verified
        face_verified: Whether face is verified
        liveness_verified: Whether liveness is verified
        overall_score: Overall verification score
        metadata: Session metadata
        completed_at: Timestamp of completion
        created_at: Timestamp of creation
        updated_at: Timestamp of last update
    """
    __tablename__ = "verifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(String(100), unique=True, index=True, nullable=False)
    status = Column(String(50), default="pending", nullable=False, index=True)
    document_verified = Column(Boolean, default=False, nullable=False)
    face_verified = Column(Boolean, default=False, nullable=False)
    liveness_verified = Column(Boolean, default=False, nullable=False)
    overall_score = Column(Float, nullable=True)
    metadata = Column(JSON, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="verifications")
    
    def __repr__(self):
        return f"<Verification(id={self.id}, session={self.session_id}, status={self.status})>"
