# API Documentation

## Overview

This eKYC (Electronic Know Your Customer) service provides comprehensive identity verification through document OCR, face recognition, and liveness detection.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, implement JWT-based authentication.

## Endpoints

### Documents

#### Upload Document
```http
POST /api/v1/documents/upload
```

**Form Data:**
- `user_id` (UUID): User identifier
- `document_type` (string): Type of document (cccd, passport, driver_license)
- `front_image` (file): Front side image
- `back_image` (file, optional): Back side image

**Response:**
```json
{
  "document_id": "uuid",
  "message": "Document uploaded successfully",
  "front_image_url": "string",
  "back_image_url": "string",
  "status": "pending"
}
```

#### Verify Document
```http
POST /api/v1/documents/verify
```

**Request Body:**
```json
{
  "document_id": "uuid"
}
```

**Response:**
```json
{
  "id": "uuid",
  "document_type": "cccd",
  "extracted_data": {...},
  "verification_status": "verified",
  "ocr_confidence": 0.85
}
```

#### Get Document
```http
GET /api/v1/documents/{document_id}
```

**Response:** Document object

### Face Recognition

#### Detect Faces
```http
POST /api/v1/faces/detect
```

**Form Data:**
- `image` (file): Image containing faces

**Response:**
```json
{
  "faces_detected": 1,
  "bounding_boxes": [[x1, y1, x2, y2]],
  "confidence_scores": [0.99],
  "landmarks": [...]
}
```

#### Compare Faces
```http
POST /api/v1/faces/compare
```

**Form Data:**
- `image1` (file): First face image
- `image2` (file): Second face image

**Response:**
```json
{
  "similarity_score": 0.85,
  "is_match": true,
  "confidence": 0.8,
  "threshold_used": 0.6
}
```

#### Verify Face
```http
POST /api/v1/faces/verify
```

**Form Data:**
- `user_id` (UUID): User identifier
- `document_id` (UUID): Document identifier
- `selfie` (file): Selfie image

**Response:** FaceVerification object

### Liveness Detection

#### Check Liveness
```http
POST /api/v1/faces/liveness/check
```

**Form Data:**
- `video` (file, optional): Video file
- `image` (file, optional): Image file

**Response:**
```json
{
  "is_live": true,
  "liveness_score": 0.9,
  "liveness_status": "live",
  "checks_performed": {...},
  "confidence": 0.9
}
```

#### Generate Challenge
```http
POST /api/v1/faces/liveness/challenge
```

**Request Body:**
```json
{
  "challenge_types": ["blink", "turn_head"]
}
```

**Response:**
```json
{
  "session_id": "string",
  "challenges": ["blink", "turn_head"],
  "instructions": {...},
  "expires_at": "2024-01-01T00:00:00Z"
}
```

### Verification Flow

#### Start Verification
```http
POST /api/v1/verification/start
```

**Request Body:**
```json
{
  "user_id": "uuid",
  "document_type": "cccd"
}
```

**Response:**
```json
{
  "session_id": "string",
  "verification_id": "uuid",
  "status": "pending",
  "next_step": "document_upload",
  "message": "Verification session created"
}
```

#### Get Verification Status
```http
GET /api/v1/verification/status/{session_id}
```

**Response:**
```json
{
  "session_id": "string",
  "status": "verified",
  "document_verified": true,
  "face_verified": true,
  "liveness_verified": true,
  "overall_score": 0.85,
  "completed_at": "2024-01-01T00:00:00Z"
}
```

#### Complete Verification
```http
POST /api/v1/verification/complete
```

**Request Body:**
```json
{
  "session_id": "string",
  "final_check": true
}
```

**Response:**
```json
{
  "session_id": "string",
  "status": "verified",
  "is_verified": true,
  "overall_score": 0.85,
  "document_score": 0.9,
  "face_score": 0.85,
  "liveness_score": 0.8,
  "message": "Verification completed successfully",
  "user_verified": true
}
```

## Error Responses

All error responses follow this format:

```json
{
  "error": "ERROR_CODE",
  "message": "Human readable message",
  "detail": "Detailed error information"
}
```

### Common Error Codes

- `VALIDATION_ERROR`: Request validation failed
- `DOCUMENT_NOT_FOUND`: Document not found
- `USER_NOT_FOUND`: User not found
- `FACE_NOT_DETECTED`: No face detected in image
- `LIVENESS_CHECK_FAILED`: Liveness check failed
- `INTERNAL_SERVER_ERROR`: Server error

## Rate Limiting

Currently not implemented. Consider adding rate limiting in production.

## File Size Limits

- Images: 10MB maximum
- Videos: 10MB maximum (30 seconds max duration)

## Supported Formats

**Images:**
- JPEG (.jpg, .jpeg)
- PNG (.png)

**Videos:**
- MP4 (.mp4)
- AVI (.avi)
