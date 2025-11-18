"""
Face Recognition Service using InsightFace.
Handles face detection, embedding extraction, and face matching.
"""
from typing import Dict, Any, Optional, List, Tuple
import cv2
import numpy as np
from insightface.app import FaceAnalysis
from insightface.model_zoo import get_model
from PIL import Image
from loguru import logger
import os

from app.core.config import settings


class FaceService:
    """
    Face recognition service for eKYC verification.
    Uses InsightFace for face detection and recognition.
    """
    
    def __init__(self):
        """Initialize InsightFace models."""
        try:
            # Initialize face analysis app
            self.app = FaceAnalysis(
                name='buffalo_l',
                providers=['CPUExecutionProvider']  # Use 'CUDAExecutionProvider' for GPU
            )
            self.app.prepare(ctx_id=0, det_size=(640, 640))
            
            logger.info("Face Service initialized with InsightFace")
            
        except Exception as e:
            logger.error(f"Failed to initialize Face Service: {e}")
            raise
    
    def load_image(self, image_path: str) -> np.ndarray:
        """
        Load and prepare image for face processing.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Image as numpy array in BGR format
        """
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Failed to load image: {image_path}")
        return img
    
    def detect_faces(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Detect faces in an image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of detected faces with bounding boxes and landmarks
        """
        try:
            img = self.load_image(image_path)
            
            # Detect faces
            faces = self.app.get(img)
            
            results = []
            for face in faces:
                face_data = {
                    'bbox': face.bbox.tolist(),  # [x1, y1, x2, y2]
                    'confidence': float(face.det_score),
                    'landmarks': face.kps.tolist() if hasattr(face, 'kps') else None,
                    'embedding': face.embedding.tolist() if hasattr(face, 'embedding') else None,
                    'age': int(face.age) if hasattr(face, 'age') else None,
                    'gender': int(face.gender) if hasattr(face, 'gender') else None
                }
                results.append(face_data)
            
            logger.info(f"Detected {len(results)} face(s) in image")
            return results
            
        except Exception as e:
            logger.error(f"Face detection failed: {e}")
            raise
    
    def extract_face_embedding(self, image_path: str) -> Optional[np.ndarray]:
        """
        Extract face embedding from image.
        Assumes image contains a single face.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Face embedding vector or None if no face detected
        """
        try:
            img = self.load_image(image_path)
            faces = self.app.get(img)
            
            if len(faces) == 0:
                logger.warning("No face detected in image")
                return None
            
            if len(faces) > 1:
                logger.warning(f"Multiple faces detected ({len(faces)}), using the largest one")
                # Sort by bounding box area
                faces = sorted(faces, key=lambda x: (x.bbox[2] - x.bbox[0]) * (x.bbox[3] - x.bbox[1]), reverse=True)
            
            embedding = faces[0].embedding
            return embedding
            
        except Exception as e:
            logger.error(f"Embedding extraction failed: {e}")
            raise
    
    def compare_faces(
        self,
        image1_path: str,
        image2_path: str,
        threshold: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Compare two face images and calculate similarity.
        
        Args:
            image1_path: Path to first image
            image2_path: Path to second image
            threshold: Optional custom threshold for matching
            
        Returns:
            Dictionary containing similarity score and match result
        """
        try:
            # Extract embeddings
            embedding1 = self.extract_face_embedding(image1_path)
            embedding2 = self.extract_face_embedding(image2_path)
            
            if embedding1 is None or embedding2 is None:
                return {
                    'similarity_score': 0.0,
                    'is_match': False,
                    'confidence': 0.0,
                    'threshold_used': threshold or settings.FACE_MATCH_THRESHOLD,
                    'error': 'Face not detected in one or both images'
                }
            
            # Calculate cosine similarity
            similarity = self._calculate_similarity(embedding1, embedding2)
            
            # Use provided threshold or default
            threshold = threshold or settings.FACE_MATCH_THRESHOLD
            
            is_match = similarity >= threshold
            
            # Calculate confidence (how far from threshold)
            confidence = abs(similarity - threshold) / threshold
            
            result = {
                'similarity_score': float(similarity),
                'is_match': is_match,
                'confidence': float(min(confidence, 1.0)),
                'threshold_used': threshold
            }
            
            logger.info(f"Face comparison: similarity={similarity:.3f}, match={is_match}")
            return result
            
        except Exception as e:
            logger.error(f"Face comparison failed: {e}")
            raise
    
    def _calculate_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First face embedding
            embedding2: Second face embedding
            
        Returns:
            Similarity score (0-1)
        """
        # Normalize embeddings
        embedding1 = embedding1 / np.linalg.norm(embedding1)
        embedding2 = embedding2 / np.linalg.norm(embedding2)
        
        # Calculate cosine similarity
        similarity = np.dot(embedding1, embedding2)
        
        # Convert to 0-1 range (cosine similarity is -1 to 1)
        similarity = (similarity + 1) / 2
        
        return float(similarity)
    
    def extract_face_from_document(
        self,
        document_image_path: str,
        output_path: Optional[str] = None
    ) -> Optional[str]:
        """
        Extract face region from document image.
        
        Args:
            document_image_path: Path to document image
            output_path: Optional path to save extracted face
            
        Returns:
            Path to extracted face image or None
        """
        try:
            img = self.load_image(document_image_path)
            faces = self.app.get(img)
            
            if len(faces) == 0:
                logger.warning("No face detected in document")
                return None
            
            # Get the largest face
            face = sorted(faces, key=lambda x: (x.bbox[2] - x.bbox[0]) * (x.bbox[3] - x.bbox[1]), reverse=True)[0]
            
            # Extract face region with padding
            bbox = face.bbox.astype(int)
            x1, y1, x2, y2 = bbox
            
            # Add padding
            padding = 20
            h, w = img.shape[:2]
            x1 = max(0, x1 - padding)
            y1 = max(0, y1 - padding)
            x2 = min(w, x2 + padding)
            y2 = min(h, y2 + padding)
            
            # Crop face
            face_img = img[y1:y2, x1:x2]
            
            # Save if output path provided
            if output_path:
                cv2.imwrite(output_path, face_img)
                logger.info(f"Face extracted and saved to {output_path}")
                return output_path
            
            # Otherwise save to temp location
            temp_path = f"temp/face_{os.path.basename(document_image_path)}"
            os.makedirs("temp", exist_ok=True)
            cv2.imwrite(temp_path, face_img)
            logger.info(f"Face extracted and saved to {temp_path}")
            return temp_path
            
        except Exception as e:
            logger.error(f"Face extraction from document failed: {e}")
            raise
    
    def align_face(self, image_path: str, output_path: Optional[str] = None) -> Optional[str]:
        """
        Align face in image for better matching.
        
        Args:
            image_path: Path to image file
            output_path: Optional path to save aligned face
            
        Returns:
            Path to aligned face image
        """
        try:
            img = self.load_image(image_path)
            faces = self.app.get(img)
            
            if len(faces) == 0:
                logger.warning("No face detected for alignment")
                return None
            
            face = faces[0]
            
            # Get alignment matrix if available
            if hasattr(face, 'kps'):
                # Use landmarks for alignment
                # This is a simplified version - InsightFace provides better alignment
                aligned = img  # Placeholder - InsightFace handles alignment internally
                
                if output_path:
                    cv2.imwrite(output_path, aligned)
                    return output_path
            
            return image_path
            
        except Exception as e:
            logger.error(f"Face alignment failed: {e}")
            raise
    
    def verify_face_quality(self, image_path: str) -> Dict[str, Any]:
        """
        Check if face image meets quality requirements.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with quality metrics
        """
        try:
            img = self.load_image(image_path)
            faces = self.app.get(img)
            
            if len(faces) == 0:
                return {
                    'has_face': False,
                    'quality_score': 0.0,
                    'is_acceptable': False,
                    'issues': ['No face detected']
                }
            
            face = faces[0]
            issues = []
            
            # Check face size
            bbox = face.bbox
            face_width = bbox[2] - bbox[0]
            face_height = bbox[3] - bbox[1]
            img_height, img_width = img.shape[:2]
            
            face_ratio = (face_width * face_height) / (img_width * img_height)
            
            if face_ratio < 0.1:
                issues.append('Face too small')
            
            # Check detection confidence
            if face.det_score < 0.8:
                issues.append('Low detection confidence')
            
            # Check if face is centered
            face_center_x = (bbox[0] + bbox[2]) / 2
            face_center_y = (bbox[1] + bbox[3]) / 2
            img_center_x = img_width / 2
            img_center_y = img_height / 2
            
            center_distance = np.sqrt((face_center_x - img_center_x)**2 + (face_center_y - img_center_y)**2)
            max_distance = np.sqrt(img_width**2 + img_height**2) / 4
            
            if center_distance > max_distance:
                issues.append('Face not centered')
            
            # Calculate quality score
            quality_score = face.det_score * 0.5 + (1 - center_distance / max_distance) * 0.3 + min(face_ratio * 5, 1.0) * 0.2
            
            return {
                'has_face': True,
                'quality_score': float(quality_score),
                'is_acceptable': len(issues) == 0 and quality_score > 0.7,
                'issues': issues,
                'face_size_ratio': float(face_ratio),
                'detection_confidence': float(face.det_score)
            }
            
        except Exception as e:
            logger.error(f"Face quality verification failed: {e}")
            raise


# Singleton instance
face_service = FaceService()
