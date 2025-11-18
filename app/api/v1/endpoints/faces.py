"""
Face and Liveness API endpoints.
Handles face detection, comparison, verification, and liveness checks.
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status, Form
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
import os
import uuid as uuid_lib
from loguru import logger
from datetime import datetime

from app.core.database import get_db
from app.schemas.face import (
    FaceDetectResponse, FaceCompareRequest, FaceCompareResponse,
    FaceVerifyRequest, FaceVerificationResponse,
    LivenessCheckRequest, LivenessCheckResponse,
    LivenessChallengeRequest, LivenessChallengeResponse
)
from app.models import FaceVerification, Document, User
from app.services import face_service, liveness_service, storage_service
from app.utils import validate_image_file, validate_video_file, sanitize_filename
from app.core.config import settings, LivenessStatus

router = APIRouter()


@router.post("/detect", response_model=FaceDetectResponse)
async def detect_faces(
    image: UploadFile = File(...),
):
    """
    Detect faces in an image.
    
    Args:
        image: Image file containing faces
        
    Returns:
        Face detection results
    """
    try:
        await validate_image_file(image)
        
        # Save to temp
        temp_dir = "temp/face_detect"
        os.makedirs(temp_dir, exist_ok=True)
        
        filename = f"{uuid_lib.uuid4()}_{sanitize_filename(image.filename)}"
        temp_path = os.path.join(temp_dir, filename)
        
        with open(temp_path, "wb") as f:
            f.write(await image.read())
        
        # Detect faces
        faces = face_service.detect_faces(temp_path)
        
        # Clean up
        os.remove(temp_path)
        
        return FaceDetectResponse(
            faces_detected=len(faces),
            bounding_boxes=[face['bbox'] for face in faces],
            confidence_scores=[face['confidence'] for face in faces],
            landmarks=[face.get('landmarks') for face in faces]
        )
        
    except Exception as e:
        logger.error(f"Face detection failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Face detection failed: {str(e)}"
        )


@router.post("/compare", response_model=FaceCompareResponse)
async def compare_faces(
    image1: UploadFile = File(...),
    image2: UploadFile = File(...),
):
    """
    Compare two face images.
    
    Args:
        image1: First face image
        image2: Second face image
        
    Returns:
        Face comparison results
    """
    try:
        await validate_image_file(image1)
        await validate_image_file(image2)
        
        temp_dir = "temp/face_compare"
        os.makedirs(temp_dir, exist_ok=True)
        
        # Save images
        img1_path = os.path.join(temp_dir, f"{uuid_lib.uuid4()}_1.jpg")
        img2_path = os.path.join(temp_dir, f"{uuid_lib.uuid4()}_2.jpg")
        
        with open(img1_path, "wb") as f:
            f.write(await image1.read())
        
        with open(img2_path, "wb") as f:
            f.write(await image2.read())
        
        # Compare faces
        result = face_service.compare_faces(img1_path, img2_path)
        
        # Clean up
        os.remove(img1_path)
        os.remove(img2_path)
        
        return FaceCompareResponse(**result)
        
    except Exception as e:
        logger.error(f"Face comparison failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Face comparison failed: {str(e)}"
        )


@router.post("/verify", response_model=FaceVerificationResponse)
async def verify_face(
    user_id: UUID = Form(...),
    document_id: UUID = Form(...),
    selfie: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Verify face against document photo.
    
    Args:
        user_id: User identifier
        document_id: Document identifier
        selfie: Selfie image
        db: Database session
        
    Returns:
        Face verification results
    """
    try:
        # Validate inputs
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User not found: {user_id}"
            )
        
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document not found: {document_id}"
            )
        
        await validate_image_file(selfie)
        
        # Save selfie
        temp_dir = "temp/face_verify"
        os.makedirs(temp_dir, exist_ok=True)
        
        selfie_filename = f"{uuid_lib.uuid4()}_{sanitize_filename(selfie.filename)}"
        selfie_temp_path = os.path.join(temp_dir, selfie_filename)
        
        with open(selfie_temp_path, "wb") as f:
            f.write(await selfie.read())
        
        # Upload selfie to storage
        selfie_object_name = f"selfies/{user_id}/{selfie_filename}"
        selfie_url = storage_service.upload_file(
            selfie_temp_path,
            selfie_object_name,
            selfie.content_type
        )
        
        # Download document image
        front_object_name = document.front_image_url.split('/')[-3:]
        front_object_name = '/'.join(front_object_name)
        
        doc_temp_path = os.path.join(temp_dir, f"doc_{document_id}.jpg")
        storage_service.download_file(front_object_name, doc_temp_path)
        
        # Extract face from document
        doc_face_path = face_service.extract_face_from_document(doc_temp_path)
        
        # Upload extracted face
        if doc_face_path:
            doc_face_object_name = f"faces/{user_id}/{document_id}_face.jpg"
            doc_face_url = storage_service.upload_file(doc_face_path, doc_face_object_name)
        else:
            doc_face_url = None
        
        # Compare faces
        if doc_face_path:
            comparison = face_service.compare_faces(selfie_temp_path, doc_face_path)
        else:
            comparison = {'similarity_score': 0.0, 'is_match': False, 'confidence': 0.0}
        
        # Create face verification record
        face_verification = FaceVerification(
            user_id=user_id,
            document_id=document_id,
            selfie_image_url=selfie_url,
            document_face_image_url=doc_face_url,
            similarity_score=comparison['similarity_score'],
            is_match=comparison['is_match'],
            verified_at=datetime.utcnow() if comparison['is_match'] else None
        )
        
        db.add(face_verification)
        db.commit()
        db.refresh(face_verification)
        
        logger.info(f"Face verification completed: {face_verification.id}")
        
        return FaceVerificationResponse.from_orm(face_verification)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Face verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Face verification failed: {str(e)}"
        )


@router.post("/liveness/check", response_model=LivenessCheckResponse)
async def check_liveness(
    video: Optional[UploadFile] = File(None),
    image: Optional[UploadFile] = File(None),
):
    """
    Check liveness from video or image.
    
    Args:
        video: Optional video file
        image: Optional image file
        
    Returns:
        Liveness check results
    """
    try:
        if not video and not image:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either video or image must be provided"
            )
        
        temp_dir = "temp/liveness"
        os.makedirs(temp_dir, exist_ok=True)
        
        video_path = None
        image_path = None
        
        # Save video
        if video:
            await validate_video_file(video)
            video_filename = f"{uuid_lib.uuid4()}_{sanitize_filename(video.filename)}"
            video_path = os.path.join(temp_dir, video_filename)
            
            with open(video_path, "wb") as f:
                f.write(await video.read())
        
        # Save image
        if image:
            await validate_image_file(image)
            image_filename = f"{uuid_lib.uuid4()}_{sanitize_filename(image.filename)}"
            image_path = os.path.join(temp_dir, image_filename)
            
            with open(image_path, "wb") as f:
                f.write(await image.read())
        
        # Perform liveness check
        result = liveness_service.check_liveness(video_path, image_path)
        
        # Clean up
        if video_path and os.path.exists(video_path):
            os.remove(video_path)
        if image_path and os.path.exists(image_path):
            os.remove(image_path)
        
        return LivenessCheckResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Liveness check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Liveness check failed: {str(e)}"
        )


@router.post("/liveness/challenge", response_model=LivenessChallengeResponse)
async def generate_liveness_challenge(
    request: LivenessChallengeRequest
):
    """
    Generate liveness challenge for user.
    
    Args:
        request: Challenge generation request
        
    Returns:
        Liveness challenge details
    """
    try:
        challenge = liveness_service.generate_challenge(request.challenge_types)
        return LivenessChallengeResponse(**challenge)
        
    except Exception as e:
        logger.error(f"Challenge generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Challenge generation failed: {str(e)}"
        )
