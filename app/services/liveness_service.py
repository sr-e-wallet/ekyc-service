"""
Liveness Detection Service.
Detects if the subject is a real person or a spoof (photo/video).
"""
from typing import Dict, Any, Optional, List
import cv2
import numpy as np
from PIL import Image
from loguru import logger
import os
from datetime import datetime, timedelta

from app.core.config import settings


class LivenessService:
    """
    Liveness detection service for anti-spoofing.
    Implements eye blink detection, head movement analysis, and texture analysis.
    """
    
    def __init__(self):
        """Initialize liveness detection models."""
        # Load face cascade for detection
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        # Load eye cascade for blink detection
        eye_cascade_path = cv2.data.haarcascades + 'haarcascade_eye.xml'
        self.eye_cascade = cv2.CascadeClassifier(eye_cascade_path)
        
        logger.info("Liveness Service initialized")
    
    def detect_eye_blink(self, video_path: str, min_blinks: int = 2) -> Dict[str, Any]:
        """
        Detect eye blinks in video to verify liveness.
        
        Args:
            video_path: Path to video file
            min_blinks: Minimum number of blinks required
            
        Returns:
            Dictionary with blink detection results
        """
        try:
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                raise ValueError(f"Failed to open video: {video_path}")
            
            blink_count = 0
            eyes_detected_prev = True
            frame_count = 0
            total_frames = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                total_frames += 1
                
                # Convert to grayscale
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Detect faces
                faces = self.face_cascade.detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100)
                )
                
                if len(faces) > 0:
                    # Get the largest face
                    face = max(faces, key=lambda f: f[2] * f[3])
                    x, y, w, h = face
                    
                    # Region of interest for eyes (upper half of face)
                    roi_gray = gray[y:y + h//2, x:x + w]
                    
                    # Detect eyes
                    eyes = self.eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=3)
                    
                    eyes_detected = len(eyes) >= 2
                    
                    # Blink detected: eyes were visible, now not visible
                    if eyes_detected_prev and not eyes_detected:
                        blink_count += 1
                        logger.debug(f"Blink detected at frame {total_frames}")
                    
                    eyes_detected_prev = eyes_detected
                    frame_count += 1
            
            cap.release()
            
            result = {
                'blinks_detected': blink_count,
                'min_blinks_required': min_blinks,
                'is_live': blink_count >= min_blinks,
                'total_frames': total_frames,
                'frames_with_face': frame_count,
                'confidence': min(blink_count / max(min_blinks, 1), 1.0)
            }
            
            logger.info(f"Blink detection: {blink_count} blinks in {total_frames} frames")
            return result
            
        except Exception as e:
            logger.error(f"Eye blink detection failed: {e}")
            raise
    
    def detect_head_movement(self, video_path: str) -> Dict[str, Any]:
        """
        Detect head movement in video.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with head movement results
        """
        try:
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                raise ValueError(f"Failed to open video: {video_path}")
            
            face_positions = []
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
                
                if len(faces) > 0:
                    face = faces[0]
                    x, y, w, h = face
                    
                    # Store center position
                    center_x = x + w // 2
                    center_y = y + h // 2
                    face_positions.append((center_x, center_y, w, h))
                
                frame_count += 1
            
            cap.release()
            
            if len(face_positions) < 2:
                return {
                    'movement_detected': False,
                    'is_live': False,
                    'confidence': 0.0,
                    'reason': 'Insufficient face tracking data'
                }
            
            # Calculate movement variance
            positions_array = np.array(face_positions)
            x_positions = positions_array[:, 0]
            y_positions = positions_array[:, 1]
            
            x_variance = np.var(x_positions)
            y_variance = np.var(y_positions)
            total_variance = x_variance + y_variance
            
            # Determine if there's significant movement
            movement_threshold = 100  # Adjust based on testing
            has_movement = total_variance > movement_threshold
            
            # Check for unnatural movement (too fast or too consistent)
            if len(positions_array) > 10:
                # Check velocity changes
                velocities = np.diff(positions_array[:, :2], axis=0)
                velocity_variance = np.var(velocities)
                
                # Natural movement has varying velocity
                is_natural = velocity_variance > 10
            else:
                is_natural = True
            
            result = {
                'movement_detected': has_movement,
                'is_natural_movement': is_natural,
                'is_live': has_movement and is_natural,
                'movement_variance': float(total_variance),
                'confidence': min(total_variance / (movement_threshold * 2), 1.0)
            }
            
            logger.info(f"Head movement: variance={total_variance:.2f}, natural={is_natural}")
            return result
            
        except Exception as e:
            logger.error(f"Head movement detection failed: {e}")
            raise
    
    def analyze_texture(self, image_path: str) -> Dict[str, Any]:
        """
        Analyze image texture to detect photo/screen spoofing.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with texture analysis results
        """
        try:
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Failed to load image: {image_path}")
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Calculate Laplacian variance (blur detection)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Calculate LBP (Local Binary Pattern) for texture
            lbp = self._calculate_lbp(gray)
            lbp_variance = np.var(lbp)
            
            # Frequency domain analysis
            f_transform = np.fft.fft2(gray)
            f_shift = np.fft.fftshift(f_transform)
            magnitude_spectrum = 20 * np.log(np.abs(f_shift) + 1)
            freq_variance = np.var(magnitude_spectrum)
            
            # Real faces have higher texture variance
            is_real = laplacian_var > 100 and lbp_variance > 50
            
            # Calculate confidence score
            laplacian_score = min(laplacian_var / 500, 1.0)
            lbp_score = min(lbp_variance / 200, 1.0)
            confidence = (laplacian_score + lbp_score) / 2
            
            result = {
                'is_real_texture': is_real,
                'laplacian_variance': float(laplacian_var),
                'lbp_variance': float(lbp_variance),
                'confidence': float(confidence),
                'is_blurry': laplacian_var < 100
            }
            
            logger.info(f"Texture analysis: real={is_real}, confidence={confidence:.3f}")
            return result
            
        except Exception as e:
            logger.error(f"Texture analysis failed: {e}")
            raise
    
    def _calculate_lbp(self, image: np.ndarray, radius: int = 1) -> np.ndarray:
        """
        Calculate Local Binary Pattern for texture analysis.
        
        Args:
            image: Grayscale image
            radius: Radius for LBP calculation
            
        Returns:
            LBP image
        """
        rows, cols = image.shape
        lbp = np.zeros((rows - 2 * radius, cols - 2 * radius), dtype=np.uint8)
        
        for i in range(radius, rows - radius):
            for j in range(radius, cols - radius):
                center = image[i, j]
                binary_string = ''
                
                # 8 neighbors
                neighbors = [
                    image[i - radius, j - radius], image[i - radius, j], image[i - radius, j + radius],
                    image[i, j + radius], image[i + radius, j + radius], image[i + radius, j],
                    image[i + radius, j - radius], image[i, j - radius]
                ]
                
                for neighbor in neighbors:
                    binary_string += '1' if neighbor >= center else '0'
                
                lbp[i - radius, j - radius] = int(binary_string, 2)
        
        return lbp
    
    def check_liveness(
        self,
        video_path: Optional[str] = None,
        image_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive liveness check.
        
        Args:
            video_path: Optional path to video file
            image_path: Optional path to image file
            
        Returns:
            Dictionary with overall liveness results
        """
        try:
            checks_performed = {}
            scores = []
            
            # Video-based checks
            if video_path and os.path.exists(video_path):
                # Eye blink detection
                blink_result = self.detect_eye_blink(video_path)
                checks_performed['blink'] = blink_result
                scores.append(blink_result['confidence'])
                
                # Head movement detection
                movement_result = self.detect_head_movement(video_path)
                checks_performed['movement'] = movement_result
                scores.append(movement_result['confidence'])
            
            # Image-based checks
            if image_path and os.path.exists(image_path):
                # Texture analysis
                texture_result = self.analyze_texture(image_path)
                checks_performed['texture'] = texture_result
                scores.append(texture_result['confidence'])
            
            # Calculate overall score
            if scores:
                overall_score = sum(scores) / len(scores)
            else:
                overall_score = 0.0
            
            # Determine liveness status
            is_live = overall_score >= settings.LIVENESS_THRESHOLD
            
            if is_live:
                liveness_status = 'live'
            elif overall_score >= settings.LIVENESS_THRESHOLD * 0.5:
                liveness_status = 'uncertain'
            else:
                liveness_status = 'spoof'
            
            result = {
                'is_live': is_live,
                'liveness_score': float(overall_score),
                'liveness_status': liveness_status,
                'checks_performed': checks_performed,
                'confidence': float(overall_score),
                'threshold_used': settings.LIVENESS_THRESHOLD
            }
            
            logger.info(f"Liveness check: status={liveness_status}, score={overall_score:.3f}")
            return result
            
        except Exception as e:
            logger.error(f"Liveness check failed: {e}")
            raise
    
    def generate_challenge(self, challenge_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Generate liveness challenge for user.
        
        Args:
            challenge_types: List of challenge types to include
            
        Returns:
            Dictionary with challenge details
        """
        if challenge_types is None:
            challenge_types = ['blink', 'turn_head']
        
        session_id = f"liveness_{datetime.utcnow().timestamp()}"
        
        instructions = {
            'blink': 'Blink your eyes 2-3 times',
            'turn_head': 'Turn your head left and right',
            'smile': 'Smile naturally',
            'nod': 'Nod your head up and down'
        }
        
        selected_instructions = {
            ct: instructions.get(ct, 'Perform action') 
            for ct in challenge_types
        }
        
        result = {
            'session_id': session_id,
            'challenges': challenge_types,
            'instructions': selected_instructions,
            'expires_at': datetime.utcnow() + timedelta(minutes=5)
        }
        
        logger.info(f"Generated liveness challenge: {session_id}")
        return result


# Singleton instance
liveness_service = LivenessService()
