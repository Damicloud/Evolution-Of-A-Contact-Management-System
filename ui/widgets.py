"""Custom widgets for the Contact Management System"""

from PySide6.QtWidgets import (
    QLineEdit, QListWidgetItem, QHBoxLayout, QVBoxLayout, 
    QLabel, QWidget, QFrame
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QIcon


class SearchLineEdit(QLineEdit):
    """
    Custom search input with debounced search signal.
    Emits searchTriggered signal after user stops typing.
    """
    
    searchTriggered = Signal(str)
    
    def __init__(self, placeholder: str = "Search contacts...", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setObjectName("searchInput")
        self.setClearButtonEnabled(True)
        
        # Debounce timer
        self._debounce_timer = QTimer()
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(300)  # 300ms debounce
        self._debounce_timer.timeout.connect(self._emit_search)
        
        # Connect text changes to debounce timer
        self.textChanged.connect(self._on_text_changed)
        
    def _on_text_changed(self, text: str):
        """Restart debounce timer on each keystroke"""
        self._debounce_timer.stop()
        self._debounce_timer.start()
        
    def _emit_search(self):
        """Emit the search signal with current text"""
        self.searchTriggered.emit(self.text().strip())
        
    def clear_search(self):
        """Clear search and emit signal"""
        self.clear()
        self.searchTriggered.emit("")


class ContactListItem(QListWidgetItem):
    """
    Custom list widget item that stores full contact data.
    """
    
    def __init__(self, contact, display_number: int = None):
        # Format display text
        display_text = contact.name
        if display_number is not None:
            display_text = f"{display_number}. {contact.name}"
            
        # Add group badge if present
        if contact.group:
            display_text += f"  [{contact.group}]"
            
        super().__init__(display_text)
        
        # Store full contact reference
        self._contact = contact
        self._contact_id = contact.id
        
        # Set tooltip with additional info
        tooltip_parts = [f"Name: {contact.name}"]
        if contact.email:
            tooltip_parts.append(f"Email: {contact.email}")
        if contact.phone:
            tooltip_parts.append(f"Phone: {contact.phone}")
        if contact.group:
            tooltip_parts.append(f"Group: {contact.group}")
            
        self.setToolTip("\n".join(tooltip_parts))
        
    @property
    def contact(self):
        return self._contact
        
    @property
    def contact_id(self) -> int:
        return self._contact_id


class ContactCardWidget(QFrame):
    """
    A card widget displaying contact details in a modern layout.
    """
    
    def __init__(self, contact, parent=None):
        super().__init__(parent)
        self.setObjectName("cardFrame")
        self._contact = contact
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        
        # Name (header)
        name_label = QLabel(self._contact.name)
        name_label.setStyleSheet("font-size: 16px; font-weight: 600;")
        layout.addWidget(name_label)
        
        # Group badge
        if self._contact.group:
            group_label = QLabel(self._contact.group)
            group_label.setStyleSheet("""
                background-color: #818cf8;
                color: white;
                padding: 4px 12px;
                border-radius: 12px;
                font-size: 11px;
                font-weight: 500;
            """)
            group_label.setFixedWidth(group_label.sizeHint().width() + 20)
            layout.addWidget(group_label)
            
        # Details section
        details_layout = QVBoxLayout()
        details_layout.setSpacing(4)
        
        if self._contact.email:
            email_row = self._create_detail_row("📧", self._contact.email)
            details_layout.addLayout(email_row)
            
        if self._contact.phone:
            phone_row = self._create_detail_row("📱", self._contact.phone)
            details_layout.addLayout(phone_row)
            
        if self._contact.address:
            addr_row = self._create_detail_row("📍", self._contact.address)
            details_layout.addLayout(addr_row)
            
        if self._contact.birthday:
            bday_row = self._create_detail_row("🎂", self._contact.birthday.strftime("%B %d, %Y"))
            details_layout.addLayout(bday_row)
            
        layout.addLayout(details_layout)
        
        # Notes
        if self._contact.notes:
            notes_label = QLabel(self._contact.notes)
            notes_label.setWordWrap(True)
            notes_label.setStyleSheet("color: #64748b; font-style: italic;")
            layout.addWidget(notes_label)
            
    def _create_detail_row(self, icon: str, text: str) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(8)
        
        icon_label = QLabel(icon)
        icon_label.setFixedWidth(24)
        row.addWidget(icon_label)
        
        text_label = QLabel(text)
        text_label.setStyleSheet("color: #475569;")
        row.addWidget(text_label)
        row.addStretch()
        
        return row
        
    @property
    def contact(self):
        return self._contact


class SeparatorLine(QFrame):
    """Horizontal separator line"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("separatorFrame")
        self.setFrameShape(QFrame.HLine)
        self.setFixedHeight(1)
