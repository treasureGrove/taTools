from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import QPropertyAnimation, QEasingCurve, Property, QRect, Qt
from PySide6.QtGui import QColor

class CustomButton(QPushButton):
    """自定义二次元风格按钮"""
    
    def __init__(self, text, button_type="primary", parent=None):
        super().__init__(text, parent)
        self.button_type = button_type
        self.setObjectName(f"customButton_{button_type}")
        self.setMinimumSize(120, 45)
        self.setCursor(Qt.PointingHandCursor)
        
        # 设置动画
        self.setup_animations()
        
    def setup_animations(self):
        """设置悬浮动画"""
        self.anim = QPropertyAnimation(self, b"geometry")
        self.anim.setDuration(200)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
    
    def enterEvent(self, event):
        """鼠标进入事件"""
        super().enterEvent(event)
        # 可以在这里添加悬浮效果
        
    def leaveEvent(self, event):
        """鼠标离开事件"""
        super().leaveEvent(event)
        # 恢复原始状态
