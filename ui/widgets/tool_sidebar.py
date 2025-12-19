# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QScrollArea
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap

class ToolTabButton(QFrame):
    """工具标签按钮"""
    clicked = Signal(str)
    close_requested = Signal(str)
    
    def __init__(self, tool_id, title, parent=None):
        super().__init__(parent)
        self.tool_id = tool_id
        self.setObjectName("toolTab")
        self.setCursor(Qt.PointingHandCursor)
        self.setup_ui(title)
        
    def setup_ui(self, title):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(8)
        
        # 工具名称
        name_label = QLabel(title)
        name_label.setObjectName("toolTabName")
        layout.addWidget(name_label, 1)
        
        # 关闭按钮
        close_btn = QPushButton("×")
        close_btn.setObjectName("toolTabClose")
        close_btn.setFixedSize(20, 20)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(lambda: self.close_requested.emit(self.tool_id))
        layout.addWidget(close_btn)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.tool_id)
        super().mousePressEvent(event)

class ToolSidebar(QFrame):
    """工具侧边栏 - 显示已打开的工具标签"""
    tool_closed = Signal(str)
    tool_selected = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.setObjectName("toolSidebar")
        self.setFixedWidth(200)
        self.tool_tabs = {}
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(10)
        
        # 标题
        title = QLabel("🔧 已打开工具")
        title.setObjectName("sidebarTitle")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setObjectName("toolScrollArea")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # 工具标签容器
        self.tab_container = QWidget()
        self.tab_layout = QVBoxLayout(self.tab_container)
        self.tab_layout.setContentsMargins(0, 0, 0, 0)
        self.tab_layout.setSpacing(5)
        self.tab_layout.addStretch()
        
        scroll.setWidget(self.tab_container)
        layout.addWidget(scroll, 1)
        
    def add_tool(self, tool_id, title):
        """添加工具标签"""
        if tool_id in self.tool_tabs:
            return
            
        tab = ToolTabButton(tool_id, title)
        tab.clicked.connect(self.tool_selected.emit)
        tab.close_requested.connect(self.on_close_requested)
        
        # 插入到stretch之前
        self.tab_layout.insertWidget(self.tab_layout.count() - 1, tab)
        self.tool_tabs[tool_id] = tab
        
    def remove_tool(self, tool_id):
        """移除工具标签"""
        if tool_id in self.tool_tabs:
            tab = self.tool_tabs[tool_id]
            self.tab_layout.removeWidget(tab)
            tab.deleteLater()
            del self.tool_tabs[tool_id]
            
    def on_close_requested(self, tool_id):
        """处理关闭请求"""
        self.tool_closed.emit(tool_id)
