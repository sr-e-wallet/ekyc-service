"""Tests for OCR service."""
import pytest
from app.services.ocr_service import OCRService


class TestOCRService:
    """Test OCR service functionality."""
    
    def test_ocr_service_initialization(self):
        """Test OCR service can be initialized."""
        service = OCRService()
        assert service is not None
        assert service.ocr is not None
    
    def test_extract_text_invalid_path(self):
        """Test extract text with invalid image path."""
        service = OCRService()
        with pytest.raises(Exception):
            service.extract_text("invalid_path.jpg")
    
    def test_validate_extraction(self):
        """Test extraction validation."""
        service = OCRService()
        
        # Valid extraction
        valid_data = {'overall_confidence': 0.8}
        assert service.validate_extraction(valid_data) is True
        
        # Invalid extraction
        invalid_data = {'overall_confidence': 0.5}
        assert service.validate_extraction(invalid_data) is False
