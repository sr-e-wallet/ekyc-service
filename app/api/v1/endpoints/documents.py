"""
Document API endpoints.
Handles document upload, verification, and retrieval operations.
"""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
import os
import uuid as uuid_lib
from loguru import logger

from app.core.database import get_db
from app.schemas.document import (
    DocumentUpload, DocumentResponse, DocumentUploadResponse,
    DocumentVerify
)
from app.models import Document, User
from app.services import ocr_service, storage_service
from app.utils import validate_image_file, sanitize_filename
from app.core.config import DocumentType, VerificationStatus

router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    user_id: UUID = Form(...),
    document_type: str = Form(...),
    front_image: UploadFile = File(...),
    back_image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    Upload document images for verification.
    
    Args:
        user_id: User identifier
        document_type: Type of document (cccd, passport, driver_license)
        front_image: Front side of document
        back_image: Optional back side of document
        db: Database session
        
    Returns:
        Document upload response with document ID and URLs
    """
    try:
        # Validate document type
        if document_type not in DocumentType.ALL_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid document type. Must be one of: {DocumentType.ALL_TYPES}"
            )
        
        # Validate user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User not found: {user_id}"
            )
        
        # Validate front image
        await validate_image_file(front_image)
        
        # Save front image to temporary location
        temp_dir = "temp/uploads"
        os.makedirs(temp_dir, exist_ok=True)
        
        front_filename = f"{uuid_lib.uuid4()}_{sanitize_filename(front_image.filename)}"
        front_temp_path = os.path.join(temp_dir, front_filename)
        
        with open(front_temp_path, "wb") as f:
            f.write(await front_image.read())
        
        # Upload front image to storage
        front_object_name = f"documents/{user_id}/{document_type}/{front_filename}"
        front_url = storage_service.upload_file(
            front_temp_path,
            front_object_name,
            front_image.content_type
        )
        
        # Handle back image if provided
        back_url = None
        if back_image:
            await validate_image_file(back_image)
            
            back_filename = f"{uuid_lib.uuid4()}_{sanitize_filename(back_image.filename)}"
            back_temp_path = os.path.join(temp_dir, back_filename)
            
            with open(back_temp_path, "wb") as f:
                f.write(await back_image.read())
            
            back_object_name = f"documents/{user_id}/{document_type}/{back_filename}"
            back_url = storage_service.upload_file(
                back_temp_path,
                back_object_name,
                back_image.content_type
            )
        
        # Create document record
        document = Document(
            user_id=user_id,
            document_type=document_type,
            front_image_url=front_url,
            back_image_url=back_url,
            verification_status=VerificationStatus.PENDING
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        logger.info(f"Document uploaded: {document.id}")
        
        return DocumentUploadResponse(
            document_id=document.id,
            message="Document uploaded successfully",
            front_image_url=front_url,
            back_image_url=back_url,
            status=VerificationStatus.PENDING
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document upload failed: {str(e)}"
        )


@router.post("/verify", response_model=DocumentResponse)
async def verify_document(
    request: DocumentVerify,
    db: Session = Depends(get_db)
):
    """
    Verify document using OCR extraction.
    
    Args:
        request: Document verification request
        db: Database session
        
    Returns:
        Document with extracted data
    """
    try:
        # Get document
        document = db.query(Document).filter(Document.id == request.document_id).first()
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document not found: {request.document_id}"
            )
        
        # Check if already verified
        if document.verification_status == VerificationStatus.VERIFIED:
            return DocumentResponse.from_orm(document)
        
        # Download images from storage
        temp_dir = "temp/ocr"
        os.makedirs(temp_dir, exist_ok=True)
        
        # Extract object name from URL
        front_object_name = document.front_image_url.split('/')[-3:]
        front_object_name = '/'.join(front_object_name)
        
        front_temp_path = os.path.join(temp_dir, f"front_{document.id}.jpg")
        storage_service.download_file(front_object_name, front_temp_path)
        
        back_temp_path = None
        if document.back_image_url:
            back_object_name = document.back_image_url.split('/')[-3:]
            back_object_name = '/'.join(back_object_name)
            
            back_temp_path = os.path.join(temp_dir, f"back_{document.id}.jpg")
            storage_service.download_file(back_object_name, back_temp_path)
        
        # Perform OCR extraction
        extracted_data = ocr_service.extract_document(
            document.document_type,
            front_temp_path,
            back_temp_path
        )
        
        # Validate extraction quality
        is_valid = ocr_service.validate_extraction(extracted_data)
        
        # Update document
        document.extracted_data = extracted_data
        document.ocr_confidence = extracted_data.get('overall_confidence', 0.0)
        
        if is_valid:
            document.verification_status = VerificationStatus.VERIFIED
            from datetime import datetime
            document.verified_at = datetime.utcnow()
        else:
            document.verification_status = VerificationStatus.REJECTED
            document.rejection_reason = "Low OCR confidence"
        
        db.commit()
        db.refresh(document)
        
        logger.info(f"Document verified: {document.id}, status: {document.verification_status}")
        
        return DocumentResponse.from_orm(document)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document verification failed: {str(e)}"
        )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get document by ID.
    
    Args:
        document_id: Document identifier
        db: Database session
        
    Returns:
        Document details
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document not found: {document_id}"
        )
    
    return DocumentResponse.from_orm(document)


@router.get("/user/{user_id}", response_model=List[DocumentResponse])
async def get_user_documents(
    user_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get all documents for a user.
    
    Args:
        user_id: User identifier
        db: Database session
        
    Returns:
        List of user documents
    """
    documents = db.query(Document).filter(Document.user_id == user_id).all()
    return [DocumentResponse.from_orm(doc) for doc in documents]


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Delete document.
    
    Args:
        document_id: Document identifier
        db: Database session
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document not found: {document_id}"
        )
    
    # Delete from storage
    try:
        front_object_name = document.front_image_url.split('/')[-3:]
        front_object_name = '/'.join(front_object_name)
        storage_service.delete_file(front_object_name)
        
        if document.back_image_url:
            back_object_name = document.back_image_url.split('/')[-3:]
            back_object_name = '/'.join(back_object_name)
            storage_service.delete_file(back_object_name)
    except Exception as e:
        logger.warning(f"Failed to delete files from storage: {e}")
    
    # Delete from database
    db.delete(document)
    db.commit()
    
    logger.info(f"Document deleted: {document_id}")
