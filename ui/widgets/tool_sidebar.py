# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                                QFrame, QScrollArea, QMainWindow, QToolButton)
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

class ToolSidebarPopupWindow(QMainWindow):
    """工具侧边栏弹出窗口"""
    closed = Signal()
    
    def __init__(self, sidebar_widget, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔧 已打开工具")
        self.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
        self.resize(220, 500)
        
        # 设置中央部件
        self.setCentralWidget(sidebar_widget)
        
    def closeEvent(self, event):
        """窗口关闭时发送信号"""
        self.closed.emit()
        super().closeEvent(event)


class ToolSidebar(QFrame):
    """工具侧边栏 - 显示已打开的工具标签"""
    tool_closed = Signal(str)
    tool_selected = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.setObjectName("toolSidebar")
        self.setFixedWidth(200)
        self.tool_tabs = {}
        self.popup_window = None
        self.is_popped_out = False
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 10)
        layout.setSpacing(10)
        
        # 顶部工具栏
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 5, 0, 5)
        
        # 标题
        title = QLabel("🔧 已打开工具")
        title.setObjectName("sidebarTitle")
        header_layout.addWidget(title, 1)
        
        # 弹出按钮
        self.popup_btn = QToolButton()
        self.popup_btn.setText("⬈")
        self.popup_btn.setToolTip("弹出到独立窗口")
        self.popup_btn.setMinimumSize(32, 32)
        self.popup_btn.setMaximumSize(40, 40)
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
                border-width: 2px;
            }
            QToolButton:pressed {
                background-color: rgba(0, 255, 234, 0.4);
                border-color: #00ffea;
            }
        """)
        self.popup_btn.clicked.connect(self.toggle_popup)
        header_layout.addWidget(self.popup_btn)
        
        layout.addLayout(header_layout)
        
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
    
    def toggle_popup(self):
        """切换弹出/恢复状态"""
        if self.is_popped_out:
            self.restore_to_main()
        else:
            self.popup_to_window()
    
    def popup_to_window(self):
        """弹出到独立窗口"""
        if self.is_popped_out:
            return
        
        # 从父窗口移除
        parent = self.parent()
        if parent:
            parent_layout = parent.layout()
            if parent_layout:
                parent_layout.removeWidget(self)
        
        # 创建弹出窗口
        self.popup_window = ToolSidebarPopupWindow(self)
        self.popup_window.closed.connect(self.on_popup_closed)
        self.popup_window.show()
        
        self.is_popped_out = True
        self.popup_btn.setText("⬋")
        self.popup_btn.setToolTip("恢复到主窗口")
    
    def restore_to_main(self):
        """恢复到主窗口"""
        if not self.is_popped_out:
            return
        
        # 关闭弹出窗口
        if self.popup_window:
            self.popup_window.closed.disconnect(self.on_popup_closed)
            self.popup_window.close()
            self.popup_window = None
        
        # 恢复到主窗口
        main_window = self.get_main_window()
        if main_window and hasattr(main_window, 'tool_sidebar_container'):
            container = main_window.tool_sidebar_container
            if container:
                layout = container.layout()
                if layout:
                    layout.addWidget(self)
        
        self.is_popped_out = False
        self.popup_btn.setText("⬈")
        self.popup_btn.setToolTip("弹出到独立窗口")
        self.show()
    
    def on_popup_closed(self):
        """弹出窗口被关闭"""
        self.restore_to_main()
    
    def get_main_window(self):
        """获取主窗口"""
        widget = self
        while widget:
            if hasattr(widget, 'tool_docks'):  # MainWindow 的特征
                return widget
            widget = widget.parent() if hasattr(widget, 'parent') else None
        return None
