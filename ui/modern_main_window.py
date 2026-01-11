# -*- coding: utf-8 -*-
"""
现代化主窗口 - 全新设计
支持动画效果、自定义图标、优美的视觉效果
"""
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                                QStackedWidget, QLabel, QFrame, QPushButton, QTabWidget, QTabBar)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QSize, QPoint, QParallelAnimationGroup
from PySide6.QtGui import QIcon, QPainter, QColor, QPen
from utils.style_loader import StyleLoader
from utils.icon_manager import icon_manager


class AnimatedButton(QPushButton):
    """带动画效果的按钮"""
    def __init__(self, text="", icon_path=None, parent=None):
        super().__init__(text, parent)
        self.icon_path = icon_path
        self.hover_scale = 1.0
        self.setCursor(Qt.PointingHandCursor)
        
        # 设置动画
        self.scale_animation = QPropertyAnimation(self, b"hover_scale")
        self.scale_animation.setDuration(200)
        self.scale_animation.setEasingCurve(QEasingCurve.OutCubic)
        
        if icon_path:
            self.setIcon(QIcon(icon_path))
            self.setIconSize(QSize(24, 24))
    
    def enterEvent(self, event):
        """鼠标进入 - 放大效果"""
        self.scale_animation.setStartValue(1.0)
        self.scale_animation.setEndValue(1.08)
        self.scale_animation.start()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开 - 恢复"""
        self.scale_animation.setStartValue(1.08)
        self.scale_animation.setEndValue(1.0)
        self.scale_animation.start()
        super().leaveEvent(event)


class CollapsibleSidebar(QFrame):
    """可折叠侧边栏带动画"""
    tool_clicked = Signal(str)  # 工具ID
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("modernSidebar")
        self.collapsed = False
        self.expanded_width = 200
        self.collapsed_width = 60
        
        self.setFixedWidth(self.expanded_width)
        self.setup_ui()
        
        # 折叠动画
        self.width_animation = QPropertyAnimation(self, b"maximumWidth")
        self.width_animation.setDuration(300)
        self.width_animation.setEasingCurve(QEasingCurve.OutCubic)
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 10)
        layout.setSpacing(5)
        
        # 折叠按钮
        self.toggle_btn = AnimatedButton("☰")
        self.toggle_btn.setObjectName("toggleBtn")
        self.toggle_btn.setFixedHeight(40)
        self.toggle_btn.clicked.connect(self.toggle_collapse)
        layout.addWidget(self.toggle_btn)
        
        layout.addSpacing(10)
        
        # 工具按钮列表
        self.tool_buttons = []
        tools = [
            ("image_converter", "图片转换", "□"),
            ("image_viewer", "图片查看", "▣"),
            ("video_cutter", "视频剪辑", "▶"),
            ("subtitle_generator", "字幕生成", "◆"),
            ("ai_chat", "AI对话", "●"),
            ("rife_model", "帧插值", "◇"),
        ]
        
        for tool_id, name, icon_text in tools:
            btn = SidebarToolButton(tool_id, name, icon_text)
            btn.clicked.connect(lambda checked, tid=tool_id: self.tool_clicked.emit(tid))
            
            # 尝试加载图标
            icon = icon_manager.get_icon(tool_id)
            if not icon.isNull():
                btn.setIcon(icon)
                btn.setIconSize(QSize(24, 24))
            
            self.tool_buttons.append(btn)
            layout.addWidget(btn)
        
        layout.addStretch()
        
        # 设置按钮
        settings_btn = SidebarToolButton("settings", "设置", "⚙")
        settings_btn.clicked.connect(lambda: self.tool_clicked.emit("settings"))
        layout.addWidget(settings_btn)
    
    def toggle_collapse(self):
        """切换折叠状态"""
        if self.collapsed:
            # 展开
            self.width_animation.setStartValue(self.collapsed_width)
            self.width_animation.setEndValue(self.expanded_width)
            self.collapsed = False
            # 显示文字
            for btn in self.tool_buttons:
                btn.show_text()
        else:
            # 折叠
            self.width_animation.setStartValue(self.expanded_width)
            self.width_animation.setEndValue(self.collapsed_width)
            self.collapsed = True
            # 隐藏文字
            for btn in self.tool_buttons:
                btn.hide_text()
        
        self.width_animation.start()


class SidebarToolButton(QPushButton):
    """侧边栏工具按钮"""
    def __init__(self, tool_id, name, icon_text, parent=None):
        super().__init__(parent)
        self.tool_id = tool_id
        self.tool_name = name
        self.icon_text = icon_text
        self.text_visible = True
        
        self.setObjectName("sidebarToolBtn")
        self.setMinimumHeight(50)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        
        # 设置初始文本
        self.update_text()
        
        # 悬浮动画
        self.bg_opacity = 0.0
        self.opacity_animation = QPropertyAnimation(self, b"bg_opacity")
        self.opacity_animation.setDuration(200)
    
    def update_text(self):
        """更新显示文本"""
        if self.text_visible:
            self.setText(f"  {self.icon_text}  {self.tool_name}")
        else:
            self.setText(self.icon_text)
    
    def show_text(self):
        """显示文字"""
        self.text_visible = True
        self.update_text()
    
    def hide_text(self):
        """隐藏文字"""
        self.text_visible = False
        self.update_text()
    
    def enterEvent(self, event):
        """鼠标进入效果"""
        self.opacity_animation.setStartValue(0.0)
        self.opacity_animation.setEndValue(1.0)
        self.opacity_animation.start()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开效果"""
        if not self.isChecked():
            self.opacity_animation.setStartValue(1.0)
            self.opacity_animation.setEndValue(0.0)
            self.opacity_animation.start()
        super().leaveEvent(event)


class ModernTabWidget(QTabWidget):
    """现代化标签页组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("modernTabWidget")
        self.setTabsClosable(True)
        self.setMovable(True)
        self.setDocumentMode(True)
        
        # 自定义标签栏
        tab_bar = ModernTabBar()
        self.setTabBar(tab_bar)
    
    def add_tool_tab(self, widget, title, tool_id):
        """添加工具标签页"""
        index = self.addTab(widget, title)
        self.setCurrentIndex(index)
        
        # 添加关闭动画
        return index


class ModernTabBar(QTabBar):
    """现代化标签栏"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("modernTabBar")
        self.setExpanding(False)
        
    def mousePressEvent(self, event):
        """标签点击动画"""
        super().mousePressEvent(event)


class TopBar(QFrame):
    """顶部栏"""
    minimize_clicked = Signal()
    maximize_clicked = Signal()
    close_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("modernTopBar")
        self.setFixedHeight(50)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 0, 10, 0)
        layout.setSpacing(10)
        
        # Logo和标题
        title = QLabel("Tool Library")
        title.setObjectName("topBarTitle")
        layout.addWidget(title)
        
        layout.addStretch()
        
        # 窗口控制按钮
        self.min_btn = AnimatedButton("−")
        self.min_btn.setObjectName("windowBtn")
        self.min_btn.setFixedSize(40, 40)
        self.min_btn.clicked.connect(self.minimize_clicked)
        
        self.max_btn = AnimatedButton("□")
        self.max_btn.setObjectName("windowBtn")
        self.max_btn.setFixedSize(40, 40)
        self.max_btn.clicked.connect(self.maximize_clicked)
        
        self.close_btn = AnimatedButton("×")
        self.close_btn.setObjectName("closeBtn")
        self.close_btn.setFixedSize(40, 40)
        self.close_btn.clicked.connect(self.close_clicked)
        
        layout.addWidget(self.min_btn)
        layout.addWidget(self.max_btn)
        layout.addWidget(self.close_btn)
    
    def mousePressEvent(self, event):
        """允许拖动窗口"""
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        """拖动窗口"""
        if event.buttons() == Qt.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()


class ModernMainWindow(QMainWindow):
    """现代化主窗口"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TA工具库 - Modern Edition")
        self.setMinimumSize(1200, 700)
        self.resize(1400, 850)
        
        # 无边框窗口
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        
        # 加载样式
        StyleLoader.load_all_styles(self, "sakura")
        
        self.tool_widgets = {}
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        # 主容器
        main_container = QWidget()
        main_container.setObjectName("modernContainer")
        self.setCentralWidget(main_container)
        
        main_layout = QVBoxLayout(main_container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 顶部栏
        self.top_bar = TopBar()
        self.top_bar.minimize_clicked.connect(self.showMinimized)
        self.top_bar.maximize_clicked.connect(self.toggle_maximize)
        self.top_bar.close_clicked.connect(self.close)
        main_layout.addWidget(self.top_bar)
        
        # 内容区域
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # 侧边栏
        self.sidebar = CollapsibleSidebar()
        self.sidebar.tool_clicked.connect(self.open_tool)
        content_layout.addWidget(self.sidebar)
        
        # 主工作区（标签页）
        self.tab_widget = ModernTabWidget()
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        content_layout.addWidget(self.tab_widget, 1)
        
        main_layout.addLayout(content_layout, 1)
        
        # 添加欢迎页
        self.add_welcome_page()
    
    def add_welcome_page(self):
        """添加欢迎页"""
        welcome = QWidget()
        welcome.setObjectName("welcomePage")
        layout = QVBoxLayout(welcome)
        layout.setAlignment(Qt.AlignCenter)
        
        title = QLabel("欢迎使用工具库")
        title.setObjectName("welcomeTitle")
        title.setStyleSheet("""
            #welcomeTitle {
                font-size: 32px;
                font-weight: bold;
                color: #D55FB8;
                margin: 20px;
            }
        """)
        
        subtitle = QLabel("从侧边栏选择工具开始使用")
        subtitle.setObjectName("welcomeSubtitle")
        subtitle.setStyleSheet("""
            #welcomeSubtitle {
                font-size: 16px;
                color: #9B7B9B;
            }
        """)
        
        layout.addWidget(title)
        layout.addWidget(subtitle)
        
        self.tab_widget.addTab(welcome, "欢迎")
    
    def open_tool(self, tool_id):
        """打开工具"""
        if tool_id == "settings":
            # TODO: 打开设置页面
            return
        
        # 检查是否已打开
        if tool_id in self.tool_widgets:
            index = self.tab_widget.indexOf(self.tool_widgets[tool_id])
            self.tab_widget.setCurrentIndex(index)
            return
        
        # 导入并创建工具
        from ui.tools.tool_factory import ToolFactory
        tool_widget = ToolFactory.create_tool(tool_id)
        
        if tool_widget:
            tool_info = ToolFactory.get_tool_info(tool_id)
            title = tool_info.get('name', tool_id)
            
            index = self.tab_widget.add_tool_tab(tool_widget, title, tool_id)
            self.tool_widgets[tool_id] = tool_widget
    
    def close_tab(self, index):
        """关闭标签页"""
        # 不允许关闭欢迎页
        if index == 0:
            return
        
        widget = self.tab_widget.widget(index)
        
        # 从字典中移除
        for tool_id, tool_widget in list(self.tool_widgets.items()):
            if tool_widget == widget:
                del self.tool_widgets[tool_id]
                break
        
        self.tab_widget.removeTab(index)
        widget.deleteLater()
    
    def toggle_maximize(self):
        """切换最大化"""
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
