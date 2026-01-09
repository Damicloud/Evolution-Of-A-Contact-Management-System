"""Contact model with validation"""
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional
import re

from config import EMAIL_PATTERN, PHONE_PATTERN


@dataclass
class Contact:
    """
    Represents a contact with all associated information.
    Uses dataclass for clean, type-safe data handling.
    """
    id: Optional[int] = None
    name: str = ""
    email: Optional[str] = None
    phone: Optional[str] = None
    notes: Optional[str] = None
    address: Optional[str] = None
    birthday: Optional[date] = None
    group: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate and sanitize fields after initialization"""
        self.name = self.name.strip() if self.name else ""
        self.email = self.email.strip() if self.email else None
        self.phone = self.phone.strip() if self.phone else None
        self.notes = self.notes.strip() if self.notes else None
        self.address = self.address.strip() if self.address else None
        self.group = self.group.strip() if self.group else None
        
        # Convert empty strings to None for optional fields
        if self.email == "":
            self.email = None
        if self.phone == "":
            self.phone = None
        if self.notes == "":
            self.notes = None
        if self.address == "":
            self.address = None
        if self.group == "":
            self.group = None
            
    @property
    def is_valid(self) -> bool:
        """Check if contact has minimum required data"""
        return bool(self.name)
    
    def validate_email(self) -> tuple[bool, str]:
        """
        Validate email format.
        Returns (is_valid, error_message)
        """
        if not self.email:
            return True, ""  # Empty email is valid (optional field)
        
        if re.match(EMAIL_PATTERN, self.email):
            return True, ""
        return False, f"Invalid email format: {self.email}"
    
    def validate_phone(self) -> tuple[bool, str]:
        """
        Validate phone number format.
        Returns (is_valid, error_message)
        """
        if not self.phone:
            return True, ""  # Empty phone is valid (optional field)
        
        # Remove common separators for validation
        cleaned = re.sub(r'[\s\-\.\(\)]', '', self.phone)
        if re.match(PHONE_PATTERN, self.phone) and len(cleaned) >= 7:
            return True, ""
        return False, f"Invalid phone format: {self.phone}"
    
    def validate_all(self) -> tuple[bool, list[str]]:
        """
        Validate all fields.
        Returns (is_valid, list_of_errors)
        """
        errors = []
        
        if not self.name:
            errors.append("Name is required")
            
        email_valid, email_error = self.validate_email()
        if not email_valid:
            errors.append(email_error)
            
        phone_valid, phone_error = self.validate_phone()
        if not phone_valid:
            errors.append(phone_error)
            
        return len(errors) == 0, errors
    
    def to_dict(self) -> dict:
        """Convert contact to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "notes": self.notes,
            "address": self.address,
            "birthday": self.birthday.isoformat() if self.birthday else None,
            "group": self.group,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Contact":
        """Create Contact from dictionary"""
        birthday = None
        if data.get("birthday"):
            try:
                birthday = date.fromisoformat(data["birthday"])
            except (ValueError, TypeError):
                pass
                
        created_at = datetime.now()
        if data.get("created_at"):
            try:
                created_at = datetime.fromisoformat(data["created_at"])
            except (ValueError, TypeError):
                pass
        
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            email=data.get("email"),
            phone=data.get("phone"),
            notes=data.get("notes"),
            address=data.get("address"),
            birthday=birthday,
            group=data.get("group"),
            created_at=created_at
        )
    
    @classmethod
    def from_tuple(cls, row: tuple) -> "Contact":
        """
        Create Contact from database row tuple.
        Expected order: (id, name, email, phone, notes, address, birthday, group, created_at)
        """
        birthday = None
        if len(row) > 6 and row[6]:
            try:
                birthday = date.fromisoformat(row[6])
            except (ValueError, TypeError):
                pass
                
        created_at = datetime.now()
        if len(row) > 8 and row[8]:
            try:
                created_at = datetime.fromisoformat(row[8])
            except (ValueError, TypeError):
                pass
        
        return cls(
            id=row[0] if len(row) > 0 else None,
            name=row[1] if len(row) > 1 else "",
            email=row[2] if len(row) > 2 else None,
            phone=row[3] if len(row) > 3 else None,
            notes=row[4] if len(row) > 4 else None,
            address=row[5] if len(row) > 5 else None,
            birthday=birthday,
            group=row[7] if len(row) > 7 else None,
            created_at=created_at
        )
    
    def __str__(self) -> str:
        return f"Contact(name={self.name}, email={self.email}, phone={self.phone})"
    
    def __repr__(self) -> str:
        return self.__str__()
