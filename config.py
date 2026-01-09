# Application Configuration
import os
from pathlib import Path
from typing import Dict, Any
from dataclasses import dataclass, field

# Database settings
DB_FILE = "contacts.db"
DB_BACKUP_DIR = "backups"

# Validation patterns
EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
PHONE_PATTERN = r'^[\+]?[(]?[0-9]{1,4}[)]?[-\s\./0-9]*$'

# Keyboard shortcuts
KEYBOARD_SHORTCUTS: Dict[str, str] = {
    "save": "Ctrl+S",
    "search": "Ctrl+F",
    "delete": "Delete",
    "new": "Ctrl+N",
    "export": "Ctrl+E",
    "import": "Ctrl+I",
    "undo": "Ctrl+Z",
    "toggle_theme": "Ctrl+T",
}

# Available contact groups
DEFAULT_GROUPS = [
    "Family",
    "Friends",
    "Work",
    "Business",
    "Other"
]

# Theme settings
@dataclass
class ThemeColors:
    """Theme color definitions"""
    background: str
    surface: str
    primary: str
    primary_hover: str
    text: str
    text_secondary: str
    border: str
    success: str
    warning: str
    error: str
    input_bg: str
    
@dataclass  
class AppConfig:
    """Application configuration container"""
    db_file: str = DB_FILE
    db_backup_dir: str = DB_BACKUP_DIR
    email_pattern: str = EMAIL_PATTERN
    phone_pattern: str = PHONE_PATTERN
    keyboard_shortcuts: Dict[str, str] = field(default_factory=lambda: KEYBOARD_SHORTCUTS.copy())
    default_groups: list = field(default_factory=lambda: DEFAULT_GROUPS.copy())
    dark_mode: bool = False
    window_width: int = 1000
    window_height: int = 700

# Singleton config instance
config = AppConfig()
