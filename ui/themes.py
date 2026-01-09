"""Modern theme stylesheets for the Contact Management System"""

from dataclasses import dataclass


@dataclass
class ThemeColors:
    """Theme color palette"""
    background: str
    surface: str
    surface_variant: str
    primary: str
    primary_hover: str
    primary_pressed: str
    secondary: str
    text: str
    text_secondary: str
    text_muted: str
    border: str
    border_focus: str
    success: str
    warning: str
    error: str
    input_bg: str
    scrollbar: str
    scrollbar_hover: str


# Light Theme Colors
LIGHT_THEME = ThemeColors(
    background="#f5f7fa",
    surface="#ffffff",
    surface_variant="#e8ecf1",
    primary="#4f46e5",
    primary_hover="#4338ca",
    primary_pressed="#3730a3",
    secondary="#64748b",
    text="#1e293b",
    text_secondary="#475569",
    text_muted="#94a3b8",
    border="#e2e8f0",
    border_focus="#4f46e5",
    success="#10b981",
    warning="#f59e0b",
    error="#ef4444",
    input_bg="#ffffff",
    scrollbar="#cbd5e1",
    scrollbar_hover="#94a3b8",
)

# Dark Theme Colors
DARK_THEME = ThemeColors(
    background="#0f172a",
    surface="#1e293b",
    surface_variant="#334155",
    primary="#818cf8",
    primary_hover="#a5b4fc",
    primary_pressed="#6366f1",
    secondary="#94a3b8",
    text="#f1f5f9",
    text_secondary="#cbd5e1",
    text_muted="#64748b",
    border="#334155",
    border_focus="#818cf8",
    success="#34d399",
    warning="#fbbf24",
    error="#f87171",
    input_bg="#1e293b",
    scrollbar="#475569",
    scrollbar_hover="#64748b",
)


def get_theme_stylesheet(theme: ThemeColors) -> str:
    """Generate Qt stylesheet from theme colors"""
    return f"""
    /* Main Window */
    QMainWindow {{
        background-color: {theme.background};
    }}
    
    QWidget {{
        background-color: {theme.background};
        color: {theme.text};
        font-family: 'Segoe UI', 'Inter', sans-serif;
        font-size: 13px;
    }}
    
    /* Labels */
    QLabel {{
        color: {theme.text};
        background: transparent;
    }}
    
    QLabel#titleLabel {{
        font-size: 24px;
        font-weight: 600;
        color: {theme.primary};
        padding: 10px;
    }}
    
    QLabel#sectionLabel {{
        font-size: 14px;
        font-weight: 600;
        color: {theme.text_secondary};
        padding: 5px 0;
    }}
    
    /* Buttons */
    QPushButton {{
        background-color: {theme.primary};
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
        min-height: 20px;
    }}
    
    QPushButton:hover {{
        background-color: {theme.primary_hover};
    }}
    
    QPushButton:pressed {{
        background-color: {theme.primary_pressed};
    }}
    
    QPushButton:disabled {{
        background-color: {theme.text_muted};
        color: {theme.surface};
    }}
    
    QPushButton#secondaryButton {{
        background-color: {theme.surface};
        color: {theme.text};
        border: 1px solid {theme.border};
    }}
    
    QPushButton#secondaryButton:hover {{
        background-color: {theme.surface_variant};
        border-color: {theme.primary};
    }}
    
    QPushButton#dangerButton {{
        background-color: {theme.error};
    }}
    
    QPushButton#dangerButton:hover {{
        background-color: #dc2626;
    }}
    
    QPushButton#successButton {{
        background-color: {theme.success};
    }}
    
    QPushButton#successButton:hover {{
        background-color: #059669;
    }}
    
    QPushButton#iconButton {{
        background-color: transparent;
        color: {theme.text_secondary};
        padding: 8px;
        min-width: 36px;
        max-width: 36px;
        min-height: 36px;
        max-height: 36px;
        border-radius: 18px;
    }}
    
    QPushButton#iconButton:hover {{
        background-color: {theme.surface_variant};
        color: {theme.primary};
    }}
    
    /* Input Fields */
    QLineEdit {{
        background-color: {theme.input_bg};
        color: {theme.text};
        border: 2px solid {theme.border};
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 13px;
        selection-background-color: {theme.primary};
    }}
    
    QLineEdit:focus {{
        border-color: {theme.border_focus};
    }}
    
    QLineEdit:disabled {{
        background-color: {theme.surface_variant};
        color: {theme.text_muted};
    }}
    
    QLineEdit#searchInput {{
        padding-left: 36px;
        border-radius: 20px;
    }}
    
    QTextEdit {{
        background-color: {theme.input_bg};
        color: {theme.text};
        border: 2px solid {theme.border};
        border-radius: 8px;
        padding: 10px;
        font-size: 13px;
        selection-background-color: {theme.primary};
    }}
    
    QTextEdit:focus {{
        border-color: {theme.border_focus};
    }}
    
    /* Combo Box */
    QComboBox {{
        background-color: {theme.input_bg};
        color: {theme.text};
        border: 2px solid {theme.border};
        border-radius: 8px;
        padding: 8px 14px;
        min-width: 120px;
    }}
    
    QComboBox:hover {{
        border-color: {theme.primary};
    }}
    
    QComboBox::drop-down {{
        border: none;
        width: 30px;
    }}
    
    QComboBox::down-arrow {{
        width: 12px;
        height: 12px;
    }}
    
    QComboBox QAbstractItemView {{
        background-color: {theme.surface};
        color: {theme.text};
        border: 1px solid {theme.border};
        border-radius: 8px;
        selection-background-color: {theme.primary};
        selection-color: white;
    }}
    
    /* Date Edit */
    QDateEdit {{
        background-color: {theme.input_bg};
        color: {theme.text};
        border: 2px solid {theme.border};
        border-radius: 8px;
        padding: 8px 14px;
    }}
    
    QDateEdit:focus {{
        border-color: {theme.border_focus};
    }}
    
    QDateEdit::drop-down {{
        border: none;
        width: 30px;
    }}
    
    /* List Widget */
    QListWidget {{
        background-color: {theme.surface};
        color: {theme.text};
        border: 2px solid {theme.border};
        border-radius: 12px;
        padding: 8px;
        outline: none;
    }}
    
    QListWidget::item {{
        background-color: transparent;
        color: {theme.text};
        border-radius: 8px;
        padding: 12px 16px;
        margin: 2px 0;
    }}
    
    QListWidget::item:hover {{
        background-color: {theme.surface_variant};
    }}
    
    QListWidget::item:selected {{
        background-color: {theme.primary};
        color: white;
    }}
    
    /* Scroll Bars */
    QScrollBar:vertical {{
        background-color: transparent;
        width: 12px;
        margin: 4px;
    }}
    
    QScrollBar::handle:vertical {{
        background-color: {theme.scrollbar};
        border-radius: 4px;
        min-height: 30px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background-color: {theme.scrollbar_hover};
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    
    QScrollBar:horizontal {{
        background-color: transparent;
        height: 12px;
        margin: 4px;
    }}
    
    QScrollBar::handle:horizontal {{
        background-color: {theme.scrollbar};
        border-radius: 4px;
        min-width: 30px;
    }}
    
    QScrollBar::handle:horizontal:hover {{
        background-color: {theme.scrollbar_hover};
    }}
    
    /* Frames */
    QFrame {{
        background-color: transparent;
    }}
    
    QFrame#cardFrame {{
        background-color: {theme.surface};
        border: 1px solid {theme.border};
        border-radius: 12px;
        padding: 16px;
    }}
    
    QFrame#separatorFrame {{
        background-color: {theme.border};
        max-height: 1px;
    }}
    
    /* Status Bar */
    QStatusBar {{
        background-color: {theme.surface};
        color: {theme.text_secondary};
        border-top: 1px solid {theme.border};
        padding: 8px;
    }}
    
    QStatusBar::item {{
        border: none;
    }}
    
    /* Tool Bar */
    QToolBar {{
        background-color: {theme.surface};
        border-bottom: 1px solid {theme.border};
        padding: 8px;
        spacing: 8px;
    }}
    
    QToolBar::separator {{
        background-color: {theme.border};
        width: 1px;
        margin: 6px 12px;
    }}
    
    /* Menu Bar */
    QMenuBar {{
        background-color: {theme.surface};
        color: {theme.text};
        border-bottom: 1px solid {theme.border};
        padding: 4px;
    }}
    
    QMenuBar::item {{
        padding: 8px 16px;
        border-radius: 6px;
    }}
    
    QMenuBar::item:selected {{
        background-color: {theme.surface_variant};
    }}
    
    QMenu {{
        background-color: {theme.surface};
        color: {theme.text};
        border: 1px solid {theme.border};
        border-radius: 8px;
        padding: 8px;
    }}
    
    QMenu::item {{
        padding: 10px 24px;
        border-radius: 6px;
    }}
    
    QMenu::item:selected {{
        background-color: {theme.primary};
        color: white;
    }}
    
    /* Message Box */
    QMessageBox {{
        background-color: {theme.surface};
    }}
    
    QMessageBox QLabel {{
        color: {theme.text};
    }}
    
    /* Tooltips */
    QToolTip {{
        background-color: {theme.surface};
        color: {theme.text};
        border: 1px solid {theme.border};
        border-radius: 6px;
        padding: 8px 12px;
    }}
    
    /* Group Box */
    QGroupBox {{
        font-weight: 600;
        border: 2px solid {theme.border};
        border-radius: 12px;
        margin-top: 12px;
        padding-top: 12px;
    }}
    
    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 16px;
        padding: 0 8px;
        color: {theme.text_secondary};
    }}
    
    /* Checkbox */
    QCheckBox {{
        spacing: 8px;
        color: {theme.text};
    }}
    
    QCheckBox::indicator {{
        width: 20px;
        height: 20px;
        border-radius: 4px;
        border: 2px solid {theme.border};
        background-color: {theme.input_bg};
    }}
    
    QCheckBox::indicator:checked {{
        background-color: {theme.primary};
        border-color: {theme.primary};
    }}
    
    QCheckBox::indicator:hover {{
        border-color: {theme.primary};
    }}
    """
