# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QToolButton
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

class DockTitleBar(QWidget):
    """自定义 Dock 标题栏，带弹出按钮"""
    close_requested = Signal()
    popup_requested = Signal()
    
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setObjectName("dockTitleBar")
        self.title_text = title
        self.setup_ui()
        
    def setup_ui(self):
        self.setMinimumHeight(48)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(12)
        
        # 标题标签
        self.title_label = QLabel(self.title_text)
        self.title_label.setObjectName("dockTitle")
        font = QFont()
        font.setPointSize(11)
        font.setBold(True)
        self.title_label.setFont(font)
        self.title_label.setStyleSheet("color: #00ffea;")
        layout.addWidget(self.title_label)
        
        layout.addStretch()
        
        # 弹出按钮
        self.popup_btn = QToolButton()
        self.popup_btn.setText("⬈")
        self.popup_btn.setToolTip("弹出到独立窗口")
        self.popup_btn.setMinimumSize(36, 36)
        self.popup_btn.setMaximumSize(44, 44)
        self.popup_btn.setCursor(Qt.PointingHandCursor)
        self.popup_btn.setStyleSheet("""
            QToolButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 255, 234, 0.3),
                    stop:1 rgba(0, 255, 234, 0.15));
                color: #00ffea;
                border: 2px solid rgba(0, 255, 234, 0.5);
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QToolButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 255, 234, 0.5),
                    stop:1 rgba(0, 255, 234, 0.3));
                border-color: #00ffea;
            }
            QToolButton:pressed {
                background-color: rgba(0, 255, 234, 0.4);
            }
        """)
        self.popup_btn.clicked.connect(self.popup_requested.emit)
        layout.addWidget(self.popup_btn)
        
        # 关闭按钮
        close_btn = QToolButton()
        close_btn.setText("✕")
        close_btn.setToolTip("关闭")
        close_btn.setMinimumSize(36, 36)
        close_btn.setMaximumSize(44, 44)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("""
            QToolButton {
                background-color: rgba(255, 70, 70, 0.2);
                color: #ff4646;
                border: 2px solid rgba(255, 70, 70, 0.4);
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QToolButton:hover {
                background-color: rgba(255, 70, 70, 0.4);
                border-color: #ff4646;
            }
            QToolButton:pressed {
                background-color: rgba(255, 70, 70, 0.6);
            }
        """)
        close_btn.clicked.connect(self.close_requested.emit)
        layout.addWidget(close_btn)
        
        # 设置整体样式
        self.setStyleSheet("""
            QWidget#dockTitleBar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(30, 30, 30, 0.95),
                    stop:1 rgba(20, 20, 20, 0.95));
                border-bottom: 2px solid rgba(0, 255, 234, 0.3);
            }
        """)
