from PySide6.QtWidgets import QSlider
from PySide6.QtCore import Qt

class CustomSlider(QSlider):
    """自定义二次元风格滑条"""
    
    def __init__(self, parent=None):
        super().__init__(Qt.Horizontal, parent)
        self.setObjectName("customSlider")
        self.setMinimum(0)
        self.setMaximum(100)
        self.setValue(50)
        self.setMinimumHeight(30)
        
        # 连接值变化信号
        self.valueChanged.connect(self.on_value_changed)
    
    def on_value_changed(self, value):
        """值变化时的回调"""
        self.setToolTip(f"当前值: {value}")
