"""
Contact Management System - Modern Qt Application
A comprehensive contact manager with live search, themes, validation, and more.
"""

import sys
import csv
import logging
from datetime import date
from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QPushButton, QListWidget, QLineEdit, QLabel, QMessageBox, QTextEdit,
    QInputDialog, QFileDialog, QFrame, QComboBox, QDateEdit, QStatusBar,
    QToolBar, QMenu, QMenuBar, QSplitter, QGroupBox, QToolButton,
    QSizePolicy
)
from PySide6.QtCore import Qt, QDate, QSize
from PySide6.QtGui import QAction, QKeySequence, QShortcut, QIcon

# Local imports
from config import config, KEYBOARD_SHORTCUTS, DEFAULT_GROUPS
from models.contact import Contact
from database.repository import ContactRepository
from utils.validators import validate_email, validate_phone, validate_name
from ui.themes import LIGHT_THEME, DARK_THEME, get_theme_stylesheet
from ui.widgets import SearchLineEdit, ContactListItem

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ContactManagerApp(QMainWindow):
    """Main application window for Contact Management System"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Contact Management System")
        self.setMinimumSize(config.window_width, config.window_height)
        
        # Initialize state
        self.repository = ContactRepository()
        self.repository.connect()
        self.contacts: list[Contact] = []
        self.current_contact: Optional[Contact] = None
        self.is_dark_mode = config.dark_mode
        self.current_sort_by = "name"
        self.current_sort_ascending = True
        
        # Build UI
        self._setup_ui()
        self._setup_menu_bar()
        self._setup_toolbar()
        self._setup_keyboard_shortcuts()
        self._apply_theme()
        
        # Load data
        self._load_contacts()
        
        logger.info("Application initialized successfully")
        
    def _setup_ui(self):
        """Setup the main UI layout"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)
        
        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Horizontal)
        
        # === Left Panel (Actions) ===
        left_panel = QFrame()
        left_panel.setObjectName("cardFrame")
        left_panel.setFixedWidth(200)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(8)
        
        # Section: Contact Actions
        actions_label = QLabel("Actions")
        actions_label.setObjectName("sectionLabel")
        left_layout.addWidget(actions_label)
        
        self.save_new_button = QPushButton("💾 Save New")
        self.save_new_button.setToolTip(f"Save new contact ({KEYBOARD_SHORTCUTS['save']})")
        self.save_new_button.clicked.connect(self._add_contact)
        left_layout.addWidget(self.save_new_button)
        
        self.update_button = QPushButton("✏️ Update Selected")
        self.update_button.clicked.connect(self._update_contact)
        left_layout.addWidget(self.update_button)
        
        self.delete_button = QPushButton("🗑️ Delete")
        self.delete_button.setObjectName("dangerButton")
        self.delete_button.setToolTip(f"Delete selected ({KEYBOARD_SHORTCUTS['delete']})")
        self.delete_button.clicked.connect(self._delete_contact)
        left_layout.addWidget(self.delete_button)
        
        self.clear_button = QPushButton("Clear Fields")
        self.clear_button.setObjectName("secondaryButton")
        self.clear_button.clicked.connect(self._clear_fields)
        left_layout.addWidget(self.clear_button)
        
        left_layout.addSpacing(16)
        
        # Section: Data Management
        data_label = QLabel("Data")
        data_label.setObjectName("sectionLabel")
        left_layout.addWidget(data_label)
        
        self.import_button = QPushButton("📥 Import CSV")
        self.import_button.setObjectName("secondaryButton")
        self.import_button.setToolTip(f"Import contacts ({KEYBOARD_SHORTCUTS['import']})")
        self.import_button.clicked.connect(self._import_contacts)
        left_layout.addWidget(self.import_button)
        
        self.export_button = QPushButton("📤 Export CSV")
        self.export_button.setObjectName("secondaryButton")
        self.export_button.setToolTip(f"Export contacts ({KEYBOARD_SHORTCUTS['export']})")
        self.export_button.clicked.connect(self._export_contacts)
        left_layout.addWidget(self.export_button)
        
        self.backup_button = QPushButton("💾 Backup DB")
        self.backup_button.setObjectName("secondaryButton")
        self.backup_button.clicked.connect(self._backup_database)
        left_layout.addWidget(self.backup_button)
        
        left_layout.addSpacing(16)
        
        # Section: Tools
        tools_label = QLabel("Tools")
        tools_label.setObjectName("sectionLabel")
        left_layout.addWidget(tools_label)
        
        self.stats_button = QPushButton("📊 Statistics")
        self.stats_button.setObjectName("secondaryButton")
        self.stats_button.clicked.connect(self._show_statistics)
        left_layout.addWidget(self.stats_button)
        
        self.undo_button = QPushButton("↩️ Undo Delete")
        self.undo_button.setObjectName("secondaryButton")
        self.undo_button.setToolTip(f"Undo last delete ({KEYBOARD_SHORTCUTS['undo']})")
        self.undo_button.clicked.connect(self._undo_delete)
        left_layout.addWidget(self.undo_button)
        
        left_layout.addStretch()
        
        # Theme toggle at bottom
        self.theme_button = QPushButton("🌙 Dark Mode")
        self.theme_button.setObjectName("secondaryButton")
        self.theme_button.setToolTip(f"Toggle theme ({KEYBOARD_SHORTCUTS['toggle_theme']})")
        self.theme_button.clicked.connect(self._toggle_theme)
        left_layout.addWidget(self.theme_button)
        
        splitter.addWidget(left_panel)
        
        # === Center Panel (Contact List) ===
        center_panel = QFrame()
        center_panel.setObjectName("cardFrame")
        center_layout = QVBoxLayout(center_panel)
        center_layout.setContentsMargins(12, 12, 12, 12)
        center_layout.setSpacing(12)
        
        # Title
        title_label = QLabel("📇 Contact Manager")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        center_layout.addWidget(title_label)
        
        # Search bar
        search_layout = QHBoxLayout()
        self.search_input = SearchLineEdit("🔍 Search contacts...")
        self.search_input.searchTriggered.connect(self._on_search)
        search_layout.addWidget(self.search_input)
        
        # Sort dropdown
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Name ↑", "Name ↓", "Email ↑", "Email ↓", "Date Added ↑", "Date Added ↓"])
        self.sort_combo.setFixedWidth(120)
        self.sort_combo.currentTextChanged.connect(self._on_sort_changed)
        search_layout.addWidget(self.sort_combo)
        
        center_layout.addLayout(search_layout)
        
        # Group filter
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Filter by group:"))
        self.group_filter_combo = QComboBox()
        self.group_filter_combo.addItem("All Groups")
        self.group_filter_combo.addItems(DEFAULT_GROUPS)
        self.group_filter_combo.currentTextChanged.connect(self._on_group_filter_changed)
        filter_layout.addWidget(self.group_filter_combo)
        filter_layout.addStretch()
        
        self.contact_count_label = QLabel("0 contacts")
        self.contact_count_label.setStyleSheet("color: #64748b;")
        filter_layout.addWidget(self.contact_count_label)
        center_layout.addLayout(filter_layout)
        
        # Contact list
        self.contact_list = QListWidget()
        self.contact_list.itemSelectionChanged.connect(self._on_contact_selected)
        self.contact_list.setMinimumWidth(300)
        center_layout.addWidget(self.contact_list)
        
        splitter.addWidget(center_panel)
        
        # === Right Panel (Contact Details) ===
        right_panel = QFrame()
        right_panel.setObjectName("cardFrame")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(12, 12, 12, 12)
        right_layout.setSpacing(12)
        
        details_label = QLabel("Contact Details")
        details_label.setObjectName("sectionLabel")
        right_layout.addWidget(details_label)
        
        # Form layout for fields
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        # Name field (required)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name *")
        form_layout.addRow("Name:", self.name_input)
        
        # Email field
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("email@example.com")
        form_layout.addRow("Email:", self.email_input)
        
        # Phone field  
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+234 801 234 5678")
        form_layout.addRow("Phone:", self.phone_input)
        
        # Address field
        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Street, City, Country")
        form_layout.addRow("Address:", self.address_input)
        
        # Birthday field
        self.birthday_input = QDateEdit()
        self.birthday_input.setCalendarPopup(True)
        self.birthday_input.setDisplayFormat("yyyy-MM-dd")
        self.birthday_input.setSpecialValueText("No date set")
        self.birthday_input.setDate(QDate(1900, 1, 1))  # Special value
        form_layout.addRow("Birthday:", self.birthday_input)
        
        # Group field
        self.group_input = QComboBox()
        self.group_input.setEditable(True)
        self.group_input.addItem("")
        self.group_input.addItems(DEFAULT_GROUPS)
        form_layout.addRow("Group:", self.group_input)
        
        # Notes field
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Additional notes...")
        self.notes_input.setMaximumHeight(100)
        form_layout.addRow("Notes:", self.notes_input)
        
        right_layout.addWidget(form_widget)
        
        # Validation feedback label
        self.validation_label = QLabel("")
        self.validation_label.setWordWrap(True)
        self.validation_label.setStyleSheet("color: #ef4444; padding: 8px;")
        right_layout.addWidget(self.validation_label)
        
        right_layout.addStretch()
        
        # Quick action buttons
        quick_actions = QHBoxLayout()
        
        save_btn = QPushButton("💾 Save New")
        save_btn.setObjectName("successButton")
        save_btn.clicked.connect(self._add_contact)
        quick_actions.addWidget(save_btn)
        
        update_btn = QPushButton("✏️ Update")
        update_btn.clicked.connect(self._update_contact)
        quick_actions.addWidget(update_btn)
        
        right_layout.addLayout(quick_actions)
        
        splitter.addWidget(right_panel)
        
        # Set splitter proportions
        splitter.setSizes([200, 400, 350])
        
        main_layout.addWidget(splitter)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
    def _setup_menu_bar(self):
        """Setup the menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        import_action = QAction("Import CSV...", self)
        import_action.setShortcut(QKeySequence(KEYBOARD_SHORTCUTS['import']))
        import_action.triggered.connect(self._import_contacts)
        file_menu.addAction(import_action)
        
        export_action = QAction("Export CSV...", self)
        export_action.setShortcut(QKeySequence(KEYBOARD_SHORTCUTS['export']))
        export_action.triggered.connect(self._export_contacts)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        backup_action = QAction("Backup Database...", self)
        backup_action.triggered.connect(self._backup_database)
        file_menu.addAction(backup_action)
        
        restore_action = QAction("Restore from Backup...", self)
        restore_action.triggered.connect(self._restore_database)
        file_menu.addAction(restore_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu("&Edit")
        
        new_action = QAction("New Contact", self)
        new_action.setShortcut(QKeySequence(KEYBOARD_SHORTCUTS['new']))
        new_action.triggered.connect(self._clear_fields)
        edit_menu.addAction(new_action)
        
        save_action = QAction("Save Contact", self)
        save_action.setShortcut(QKeySequence(KEYBOARD_SHORTCUTS['save']))
        save_action.triggered.connect(self._add_contact)
        edit_menu.addAction(save_action)
        
        edit_menu.addSeparator()
        
        undo_action = QAction("Undo Delete", self)
        undo_action.setShortcut(QKeySequence(KEYBOARD_SHORTCUTS['undo']))
        undo_action.triggered.connect(self._undo_delete)
        edit_menu.addAction(undo_action)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        
        refresh_action = QAction("Refresh List", self)
        refresh_action.setShortcut(QKeySequence.Refresh)
        refresh_action.triggered.connect(self._load_contacts)
        view_menu.addAction(refresh_action)
        
        stats_action = QAction("Statistics", self)
        stats_action.triggered.connect(self._show_statistics)
        view_menu.addAction(stats_action)
        
        view_menu.addSeparator()
        
        theme_action = QAction("Toggle Dark Mode", self)
        theme_action.setShortcut(QKeySequence(KEYBOARD_SHORTCUTS['toggle_theme']))
        theme_action.triggered.connect(self._toggle_theme)
        view_menu.addAction(theme_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
        
        shortcuts_action = QAction("Keyboard Shortcuts", self)
        shortcuts_action.triggered.connect(self._show_shortcuts)
        help_menu.addAction(shortcuts_action)
        
    def _setup_toolbar(self):
        """Setup the toolbar"""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)
        
        # Add actions with icons (using emoji as placeholder)
        toolbar.addAction("➕ New", self._clear_fields)
        toolbar.addAction("💾 Save", self._add_contact)
        toolbar.addSeparator()
        toolbar.addAction("📥 Import", self._import_contacts)
        toolbar.addAction("📤 Export", self._export_contacts)
        toolbar.addSeparator()
        toolbar.addAction("🔄 Refresh", self._load_contacts)
        
    def _setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        # Search focus
        search_shortcut = QShortcut(QKeySequence(KEYBOARD_SHORTCUTS['search']), self)
        search_shortcut.activated.connect(lambda: self.search_input.setFocus())
        
        # Delete
        delete_shortcut = QShortcut(QKeySequence(KEYBOARD_SHORTCUTS['delete']), self)
        delete_shortcut.activated.connect(self._delete_contact)
        
    def _apply_theme(self):
        """Apply the current theme"""
        theme = DARK_THEME if self.is_dark_mode else LIGHT_THEME
        self.setStyleSheet(get_theme_stylesheet(theme))
        
        # Update theme button text
        if hasattr(self, 'theme_button'):
            self.theme_button.setText("☀️ Light Mode" if self.is_dark_mode else "🌙 Dark Mode")
            
    def _toggle_theme(self):
        """Toggle between light and dark theme"""
        self.is_dark_mode = not self.is_dark_mode
        config.dark_mode = self.is_dark_mode
        self._apply_theme()
        self.status_bar.showMessage(f"Switched to {'Dark' if self.is_dark_mode else 'Light'} theme")
        
    # === Data Operations ===
    
    def _load_contacts(self):
        """Load all contacts from database"""
        try:
            self.contacts = self.repository.get_all(
                order_by=self.current_sort_by,
                ascending=self.current_sort_ascending
            )
            self._update_contact_list()
            self._update_group_filter()
            self.status_bar.showMessage(f"Loaded {len(self.contacts)} contacts")
        except Exception as e:
            logger.error(f"Error loading contacts: {e}")
            QMessageBox.critical(self, "Error", f"Failed to load contacts: {e}")
            
    def _update_contact_list(self, contacts: list = None):
        """Update the contact list widget"""
        self.contact_list.clear()
        display_contacts = contacts if contacts is not None else self.contacts
        
        for i, contact in enumerate(display_contacts, 1):
            item = ContactListItem(contact, i)
            self.contact_list.addItem(item)
            
        self.contact_count_label.setText(f"{len(display_contacts)} contacts")
        
    def _update_group_filter(self):
        """Update the group filter dropdown with current groups"""
        current = self.group_filter_combo.currentText()
        self.group_filter_combo.clear()
        self.group_filter_combo.addItem("All Groups")
        
        # Add default groups
        for group in DEFAULT_GROUPS:
            self.group_filter_combo.addItem(group)
            
        # Add any custom groups from database
        db_groups = self.repository.get_groups()
        for group in db_groups:
            if group not in DEFAULT_GROUPS:
                self.group_filter_combo.addItem(group)
                
        # Restore selection
        index = self.group_filter_combo.findText(current)
        if index >= 0:
            self.group_filter_combo.setCurrentIndex(index)
            
    def _on_search(self, query: str):
        """Handle search query"""
        if not query:
            self._update_contact_list()
            return
            
        try:
            results = self.repository.search(query)
            self._update_contact_list(results)
            self.status_bar.showMessage(f"Found {len(results)} contacts matching '{query}'")
        except Exception as e:
            logger.error(f"Search error: {e}")
            
    def _on_sort_changed(self, sort_text: str):
        """Handle sort option change"""
        sort_map = {
            "Name ↑": ("name", True),
            "Name ↓": ("name", False),
            "Email ↑": ("email", True),
            "Email ↓": ("email", False),
            "Date Added ↑": ("created_at", True),
            "Date Added ↓": ("created_at", False),
        }
        
        if sort_text in sort_map:
            self.current_sort_by, self.current_sort_ascending = sort_map[sort_text]
            self._load_contacts()
            
    def _on_group_filter_changed(self, group: str):
        """Handle group filter change"""
        if group == "All Groups":
            self._update_contact_list()
        else:
            try:
                filtered = self.repository.filter_by_group(group)
                self._update_contact_list(filtered)
                self.status_bar.showMessage(f"Showing {len(filtered)} contacts in '{group}'")
            except Exception as e:
                logger.error(f"Filter error: {e}")
                
    def _on_contact_selected(self):
        """Handle contact selection in list"""
        selected_items = self.contact_list.selectedItems()
        if not selected_items:
            self.current_contact = None
            return
            
        item = selected_items[0]
        if isinstance(item, ContactListItem):
            self.current_contact = item.contact
            self._populate_fields(self.current_contact)
            
    def _populate_fields(self, contact: Contact):
        """Populate form fields with contact data"""
        self.name_input.setText(contact.name or "")
        self.email_input.setText(contact.email or "")
        self.phone_input.setText(contact.phone or "")
        self.address_input.setText(contact.address or "")
        self.notes_input.setText(contact.notes or "")
        
        # Birthday
        if contact.birthday:
            self.birthday_input.setDate(QDate(
                contact.birthday.year,
                contact.birthday.month,
                contact.birthday.day
            ))
        else:
            self.birthday_input.setDate(QDate(1900, 1, 1))
            
        # Group
        if contact.group:
            index = self.group_input.findText(contact.group)
            if index >= 0:
                self.group_input.setCurrentIndex(index)
            else:
                self.group_input.setCurrentText(contact.group)
        else:
            self.group_input.setCurrentIndex(0)
            
        self.validation_label.clear()
        
    def _clear_fields(self):
        """Clear all input fields"""
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.address_input.clear()
        self.notes_input.clear()
        self.birthday_input.setDate(QDate(1900, 1, 1))
        self.group_input.setCurrentIndex(0)
        self.validation_label.clear()
        self.current_contact = None
        self.contact_list.clearSelection()
        self.name_input.setFocus()
        self.status_bar.showMessage("Fields cleared - ready for new contact")
        
    def _get_contact_from_fields(self) -> Contact:
        """Create Contact object from form fields"""
        # Get birthday (None if special value)
        birthday = None
        bday_date = self.birthday_input.date()
        if bday_date.year() != 1900:
            birthday = date(bday_date.year(), bday_date.month(), bday_date.day())
            
        return Contact(
            id=self.current_contact.id if self.current_contact else None,
            name=self.name_input.text().strip(),
            email=self.email_input.text().strip() or None,
            phone=self.phone_input.text().strip() or None,
            address=self.address_input.text().strip() or None,
            birthday=birthday,
            group=self.group_input.currentText().strip() or None,
            notes=self.notes_input.toPlainText().strip() or None
        )
        
    def _validate_contact(self, contact: Contact) -> tuple[bool, list[str]]:
        """Validate contact data"""
        errors = []
        
        # Name validation
        name_valid, name_error = validate_name(contact.name)
        if not name_valid:
            errors.append(name_error)
            
        # Email validation
        email_valid, email_error = validate_email(contact.email or "")
        if not email_valid:
            errors.append(email_error)
            
        # Phone validation
        phone_valid, phone_error = validate_phone(contact.phone or "")
        if not phone_valid:
            errors.append(phone_error)
            
        return len(errors) == 0, errors
        
    def _add_contact(self):
        """Add a new contact"""
        contact = self._get_contact_from_fields()
        
        # Validate
        is_valid, errors = self._validate_contact(contact)
        if not is_valid:
            self.validation_label.setText("⚠️ " + "\n⚠️ ".join(errors))
            return
            
        # Check for duplicate name
        if self.repository.name_exists(contact.name):
            QMessageBox.warning(
                self, "Duplicate Name",
                f"A contact named '{contact.name}' already exists. Please use a unique name."
            )
            return
            
        try:
            self.repository.create(contact)
            QMessageBox.information(self, "Success", f"Contact '{contact.name}' added successfully!")
            self._load_contacts()
            self._clear_fields()
        except Exception as e:
            logger.error(f"Error adding contact: {e}")
            QMessageBox.critical(self, "Error", f"Failed to add contact: {e}")
            
    def _update_contact(self):
        """Update the selected contact"""
        if not self.current_contact:
            QMessageBox.warning(self, "No Selection", "Please select a contact to update.")
            return
            
        contact = self._get_contact_from_fields()
        
        # Validate
        is_valid, errors = self._validate_contact(contact)
        if not is_valid:
            self.validation_label.setText("⚠️ " + "\n⚠️ ".join(errors))
            return
            
        # Check for duplicate name (excluding current contact)
        if self.repository.name_exists(contact.name, exclude_id=contact.id):
            QMessageBox.warning(
                self, "Duplicate Name",
                f"A contact named '{contact.name}' already exists. Please use a unique name."
            )
            return
            
        try:
            self.repository.update(contact)
            QMessageBox.information(self, "Success", f"Contact '{contact.name}' updated successfully!")
            self._load_contacts()
            self._clear_fields()
        except Exception as e:
            logger.error(f"Error updating contact: {e}")
            QMessageBox.critical(self, "Error", f"Failed to update contact: {e}")
            
    def _delete_contact(self):
        """Delete the selected contact"""
        if not self.current_contact:
            QMessageBox.warning(self, "No Selection", "Please select a contact to delete.")
            return
            
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete '{self.current_contact.name}'?\n\nYou can undo this action.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.repository.delete(self.current_contact.id)
                self.status_bar.showMessage(f"Deleted '{self.current_contact.name}' - Press Ctrl+Z to undo")
                self._load_contacts()
                self._clear_fields()
            except Exception as e:
                logger.error(f"Error deleting contact: {e}")
                QMessageBox.critical(self, "Error", f"Failed to delete contact: {e}")
                
    def _undo_delete(self):
        """Undo the last delete operation"""
        try:
            restored = self.repository.undo_last_delete()
            if restored:
                QMessageBox.information(self, "Restored", f"Contact '{restored.name}' has been restored!")
                self._load_contacts()
            else:
                QMessageBox.information(self, "Nothing to Undo", "No deleted contacts to restore.")
        except Exception as e:
            logger.error(f"Error undoing delete: {e}")
            QMessageBox.critical(self, "Error", f"Failed to restore contact: {e}")
            
    # === Import/Export ===
    
    def _import_contacts(self):
        """Import contacts from CSV file"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Import Contacts",
            "", "CSV Files (*.csv);;All Files (*.*)"
        )
        
        if not filename:
            return
            
        try:
            imported_count = 0
            skipped_count = 0
            errors = []
            
            with open(filename, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    try:
                        # Map CSV columns to contact fields
                        contact = Contact(
                            name=row.get('Name', row.get('name', '')),
                            email=row.get('Email', row.get('email', '')),
                            phone=row.get('Phone', row.get('phone', '')),
                            address=row.get('Address', row.get('address', '')),
                            notes=row.get('Notes', row.get('notes', '')),
                            group=row.get('Group', row.get('group', ''))
                        )
                        
                        if not contact.name:
                            skipped_count += 1
                            continue
                            
                        if self.repository.name_exists(contact.name):
                            skipped_count += 1
                            continue
                            
                        self.repository.create(contact)
                        imported_count += 1
                        
                    except Exception as e:
                        errors.append(str(e))
                        
            self._load_contacts()
            
            message = f"Import complete!\n\nImported: {imported_count}\nSkipped (duplicates): {skipped_count}"
            if errors:
                message += f"\nErrors: {len(errors)}"
                
            QMessageBox.information(self, "Import Complete", message)
            
        except Exception as e:
            logger.error(f"Import error: {e}")
            QMessageBox.critical(self, "Import Error", f"Failed to import contacts: {e}")
            
    def _export_contacts(self):
        """Export contacts to CSV file"""
        if not self.contacts:
            QMessageBox.information(self, "No Contacts", "No contacts to export.")
            return
            
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Contacts",
            "contacts.csv", "CSV Files (*.csv);;All Files (*.*)"
        )
        
        if not filename:
            return
            
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Header
                writer.writerow(['Name', 'Email', 'Phone', 'Address', 'Birthday', 'Group', 'Notes'])
                
                # Data
                for contact in self.contacts:
                    writer.writerow([
                        contact.name,
                        contact.email or '',
                        contact.phone or '',
                        contact.address or '',
                        contact.birthday.isoformat() if contact.birthday else '',
                        contact.group or '',
                        contact.notes or ''
                    ])
                    
            QMessageBox.information(
                self, "Export Complete",
                f"Successfully exported {len(self.contacts)} contacts to:\n{filename}"
            )
            
        except Exception as e:
            logger.error(f"Export error: {e}")
            QMessageBox.critical(self, "Export Error", f"Failed to export contacts: {e}")
            
    # === Backup/Restore ===
    
    def _backup_database(self):
        """Create database backup"""
        try:
            backup_path = self.repository.backup()
            QMessageBox.information(
                self, "Backup Complete",
                f"Database backed up successfully to:\n{backup_path}"
            )
        except Exception as e:
            logger.error(f"Backup error: {e}")
            QMessageBox.critical(self, "Backup Error", f"Failed to backup database: {e}")
            
    def _restore_database(self):
        """Restore database from backup"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Restore from Backup",
            "backups", "Database Files (*.db);;All Files (*.*)"
        )
        
        if not filename:
            return
            
        reply = QMessageBox.warning(
            self, "Confirm Restore",
            "This will replace all current data with the backup.\n\nAre you sure you want to continue?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.repository.restore(filename)
                self._load_contacts()
                QMessageBox.information(self, "Restore Complete", "Database restored successfully!")
            except Exception as e:
                logger.error(f"Restore error: {e}")
                QMessageBox.critical(self, "Restore Error", f"Failed to restore database: {e}")
                
    # === Statistics ===
    
    def _show_statistics(self):
        """Show contact statistics"""
        try:
            stats = self.repository.get_statistics()
            
            if stats.get("total", 0) == 0:
                QMessageBox.information(self, "Statistics", "No contacts to analyze.")
                return
                
            message = f"""📊 Contact Statistics

Total Contacts: {stats['total']}

📧 With Email: {stats['with_email']} ({stats['with_email']*100//stats['total']}%)
📱 With Phone: {stats['with_phone']} ({stats['with_phone']*100//stats['total']}%)
📍 With Address: {stats['with_address']} ({stats['with_address']*100//stats['total']}%)
🎂 With Birthday: {stats['with_birthday']} ({stats['with_birthday']*100//stats['total']}%)
📝 With Notes: {stats['with_notes']} ({stats['with_notes']*100//stats['total']}%)

Name Length:
  Shortest: {stats['min_name_length']} characters
  Longest: {stats['max_name_length']} characters
  Average: {stats['avg_name_length']:.1f} characters

Groups in use: {', '.join(stats['groups']) if stats['groups'] else 'None'}
"""
            
            QMessageBox.information(self, "Contact Statistics", message)
            
        except Exception as e:
            logger.error(f"Statistics error: {e}")
            QMessageBox.critical(self, "Error", f"Failed to calculate statistics: {e}")
            
    # === Help ===
    
    def _show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self, "About Contact Manager",
            """<h2>Contact Management System</h2>
            <p>Version 2.0</p>
            <p>A modern contact management application built with Python and Qt.</p>
            <p><b>Features:</b></p>
            <ul>
                <li>Full CRUD operations</li>
                <li>Live search with debounce</li>
                <li>Dark/Light themes</li>
                <li>CSV Import/Export</li>
                <li>Database backup/restore</li>
                <li>Undo delete</li>
                <li>Contact groups</li>
                <li>Input validation</li>
            </ul>
            """
        )
        
    def _show_shortcuts(self):
        """Show keyboard shortcuts"""
        shortcuts_text = """<h3>Keyboard Shortcuts</h3>
        <table>
        <tr><td><b>Ctrl+S</b></td><td>Save new contact</td></tr>
        <tr><td><b>Ctrl+N</b></td><td>New contact (clear fields)</td></tr>
        <tr><td><b>Ctrl+F</b></td><td>Focus search</td></tr>
        <tr><td><b>Delete</b></td><td>Delete selected contact</td></tr>
        <tr><td><b>Ctrl+Z</b></td><td>Undo last delete</td></tr>
        <tr><td><b>Ctrl+E</b></td><td>Export contacts</td></tr>
        <tr><td><b>Ctrl+I</b></td><td>Import contacts</td></tr>
        <tr><td><b>Ctrl+T</b></td><td>Toggle theme</td></tr>
        </table>
        """
        QMessageBox.information(self, "Keyboard Shortcuts", shortcuts_text)
        
    def closeEvent(self, event):
        """Handle application close"""
        reply = QMessageBox.question(
            self, "Exit Application",
            "Are you sure you want to exit?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.repository.close()
            event.accept()
        else:
            event.ignore()


def main():
    """Application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Contact Management System")
    app.setApplicationVersion("2.0")
    
    window = ContactManagerApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()