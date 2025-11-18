"""Tests for utilities."""
import pytest
from app.utils.validators import (
    validate_email,
    validate_phone,
    validate_cccd_number,
    sanitize_filename
)
from app.utils.exceptions import ValidationError


class TestValidators:
    """Test validation utilities."""
    
    def test_validate_email_valid(self):
        """Test valid email validation."""
        assert validate_email("test@example.com") is True
        assert validate_email("user.name@domain.co.uk") is True
    
    def test_validate_email_invalid(self):
        """Test invalid email validation."""
        with pytest.raises(ValidationError):
            validate_email("invalid-email")
        
        with pytest.raises(ValidationError):
            validate_email("@example.com")
    
    def test_validate_phone_valid(self):
        """Test valid phone validation."""
        assert validate_phone("0901234567") is True
        assert validate_phone("+84901234567") is True
    
    def test_validate_phone_invalid(self):
        """Test invalid phone validation."""
        with pytest.raises(ValidationError):
            validate_phone("123")
        
        with pytest.raises(ValidationError):
            validate_phone("invalid")
    
    def test_validate_cccd_valid(self):
        """Test valid CCCD validation."""
        assert validate_cccd_number("001234567890") is True
    
    def test_validate_cccd_invalid(self):
        """Test invalid CCCD validation."""
        with pytest.raises(ValidationError):
            validate_cccd_number("123")  # Too short
        
        with pytest.raises(ValidationError):
            validate_cccd_number("12345678901234")  # Too long
    
    def test_sanitize_filename(self):
        """Test filename sanitization."""
        assert sanitize_filename("test.jpg") == "test.jpg"
        assert sanitize_filename("../../../etc/passwd") == "passwd"
        assert sanitize_filename("file name.jpg") == "file name.jpg"
