"""
OCR Service using PaddleOCR for document text extraction.
Handles Vietnamese CCCD, passports, and driver licenses.
"""
from typing import Dict, Any, Optional, List, Tuple
import cv2
import numpy as np
from paddleocr import PaddleOCR
from PIL import Image
import re
from loguru import logger

from app.core.config import settings, DocumentType


class OCRService:
    """
    OCR service for extracting text from identity documents.
    Uses PaddleOCR with Vietnamese and English language support.
    """
    
    def __init__(self):
        """Initialize PaddleOCR with Vietnamese and English support."""
        self.ocr = PaddleOCR(
            use_angle_cls=True,
            lang='vi',  # Vietnamese
            use_gpu=False,  # Set to True if GPU available
            show_log=False
        )
        self.ocr_en = PaddleOCR(
            use_angle_cls=True,
            lang='en',
            use_gpu=False,
            show_log=False
        )
        logger.info("OCR Service initialized")
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess image for better OCR results.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Preprocessed image as numpy array
        """
        # Read image
        img = cv2.imread(image_path)
        
        if img is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply denoising
        denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Deskew if needed
        coords = np.column_stack(np.where(thresh > 0))
        if len(coords) > 0:
            angle = cv2.minAreaRect(coords)[-1]
            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle
            
            if abs(angle) > 0.5:
                (h, w) = thresh.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, angle, 1.0)
                thresh = cv2.warpAffine(
                    thresh, M, (w, h),
                    flags=cv2.INTER_CUBIC,
                    borderMode=cv2.BORDER_REPLICATE
                )
        
        return thresh
    
    def extract_text(self, image_path: str, lang: str = 'vi') -> List[Tuple[str, float]]:
        """
        Extract text from image using OCR.
        
        Args:
            image_path: Path to image file
            lang: Language ('vi' or 'en')
            
        Returns:
            List of tuples (text, confidence)
        """
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            # Select OCR engine
            ocr_engine = self.ocr if lang == 'vi' else self.ocr_en
            
            # Perform OCR
            result = ocr_engine.ocr(processed_img, cls=True)
            
            # Extract text and confidence
            text_results = []
            if result and result[0]:
                for line in result[0]:
                    text = line[1][0]
                    confidence = line[1][1]
                    text_results.append((text, confidence))
            
            return text_results
            
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            raise
    
    def extract_cccd_front(self, image_path: str) -> Dict[str, Any]:
        """
        Extract information from CCCD front side.
        
        Args:
            image_path: Path to CCCD front image
            
        Returns:
            Dictionary containing extracted fields
        """
        text_results = self.extract_text(image_path, lang='vi')
        
        extracted_data = {
            'document_number': None,
            'full_name': None,
            'date_of_birth': None,
            'sex': None,
            'nationality': None,
            'place_of_origin': None,
            'place_of_residence': None,
            'expiry_date': None,
            'confidence_scores': {},
            'raw_text': []
        }
        
        # Combine all text
        all_text = ' '.join([text for text, _ in text_results])
        extracted_data['raw_text'] = [text for text, conf in text_results]
        
        # Extract CCCD number (12 digits)
        cccd_pattern = r'\b\d{12}\b'
        cccd_match = re.search(cccd_pattern, all_text)
        if cccd_match:
            extracted_data['document_number'] = cccd_match.group()
            extracted_data['confidence_scores']['document_number'] = 0.95
        
        # Extract name (look for "Họ và tên" or "Full name")
        for i, (text, conf) in enumerate(text_results):
            if 'Họ và tên' in text or 'tên' in text.lower():
                if i + 1 < len(text_results):
                    extracted_data['full_name'] = text_results[i + 1][0]
                    extracted_data['confidence_scores']['full_name'] = text_results[i + 1][1]
                    break
        
        # Extract date of birth (dd/mm/yyyy format)
        dob_pattern = r'\b(\d{2}/\d{2}/\d{4})\b'
        for text, conf in text_results:
            dob_match = re.search(dob_pattern, text)
            if dob_match and ('Sinh' in text or 'sinh' in text or 'Birth' in text):
                extracted_data['date_of_birth'] = dob_match.group(1)
                extracted_data['confidence_scores']['date_of_birth'] = conf
                break
        
        # Extract sex
        for text, conf in text_results:
            if 'Nam' in text or 'Male' in text:
                extracted_data['sex'] = 'Nam'
                extracted_data['confidence_scores']['sex'] = conf
                break
            elif 'Nữ' in text or 'Female' in text:
                extracted_data['sex'] = 'Nữ'
                extracted_data['confidence_scores']['sex'] = conf
                break
        
        # Extract nationality
        for text, conf in text_results:
            if 'Việt Nam' in text or 'Vietnam' in text:
                extracted_data['nationality'] = 'Việt Nam'
                extracted_data['confidence_scores']['nationality'] = conf
                break
        
        # Calculate overall confidence
        confidences = list(extracted_data['confidence_scores'].values())
        if confidences:
            extracted_data['overall_confidence'] = sum(confidences) / len(confidences)
        else:
            extracted_data['overall_confidence'] = 0.0
        
        return extracted_data
    
    def extract_cccd_back(self, image_path: str) -> Dict[str, Any]:
        """
        Extract information from CCCD back side.
        
        Args:
            image_path: Path to CCCD back image
            
        Returns:
            Dictionary containing extracted fields
        """
        text_results = self.extract_text(image_path, lang='vi')
        
        extracted_data = {
            'issue_date': None,
            'expiry_date': None,
            'features': [],
            'confidence_scores': {},
            'raw_text': []
        }
        
        extracted_data['raw_text'] = [text for text, conf in text_results]
        
        # Extract dates
        date_pattern = r'\b(\d{2}/\d{2}/\d{4})\b'
        dates_found = []
        
        for text, conf in text_results:
            date_match = re.search(date_pattern, text)
            if date_match:
                date_str = date_match.group(1)
                if 'Ngày cấp' in text or 'cấp' in text.lower():
                    extracted_data['issue_date'] = date_str
                    extracted_data['confidence_scores']['issue_date'] = conf
                elif 'Có giá trị' in text or 'giá trị' in text.lower():
                    extracted_data['expiry_date'] = date_str
                    extracted_data['confidence_scores']['expiry_date'] = conf
        
        # Calculate overall confidence
        confidences = list(extracted_data['confidence_scores'].values())
        if confidences:
            extracted_data['overall_confidence'] = sum(confidences) / len(confidences)
        else:
            extracted_data['overall_confidence'] = 0.0
        
        return extracted_data
    
    def extract_passport(self, image_path: str) -> Dict[str, Any]:
        """
        Extract information from passport.
        
        Args:
            image_path: Path to passport image
            
        Returns:
            Dictionary containing extracted fields
        """
        text_results = self.extract_text(image_path, lang='en')
        
        extracted_data = {
            'passport_number': None,
            'full_name': None,
            'nationality': None,
            'date_of_birth': None,
            'sex': None,
            'issue_date': None,
            'expiry_date': None,
            'country_code': None,
            'confidence_scores': {},
            'raw_text': []
        }
        
        all_text = ' '.join([text for text, _ in text_results])
        extracted_data['raw_text'] = [text for text, conf in text_results]
        
        # Extract passport number (usually starts with letter followed by digits)
        passport_pattern = r'\b[A-Z]\d{7,8}\b'
        passport_match = re.search(passport_pattern, all_text)
        if passport_match:
            extracted_data['passport_number'] = passport_match.group()
            extracted_data['confidence_scores']['passport_number'] = 0.9
        
        # Extract MRZ (Machine Readable Zone) if present
        mrz_pattern = r'P<[A-Z]{3}[A-Z<]+<<[A-Z<]+'
        mrz_match = re.search(mrz_pattern, all_text.replace(' ', ''))
        if mrz_match:
            mrz_text = mrz_match.group()
            # Parse country code
            if len(mrz_text) > 5:
                extracted_data['country_code'] = mrz_text[2:5]
        
        return extracted_data
    
    def extract_driver_license(self, image_path: str) -> Dict[str, Any]:
        """
        Extract information from driver license.
        
        Args:
            image_path: Path to driver license image
            
        Returns:
            Dictionary containing extracted fields
        """
        text_results = self.extract_text(image_path, lang='vi')
        
        extracted_data = {
            'license_number': None,
            'full_name': None,
            'date_of_birth': None,
            'license_class': None,
            'issue_date': None,
            'expiry_date': None,
            'confidence_scores': {},
            'raw_text': []
        }
        
        all_text = ' '.join([text for text, _ in text_results])
        extracted_data['raw_text'] = [text for text, conf in text_results]
        
        # Extract license number
        license_pattern = r'\b\d{10,12}\b'
        license_match = re.search(license_pattern, all_text)
        if license_match:
            extracted_data['license_number'] = license_match.group()
            extracted_data['confidence_scores']['license_number'] = 0.9
        
        # Extract license class (A1, A2, B1, B2, C, D, E, F, etc.)
        for text, conf in text_results:
            class_match = re.search(r'\b([A-F][12]?)\b', text)
            if class_match:
                extracted_data['license_class'] = class_match.group(1)
                extracted_data['confidence_scores']['license_class'] = conf
                break
        
        return extracted_data
    
    def extract_document(
        self,
        document_type: str,
        front_image_path: str,
        back_image_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Extract information from document based on type.
        
        Args:
            document_type: Type of document (cccd, passport, driver_license)
            front_image_path: Path to front/main image
            back_image_path: Optional path to back image
            
        Returns:
            Dictionary containing all extracted fields
        """
        logger.info(f"Extracting data from {document_type}")
        
        try:
            if document_type == DocumentType.CCCD:
                front_data = self.extract_cccd_front(front_image_path)
                if back_image_path:
                    back_data = self.extract_cccd_back(back_image_path)
                    front_data.update(back_data)
                return front_data
                
            elif document_type == DocumentType.PASSPORT:
                return self.extract_passport(front_image_path)
                
            elif document_type == DocumentType.DRIVER_LICENSE:
                return self.extract_driver_license(front_image_path)
                
            else:
                raise ValueError(f"Unsupported document type: {document_type}")
                
        except Exception as e:
            logger.error(f"Document extraction failed: {e}")
            raise
    
    def validate_extraction(self, extracted_data: Dict[str, Any]) -> bool:
        """
        Validate extracted data quality.
        
        Args:
            extracted_data: Extracted document data
            
        Returns:
            True if data meets quality threshold
        """
        overall_confidence = extracted_data.get('overall_confidence', 0.0)
        return overall_confidence >= settings.OCR_CONFIDENCE_THRESHOLD


# Singleton instance
ocr_service = OCRService()
