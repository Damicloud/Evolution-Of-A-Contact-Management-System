"""Unit tests for validation utilities"""
import pytest
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.validators import validate_email, validate_phone, validate_name, sanitize_input


class TestEmailValidation:
    """Test cases for email validation"""
    
    def test_valid_emails(self):
        """Test valid email formats"""
        valid_emails = [
            "user@example.com",
            "user.name@example.com",
            "user+tag@example.com",
            "user@subdomain.example.com",
            "user123@example.co.uk",
            "USER@EXAMPLE.COM",
            "user_name@example.org",
        ]
        
        for email in valid_emails:
            is_valid, error = validate_email(email)
            assert is_valid, f"Expected '{email}' to be valid, got error: {error}"
            
    def test_invalid_emails(self):
        """Test invalid email formats"""
        invalid_emails = [
            "not-an-email",
            "@example.com",
            "user@",
            "user@.com",
            "user@example",
            "user name@example.com",
            "user@@example.com",
        ]
        
        for email in invalid_emails:
            is_valid, error = validate_email(email)
            assert not is_valid, f"Expected '{email}' to be invalid"
            assert error, "Expected error message for invalid email"
            
    def test_empty_email(self):
        """Empty email should be valid (optional field)"""
        is_valid, error = validate_email("")
        assert is_valid
        assert error == ""
        
        is_valid, error = validate_email(None)
        assert is_valid
        
    def test_email_too_long(self):
        """Email exceeding max length should be invalid"""
        long_email = "a" * 250 + "@example.com"
        is_valid, error = validate_email(long_email)
        assert not is_valid
        assert "too long" in error.lower()


class TestPhoneValidation:
    """Test cases for phone number validation"""
    
    def test_valid_phone_numbers(self):
        """Test valid phone formats"""
        valid_phones = [
            "+1234567890",
            "+234 801 234 5678",
            "08012345678",
            "080-123-4567",
            "(080) 123-4567",
            "+1 (555) 123-4567",
            "1234567",  # Minimum length
        ]
        
        for phone in valid_phones:
            is_valid, error = validate_phone(phone)
            assert is_valid, f"Expected '{phone}' to be valid, got error: {error}"
            
    def test_invalid_phone_numbers(self):
        """Test invalid phone formats"""
        invalid_phones = [
            "123",  # Too short
            "abcdefghij",  # Non-numeric
            "123-abc-4567",  # Contains letters
        ]
        
        for phone in invalid_phones:
            is_valid, error = validate_phone(phone)
            assert not is_valid, f"Expected '{phone}' to be invalid"
            
    def test_empty_phone(self):
        """Empty phone should be valid (optional field)"""
        is_valid, error = validate_phone("")
        assert is_valid
        assert error == ""
        
        is_valid, error = validate_phone(None)
        assert is_valid
        
    def test_phone_too_long(self):
        """Phone exceeding max length should be invalid"""
        long_phone = "1" * 20
        is_valid, error = validate_phone(long_phone)
        assert not is_valid
        assert "too long" in error.lower()


class TestNameValidation:
    """Test cases for name validation"""
    
    def test_valid_names(self):
        """Test valid name formats"""
        valid_names = [
            "John Doe",
            "María García",
            "李明",
            "O'Connor",
            "Jean-Pierre",
            "Jo",  # Minimum length
        ]
        
        for name in valid_names:
            is_valid, error = validate_name(name)
            assert is_valid, f"Expected '{name}' to be valid, got error: {error}"
            
    def test_invalid_names(self):
        """Test invalid name formats"""
        # Empty name
        is_valid, error = validate_name("")
        assert not is_valid
        assert "required" in error.lower()
        
        # Too short
        is_valid, error = validate_name("J")
        assert not is_valid
        assert "at least 2" in error.lower()
        
        # Too long
        is_valid, error = validate_name("A" * 101)
        assert not is_valid
        assert "too long" in error.lower()
        
    def test_whitespace_only_name(self):
        """Whitespace-only name should be invalid"""
        is_valid, error = validate_name("   ")
        assert not is_valid


class TestSanitizeInput:
    """Test cases for input sanitization"""
    
    def test_trim_whitespace(self):
        """Test whitespace trimming"""
        assert sanitize_input("  hello  ") == "hello"
        assert sanitize_input("\n\ttest\n\t") == "test"
        
    def test_normalize_spaces(self):
        """Test multiple space normalization"""
        assert sanitize_input("hello    world") == "hello world"
        
    def test_html_escape(self):
        """Test HTML entity escaping"""
        result = sanitize_input("<script>alert('xss')</script>")
        assert "<script>" not in result
        assert "&lt;" in result
        
    def test_empty_input(self):
        """Test empty/None input handling"""
        assert sanitize_input("") == ""
        assert sanitize_input(None) == ""


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
