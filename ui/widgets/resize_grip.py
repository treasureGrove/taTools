# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QPainter, QColor, QPen

class ResizeGrip(QWidget):
    """右下角缩放手柄"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(20, 20)
        self.setCursor(Qt.SizeFDiagCursor)
        self.drag_pos = QPoint()
        self.dragging = False
        
    def paintEvent(self, event):
        """绘制缩放手柄"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制三条对角线
        pen = QPen(QColor(0, 230, 230, 180), 2)
        painter.setPen(pen)
        
        for i in range(3):
            offset = i * 5
            painter.drawLine(self.width() - 3 - offset, self.height() - 3,
                           self.width() - 3, self.height() - 3 - offset)
    
    def mousePressEvent(self, event):
        """记录鼠标按下位置"""
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()
    
    def mouseMoveEvent(self, event):
        """拖动时调整窗口大小"""
        if self.dragging and event.buttons() == Qt.LeftButton:
            delta = event.globalPosition().toPoint() - self.drag_pos
            window = self.window()
            
            # 计算新的窗口大小（不限制最小尺寸）
            new_width = window.width() + delta.x()
            new_height = window.height() + delta.y()
            
            # 允许任意缩小
            if new_width > 0 and new_height > 0:
                window.resize(new_width, new_height)
                self.drag_pos = event.globalPosition().toPoint()
            
            event.accept()
    
    def mouseReleaseEvent(self, event):
        """释放鼠标"""
        if event.button() == Qt.LeftButton:
            self.dragging = False
            event.accept()
