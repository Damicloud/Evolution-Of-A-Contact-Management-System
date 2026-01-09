"""Input validation utilities"""
import re
import html
from typing import Tuple

from config import EMAIL_PATTERN, PHONE_PATTERN


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email format.
    
    Args:
        email: Email string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not email or email.strip() == "":
        return True, ""  # Empty email is valid (optional)
        
    email = email.strip()
    
    if len(email) > 254:
        return False, "Email is too long (max 254 characters)"
        
    if re.match(EMAIL_PATTERN, email):
        return True, ""
        
    return False, f"Invalid email format: '{email}'"


def validate_phone(phone: str) -> Tuple[bool, str]:
    """
    Validate phone number format.
    Accepts various international formats.
    
    Args:
        phone: Phone number string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone or phone.strip() == "":
        return True, ""  # Empty phone is valid (optional)
        
    phone = phone.strip()
    
    # Remove common separators for length check
    cleaned = re.sub(r'[\s\-\.\(\)\+]', '', phone)
    
    if not cleaned.isdigit():
        # Allow + at the start
        if not (phone.startswith('+') and cleaned.replace('+', '').isdigit()):
            if not re.match(PHONE_PATTERN, phone):
                return False, f"Invalid phone format: '{phone}'"
    
    if len(cleaned) < 7:
        return False, f"Phone number too short (minimum 7 digits): '{phone}'"
        
    if len(cleaned) > 15:
        return False, f"Phone number too long (maximum 15 digits): '{phone}'"
        
    return True, ""


def sanitize_input(text: str) -> str:
    """
    Sanitize user input by escaping HTML and trimming whitespace.
    
    Args:
        text: Raw user input
        
    Returns:
        Sanitized string
    """
    if not text:
        return ""
        
    # Strip leading/trailing whitespace
    text = text.strip()
    
    # Escape HTML entities to prevent injection
    text = html.escape(text)
    
    # Normalize multiple spaces to single space
    text = re.sub(r'\s+', ' ', text)
    
    return text


def validate_name(name: str) -> Tuple[bool, str]:
    """
    Validate contact name.
    
    Args:
        name: Name string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not name or name.strip() == "":
        return False, "Name is required"
        
    name = name.strip()
    
    if len(name) < 2:
        return False, "Name must be at least 2 characters"
        
    if len(name) > 100:
        return False, "Name is too long (max 100 characters)"
        
    return True, ""


def format_phone_display(phone: str) -> str:
    """
    Format phone number for display.
    
    Args:
        phone: Raw phone number
        
    Returns:
        Formatted phone number
    """
    if not phone:
        return ""
        
    # Simple formatting - just clean up spacing
    cleaned = re.sub(r'\s+', ' ', phone.strip())
    return cleaned
