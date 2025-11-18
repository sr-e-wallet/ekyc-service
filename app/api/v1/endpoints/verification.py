"""
Verification API endpoints.
Handles complete eKYC verification flow.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from loguru import logger
from datetime import datetime

from app.core.database import get_db
from app.schemas.verification import (
    VerificationStartRequest, VerificationStartResponse,
    VerificationStatusResponse, VerificationCompleteRequest,
    VerificationCompleteResponse
)
from app.models import Verification, User, Document, FaceVerification
from app.services import cache_service
from app.core.config import VerificationStatus
from app.core.security import generate_session_id

router = APIRouter()


@router.post("/start", response_model=VerificationStartResponse)
async def start_verification(
    request: VerificationStartRequest,
    db: Session = Depends(get_db)
):
    """
    Start a new verification session.
    
    Args:
        request: Verification start request
        db: Database session
        
    Returns:
        Verification session details
    """
    try:
        # Validate user exists
        user = db.query(User).filter(User.id == request.user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User not found: {request.user_id}"
            )
        
        # Generate session ID
        session_id = generate_session_id()
        
        # Create verification record
        verification = Verification(
            user_id=request.user_id,
            session_id=session_id,
            status=VerificationStatus.PENDING,
            metadata={
                'document_type': request.document_type,
                'started_at': datetime.utcnow().isoformat()
            }
        )
        
        db.add(verification)
        db.commit()
        db.refresh(verification)
        
        # Store session in cache
        cache_service.set_session(
            session_id,
            {
                'verification_id': str(verification.id),
                'user_id': str(request.user_id),
                'status': VerificationStatus.PENDING,
                'step': 'document_upload'
            }
        )
        
        logger.info(f"Verification started: {session_id}")
        
        return VerificationStartResponse(
            session_id=session_id,
            verification_id=verification.id,
            status=VerificationStatus.PENDING,
            next_step="document_upload",
            message="Verification session created. Please upload your document."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to start verification: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start verification: {str(e)}"
        )


@router.get("/status/{session_id}", response_model=VerificationStatusResponse)
async def get_verification_status(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get verification session status.
    
    Args:
        session_id: Session identifier
        db: Database session
        
    Returns:
        Verification status
    """
    try:
        # Get from cache first
        session_data = cache_service.get_session(session_id)
        
        if not session_data:
            # Fall back to database
            verification = db.query(Verification).filter(
                Verification.session_id == session_id
            ).first()
            
            if not verification:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Verification session not found: {session_id}"
                )
        else:
            verification_id = session_data.get('verification_id')
            verification = db.query(Verification).filter(
                Verification.id == UUID(verification_id)
            ).first()
        
        return VerificationStatusResponse(
            session_id=verification.session_id,
            status=verification.status,
            document_verified=verification.document_verified,
            face_verified=verification.face_verified,
            liveness_verified=verification.liveness_verified,
            overall_score=verification.overall_score,
            completed_at=verification.completed_at,
            created_at=verification.created_at,
            updated_at=verification.updated_at,
            metadata=verification.metadata
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get verification status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get verification status: {str(e)}"
        )


@router.post("/complete", response_model=VerificationCompleteResponse)
async def complete_verification(
    request: VerificationCompleteRequest,
    db: Session = Depends(get_db)
):
    """
    Complete verification and calculate final result.
    
    Args:
        request: Verification completion request
        db: Database session
        
    Returns:
        Final verification result
    """
    try:
        # Get verification
        verification = db.query(Verification).filter(
            Verification.session_id == request.session_id
        ).first()
        
        if not verification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Verification session not found: {request.session_id}"
            )
        
        # Get user's latest document
        document = db.query(Document).filter(
            Document.user_id == verification.user_id
        ).order_by(Document.created_at.desc()).first()
        
        # Get user's latest face verification
        face_verification = db.query(FaceVerification).filter(
            FaceVerification.user_id == verification.user_id
        ).order_by(FaceVerification.created_at.desc()).first()
        
        # Calculate scores
        document_score = 0.0
        face_score = 0.0
        liveness_score = 0.0
        
        # Document score
        if document and document.verification_status == VerificationStatus.VERIFIED:
            verification.document_verified = True
            document_score = document.ocr_confidence or 0.0
        
        # Face score
        if face_verification and face_verification.is_match:
            verification.face_verified = True
            face_score = face_verification.similarity_score or 0.0
        
        # Liveness score
        if face_verification and face_verification.liveness_score:
            if face_verification.liveness_score >= 0.8:
                verification.liveness_verified = True
            liveness_score = face_verification.liveness_score
        
        # Calculate overall score (weighted average)
        overall_score = (
            document_score * 0.4 +
            face_score * 0.4 +
            liveness_score * 0.2
        )
        
        verification.overall_score = overall_score
        
        # Determine final status
        is_verified = (
            verification.document_verified and
            verification.face_verified and
            overall_score >= 0.7  # Minimum threshold
        )
        
        if is_verified:
            verification.status = VerificationStatus.VERIFIED
            verification.completed_at = datetime.utcnow()
            
            # Update user verification status
            user = db.query(User).filter(User.id == verification.user_id).first()
            if user:
                user.is_verified = True
        else:
            verification.status = VerificationStatus.REJECTED
        
        db.commit()
        db.refresh(verification)
        
        # Update cache
        cache_service.update_session(
            request.session_id,
            {
                'status': verification.status,
                'overall_score': overall_score
            }
        )
        
        logger.info(f"Verification completed: {request.session_id}, verified: {is_verified}")
        
        return VerificationCompleteResponse(
            session_id=verification.session_id,
            status=verification.status,
            is_verified=is_verified,
            overall_score=overall_score,
            document_score=document_score if verification.document_verified else None,
            face_score=face_score if verification.face_verified else None,
            liveness_score=liveness_score if verification.liveness_verified else None,
            completed_at=verification.completed_at or datetime.utcnow(),
            message="Verification completed successfully" if is_verified else "Verification failed",
            user_verified=is_verified
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to complete verification: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete verification: {str(e)}"
        )


@router.get("/user/{user_id}", response_model=list[VerificationStatusResponse])
async def get_user_verifications(
    user_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get all verification sessions for a user.
    
    Args:
        user_id: User identifier
        db: Database session
        
    Returns:
        List of verification sessions
    """
    verifications = db.query(Verification).filter(
        Verification.user_id == user_id
    ).order_by(Verification.created_at.desc()).all()
    
    return [
        VerificationStatusResponse(
            session_id=v.session_id,
            status=v.status,
            document_verified=v.document_verified,
            face_verified=v.face_verified,
            liveness_verified=v.liveness_verified,
            overall_score=v.overall_score,
            completed_at=v.completed_at,
            created_at=v.created_at,
            updated_at=v.updated_at,
            metadata=v.metadata
        )
        for v in verifications
    ]
