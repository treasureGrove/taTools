from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QFrame
from PySide6.QtCore import Qt, Signal, QSize, QPoint
from PySide6.QtGui import QIcon
import os

class TopToolbar(QFrame):
    """顶部工具栏"""
    open_tool_requested = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.setObjectName("topToolbar")
        self.setMinimumHeight(55)
        self.setMaximumHeight(65)
        self.drag_pos = QPoint()
        self.setup_ui()
    
    def mousePressEvent(self, event):
        """记录鼠标按下位置，用于拖动窗口"""
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        """拖动窗口"""
        if event.buttons() == Qt.LeftButton and not self.drag_pos.isNull():
            self.window().move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()
        
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 5, 15, 5)
        layout.setSpacing(10)
        
        # Logo
        logo = QLabel("💎")
        logo.setObjectName("toolbarLogo")
        layout.addWidget(logo)
        
        # 标题
        title = QLabel("Miku Tool Library")
        title.setObjectName("toolbarTitle")
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        # 快速工具按钮
        base_path = os.path.join(os.path.dirname(__file__), '..', '..', 'resources', 'images')
        quick_tools = [
            ("🖼️ 图片", "image_converter", "图片格式转换器"),
            ("🎵 音频", "audio_converter", "音频格式转换器"),
            ("✂️ 视频", "video_cutter", "视频剪辑工具"),
        ]
        
        for text, tool_id, tooltip in quick_tools:
            btn = QPushButton(text)
            btn.setObjectName("quickToolButton")
            btn.setToolTip(tooltip)
            btn.setMinimumWidth(90)
            btn.setMinimumHeight(38)
            btn.setMaximumHeight(42)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, tid=tool_id: self.open_tool_requested.emit(tid))
            layout.addWidget(btn)
        
        layout.addStretch()
        
        # 窗口控制按钮
        min_btn = QPushButton("─")
        min_btn.setObjectName("windowControlButton")
        min_btn.setToolTip("最小化")
        min_btn.setMinimumSize(45, 38)
        min_btn.setMaximumSize(50, 42)
        min_btn.setCursor(Qt.PointingHandCursor)
        min_btn.clicked.connect(lambda: self.window().showMinimized())
        layout.addWidget(min_btn)
        
        max_btn = QPushButton("□")
        max_btn.setObjectName("windowControlButton")
        max_btn.setToolTip("最大化/还原")
        max_btn.setMinimumSize(45, 38)
        max_btn.setMaximumSize(50, 42)
        max_btn.setCursor(Qt.PointingHandCursor)
        max_btn.clicked.connect(self.toggle_maximize)
        layout.addWidget(max_btn)
        
        close_btn = QPushButton("✕")
        close_btn.setObjectName("windowCloseButton")
        close_btn.setToolTip("关闭")
        close_btn.setMinimumSize(45, 38)
        close_btn.setMaximumSize(50, 42)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(lambda: self.window().close())
        layout.addWidget(close_btn)
    
    def toggle_maximize(self):
        if self.window().isMaximized():
            self.window().showNormal()
        else:
            self.window().showMaximized()
