"""
Modern styling for the metadata remover application
"""

DARK_THEME = """
QMainWindow {
    background-color: #1a1a2e;
}

QWidget {
    background-color: #1a1a2e;
    color: #eee;
    font-family: 'Segoe UI', sans-serif;
    font-size: 10pt;
}

QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #667eea, stop:1 #764ba2);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    font-weight: bold;
    font-size: 11pt;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #7b8ff0, stop:1 #8b5fb2);
}

QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #5569d0, stop:1 #663b92);
}

QPushButton:disabled {
    background: #2a2a3e;
    color: #666;
}

QPushButton#secondaryButton {
    background: rgba(255, 255, 255, 0.1);
    border: 2px solid #667eea;
}

QPushButton#secondaryButton:hover {
    background: rgba(255, 255, 255, 0.15);
}

QPushButton#dangerButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #e74c3c, stop:1 #c0392b);
}

QPushButton#dangerButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #ec7063, stop:1 #cb4335);
}

QLabel {
    color: #eee;
    background: transparent;
}

QLabel#titleLabel {
    font-size: 24pt;
    font-weight: bold;
    color: #667eea;
}

QLabel#subtitleLabel {
    font-size: 10pt;
    color: #999;
}

QFrame#dropZone {
    background: rgba(255, 255, 255, 0.05);
    border: 3px dashed #667eea;
    border-radius: 16px;
}

QFrame#dropZone:hover {
    background: rgba(102, 126, 234, 0.1);
    border-color: #7b8ff0;
}

QFrame#panel {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 15px;
}

QListWidget {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    padding: 10px;
    outline: none;
}

QListWidget::item {
    background: rgba(255, 255, 255, 0.03);
    border-radius: 6px;
    padding: 10px;
    margin: 5px 0;
    border-left: 3px solid #667eea;
}

QListWidget::item:hover {
    background: rgba(255, 255, 255, 0.08);
}

QListWidget::item:selected {
    background: rgba(102, 126, 234, 0.2);
    border-left: 3px solid #7b8ff0;
}

QTextEdit {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    padding: 10px;
    color: #eee;
    selection-background-color: #667eea;
}

QProgressBar {
    background: rgba(255, 255, 255, 0.05);
    border: none;
    border-radius: 8px;
    height: 16px;
    text-align: center;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #667eea, stop:1 #764ba2);
    border-radius: 8px;
}

QCheckBox {
    spacing: 8px;
    color: #eee;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border-radius: 4px;
    border: 2px solid #667eea;
    background: rgba(255, 255, 255, 0.05);
}

QCheckBox::indicator:checked {
    background: #667eea;
    image: url(none);
}

QCheckBox::indicator:hover {
    border-color: #7b8ff0;
}

QMenuBar {
    background: rgba(255, 255, 255, 0.05);
    color: #eee;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

QMenuBar::item {
    background: transparent;
    padding: 8px 16px;
}

QMenuBar::item:selected {
    background: rgba(102, 126, 234, 0.2);
    border-radius: 4px;
}

QMenu {
    background: #252538;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    padding: 5px;
}

QMenu::item {
    background: transparent;
    padding: 8px 24px;
    border-radius: 4px;
}

QMenu::item:selected {
    background: rgba(102, 126, 234, 0.2);
}

QScrollBar:vertical {
    background: rgba(255, 255, 255, 0.05);
    width: 12px;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background: #667eea;
    border-radius: 6px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background: #7b8ff0;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background: rgba(255, 255, 255, 0.05);
    height: 12px;
    border-radius: 6px;
}

QScrollBar::handle:horizontal {
    background: #667eea;
    border-radius: 6px;
    min-width: 20px;
}

QScrollBar::handle:horizontal:hover {
    background: #7b8ff0;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QDialog {
    background: #1a1a2e;
    border-radius: 12px;
}

QLineEdit {
    background: rgba(255, 255, 255, 0.05);
    border: 2px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    padding: 10px;
    color: #eee;
    selection-background-color: #667eea;
}

QLineEdit:focus {
    border-color: #667eea;
}

QComboBox {
    background: rgba(255, 255, 255, 0.05);
    border: 2px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    padding: 8px;
    color: #eee;
}

QComboBox:hover {
    border-color: #667eea;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: url(none);
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #667eea;
    width: 0;
    height: 0;
}

QComboBox QAbstractItemView {
    background: #252538;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    selection-background-color: rgba(102, 126, 234, 0.2);
    color: #eee;
    padding: 5px;
}

QStatusBar {
    background: rgba(255, 255, 255, 0.05);
    color: #999;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
}
"""


def get_stylesheet():
    """Get the application stylesheet"""
    return DARK_THEME
