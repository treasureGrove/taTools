# -*- coding: utf-8 -*-
"""
Miku赛博朋克工具样式
"""

MIKU_TOOL_STYLE = """
    QWidget {
        background-color: rgba(18, 22, 28, 255);
        color: #E8E8E8;
    }
    #toolHeader {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 rgba(0, 220, 255, 30),
            stop:1 rgba(150, 0, 255, 20));
        border: 2px solid rgba(0, 230, 255, 60);
        border-radius: 10px;
        padding: 15px;
    }
    #toolTitle {
        font-size: 24px;
        font-weight: bold;
        color: #00FFFF;
        letter-spacing: 2px;
    }
    #toolDesc {
        font-size: 13px;
        color: #AAA;
        margin-top: 5px;
    }
    #toolPanel {
        background: rgba(15, 20, 28, 220);
        border: 1px solid rgba(0, 220, 255, 40);
        border-radius: 8px;
        padding: 10px;
    }
    #sectionTitle {
        font-size: 15px;
        font-weight: bold;
        color: #00DCFF;
        letter-spacing: 1px;
    }
    QPushButton {
        background: rgba(30, 40, 55, 200);
        border: 2px solid rgba(0, 220, 255, 80);
        border-radius: 6px;
        color: #E8E8E8;
        padding: 8px 16px;
        font-size: 13px;
        font-weight: bold;
    }
    QPushButton:hover {
        background: rgba(40, 50, 70, 220);
        border: 2px solid rgba(0, 230, 255, 150);
    }
    QPushButton:pressed {
        background: rgba(50, 60, 80, 240);
        border: 2px solid rgba(0, 240, 255, 200);
    }
    QPushButton:disabled {
        background: rgba(25, 30, 38, 150);
        border: 2px solid rgba(60, 60, 70, 100);
        color: #666;
    }
    #primaryButton {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 rgba(0, 220, 255, 100),
            stop:1 rgba(0, 180, 255, 100));
        border: 2px solid rgba(0, 240, 255, 150);
    }
    #primaryButton:hover {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 rgba(0, 240, 255, 130),
            stop:1 rgba(0, 200, 255, 130));
    }
    #secondaryButton {
        background: rgba(25, 32, 42, 200);
        border: 2px solid rgba(100, 100, 120, 100);
    }
    #secondaryButton:hover {
        background: rgba(35, 42, 52, 220);
        border: 2px solid rgba(120, 120, 140, 150);
    }
    #settingLabel {
        font-size: 14px;
        font-weight: bold;
        color: #00DCFF;
    }
    #subSettingLabel {
        font-size: 12px;
        color: #AAA;
    }
    #qualityValue {
        font-size: 14px;
        font-weight: bold;
        color: #FF00FF;
    }
    QComboBox {
        background: rgba(20, 28, 38, 200);
        border: 2px solid rgba(0, 220, 255, 60);
        border-radius: 6px;
        color: #E8E8E8;
        padding: 8px;
        font-size: 13px;
    }
    QComboBox:hover {
        border: 2px solid rgba(0, 230, 255, 120);
    }
    QComboBox:focus {
        border: 2px solid rgba(0, 240, 255, 180);
    }
    QComboBox::drop-down {
        border: none;
        width: 30px;
    }
    QComboBox::down-arrow {
        image: none;
        border-left: 6px solid transparent;
        border-right: 6px solid transparent;
        border-top: 8px solid #00DCFF;
        margin-right: 10px;
    }
    QComboBox QAbstractItemView {
        background: rgba(15, 20, 28, 250);
        border: 2px solid rgba(0, 220, 255, 80);
        border-radius: 6px;
        color: #E8E8E8;
        selection-background-color: rgba(0, 220, 255, 100);
    }
    QSlider::groove:horizontal {
        background: rgba(30, 40, 55, 200);
        height: 6px;
        border-radius: 3px;
    }
    QSlider::handle:horizontal {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 rgba(0, 220, 255, 255),
            stop:1 rgba(0, 180, 255, 255));
        width: 18px;
        height: 18px;
        margin: -6px 0;
        border-radius: 9px;
        border: 2px solid rgba(255, 255, 255, 100);
    }
    QSlider::handle:horizontal:hover {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 rgba(0, 240, 255, 255),
            stop:1 rgba(0, 200, 255, 255));
        width: 20px;
        height: 20px;
        margin: -7px 0;
    }
    QCheckBox {
        color: #E8E8E8;
        spacing: 8px;
        font-size: 13px;
    }
    QCheckBox::indicator {
        width: 20px;
        height: 20px;
        background: rgba(20, 28, 38, 200);
        border: 2px solid rgba(0, 220, 255, 80);
        border-radius: 4px;
    }
    QCheckBox::indicator:hover {
        border: 2px solid rgba(0, 230, 255, 150);
    }
    QCheckBox::indicator:checked {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 rgba(0, 220, 255, 200),
            stop:1 rgba(0, 180, 255, 200));
    }
    QRadioButton {
        color: #E8E8E8;
        spacing: 8px;
        font-size: 13px;
    }
    QRadioButton::indicator {
        width: 20px;
        height: 20px;
        background: rgba(20, 28, 38, 200);
        border: 2px solid rgba(0, 220, 255, 80);
        border-radius: 10px;
    }
    QRadioButton::indicator:hover {
        border: 2px solid rgba(0, 230, 255, 150);
    }
    QRadioButton::indicator:checked {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 rgba(0, 220, 255, 200),
            stop:1 rgba(0, 180, 255, 200));
    }
    QListWidget {
        background: rgba(15, 20, 28, 200);
        border: 2px solid rgba(0, 220, 255, 50);
        border-radius: 6px;
        color: #E8E8E8;
        padding: 5px;
    }
    QListWidget::item {
        padding: 6px 10px;
        border-radius: 4px;
        margin: 2px;
        min-height: 24px;
    }
    QListWidget::item:hover {
        background: rgba(0, 220, 255, 30);
    }
    QListWidget::item:selected {
        background: rgba(0, 220, 255, 45);
        border: 1px solid rgba(0, 240, 255, 90);
        padding: 6px 10px;
    }
    QTextEdit, QPlainTextEdit {
        background: rgba(15, 20, 28, 200);
        border: 2px solid rgba(0, 220, 255, 50);
        border-radius: 6px;
        color: #E8E8E8;
        padding: 8px;
        font-size: 13px;
    }
    QTextEdit:focus, QPlainTextEdit:focus {
        border: 2px solid rgba(0, 230, 255, 120);
    }
    QLineEdit {
        background: rgba(20, 28, 38, 200);
        border: 2px solid rgba(0, 220, 255, 60);
        border-radius: 6px;
        color: #E8E8E8;
        padding: 8px;
        font-size: 13px;
    }
    QLineEdit:focus {
        border: 2px solid rgba(0, 230, 255, 150);
    }
    QProgressBar {
        background: rgba(20, 28, 38, 200);
        border: 2px solid rgba(0, 220, 255, 60);
        border-radius: 8px;
        text-align: center;
        color: #E8E8E8;
        height: 30px;
        font-size: 13px;
        font-weight: bold;
    }
    QProgressBar::chunk {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 rgba(0, 220, 255, 200),
            stop:1 rgba(255, 0, 255, 200));
        border-radius: 6px;
    }
    QSpinBox, QDoubleSpinBox {
        background: rgba(20, 28, 38, 200);
        border: 2px solid rgba(0, 220, 255, 60);
        border-radius: 6px;
        color: #E8E8E8;
        padding: 6px;
        font-size: 13px;
    }
    QSpinBox:hover, QDoubleSpinBox:hover {
        border: 2px solid rgba(0, 230, 255, 120);
    }
    QSpinBox::up-button, QSpinBox::down-button,
    QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
        background: rgba(0, 220, 255, 40);
        border-radius: 3px;
        width: 20px;
    }
    QSpinBox::up-button:hover, QSpinBox::down-button:hover,
    QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {
        background: rgba(0, 230, 255, 80);
    }
    QScrollBar:vertical {
        background: rgba(12, 16, 24, 160);
        width: 10px;
        border-radius: 5px;
        margin: 3px;
    }
    QScrollBar::handle:vertical {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 rgba(0, 220, 255, 170),
            stop:1 rgba(80, 140, 255, 170));
        border-radius: 5px;
        min-height: 30px;
    }
    QScrollBar::handle:vertical:hover {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 rgba(0, 240, 255, 220),
            stop:1 rgba(120, 170, 255, 220));
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    QScrollBar:horizontal {
        background: rgba(12, 16, 24, 160);
        height: 10px;
        border-radius: 5px;
        margin: 3px;
    }
    QScrollBar::handle:horizontal {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 rgba(0, 220, 255, 170),
            stop:1 rgba(80, 140, 255, 170));
        border-radius: 5px;
        min-width: 30px;
    }
    QScrollBar::handle:horizontal:hover {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 rgba(0, 240, 255, 220),
            stop:1 rgba(120, 170, 255, 220));
    }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0px;
    }
    QLabel {
        background: transparent;
    }
    QGroupBox {
        background: rgba(15, 20, 28, 150);
        border: 2px solid rgba(0, 220, 255, 50);
        border-radius: 8px;
        margin-top: 12px;
        padding-top: 15px;
        font-size: 14px;
        font-weight: bold;
        color: #00DCFF;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 5px 10px;
        background: rgba(0, 220, 255, 30);
        border-radius: 4px;
        margin-left: 10px;
    }
    QTabWidget::pane {
        background: rgba(15, 20, 28, 220);
        border: 2px solid rgba(0, 220, 255, 50);
        border-radius: 8px;
    }
    QTabBar::tab {
        background: rgba(20, 28, 38, 200);
        border: 2px solid rgba(0, 220, 255, 40);
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        padding: 8px 15px;
        margin-right: 4px;
        color: #AAA;
    }
    QTabBar::tab:hover {
        background: rgba(30, 38, 48, 220);
        border-color: rgba(0, 230, 255, 80);
        color: #DDD;
    }
    QTabBar::tab:selected {
        background: rgba(0, 220, 255, 50);
        border-color: rgba(0, 240, 255, 120);
        color: #00FFFF;
    }
"""
