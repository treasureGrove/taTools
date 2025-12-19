# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                                QLabel, QStackedWidget, QDockWidget, QTabWidget, QScrollArea)
from PySide6.QtCore import Qt
from utils.style_loader import StyleLoader
from ui.widgets.sidebar import Sidebar
from ui.widgets.top_toolbar import TopToolbar
from ui.pages.home_page import HomePage
from ui.pages.tools_page import ToolsPage
from ui.pages.project_page import ProjectPage
from ui.pages.settings_page import SettingsPage

class AboutPage(QWidget):
    """关于页面"""
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        title = QLabel("⚡ Hatsune Miku UI Framework")
        title.setObjectName("aboutTitle")
        title.setAlignment(Qt.AlignCenter)
        
        version = QLabel("Version 2.0.0 - Docking System")
        version.setObjectName("aboutVersion")
        version.setAlignment(Qt.AlignCenter)
        
        desc = QLabel("基于 PySide6 打造的初音未来风格 UI 框架\n\n采用玻璃态设计语言\n赛博朋克青绿色主题\n支持可停靠面板系统")
        desc.setObjectName("aboutDesc")
        desc.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(version)
        layout.addSpacing(20)
        layout.addWidget(desc)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("💎 初音未来工具库 - Miku Tool Library 💎")
        self.setMinimumSize(300,300)  # 设置非常小的最小尺寸
        self.resize(1800, 1000)
        
        # 设置无边框窗口
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        
        self.setDockNestingEnabled(True)
        self.setAnimated(True)
        self.tool_docks = {}
        self.placeholder_dock = None
        self._connected_tabbars = set()
        
        # 设置标签栏位置为顶部，移除底部标签栏
        self.setTabPosition(Qt.AllDockWidgetAreas, QTabWidget.North)
        # 设置文档模式为False，确保始终显示标签栏
        self.setDocumentMode(False)
        
        StyleLoader.load_all_styles(self)
        self.setup_ui()
        
    def setup_ui(self):
        # 创建主容器，用于外边框
        main_container = QWidget()
        main_container.setObjectName("mainContainer")
        self.setCentralWidget(main_container)
        
        # 外容器布局（用于边框）
        container_layout = QVBoxLayout(main_container)
        container_layout.setContentsMargins(2, 2, 2, 2)  # 2px边框间距
        container_layout.setSpacing(0)
        
        # 内容区域
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        container_layout.addWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self.toolbar = TopToolbar()
        self.toolbar.open_tool_requested.connect(self.open_tool_dock)
        self.toolbar.close_current_tool.connect(self.close_current_tool)
        main_layout.addWidget(self.toolbar)
        
        content_layout = QHBoxLayout()
        content_layout.setSpacing(0)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # 主页导航侧边栏
        self.sidebar = Sidebar()
        self.sidebar.page_changed.connect(self.switch_page)
        content_layout.addWidget(self.sidebar)
        
        # 主内容区域（带滚动）
        scroll_area = QScrollArea()
        scroll_area.setObjectName("mainScrollArea")
        scroll_area.setWidgetResizable(True)  # 允许内容随窗口缩放
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        content_widget = QWidget()
        content_widget.setObjectName("contentArea")
        content_inner_layout = QVBoxLayout(content_widget)
        content_inner_layout.setContentsMargins(20, 20, 20, 20)
        content_inner_layout.setSpacing(0)
        
        self.pages = QStackedWidget()
        self.pages.setObjectName("pageStack")
        
        self.home_page = HomePage()
        self.home_page.tool_requested.connect(self.open_tool_dock)
        
        self.pages.addWidget(self.home_page)
        self.pages.addWidget(ToolsPage())
        self.pages.addWidget(ProjectPage())
        self.pages.addWidget(SettingsPage())
        self.pages.addWidget(AboutPage())
        
        content_inner_layout.addWidget(self.pages)
        scroll_area.setWidget(content_widget)
        content_layout.addWidget(scroll_area, 1)
        main_layout.addLayout(content_layout, 1)
        
        # 添加右下角缩放手柄
        from ui.widgets.resize_grip import ResizeGrip
        self.resize_grip = ResizeGrip(self)
        self.resize_grip.raise_()  # 确保在最上层
    
    def get_dock_tabbar(self):
        """获取dock widget的标签栏"""
        # 查找所有QTabBar
        for widget in self.findChildren(QTabWidget.__bases__[0]):  # QTabWidget的基类
            if isinstance(widget, QTabWidget):
                continue
        # 直接查找QTabBar
        from PySide6.QtWidgets import QTabBar
        tabbars = self.findChildren(QTabBar)
        return tabbars[0] if tabbars else None
    
    def switch_page(self, index):
        self.pages.setCurrentIndex(index)
    
    def open_tool_dock(self, tool_id):
        # 如果已存在，直接显示
        if tool_id in self.tool_docks:
            dock = self.tool_docks[tool_id]
            dock.show()
            dock.raise_()
            return
        
        from ui.tools.tool_factory import ToolFactory
        tool_widget = ToolFactory.create_tool(tool_id)
        if not tool_widget:
            return
        
        # 从标题中移除图标emoji
        title = tool_widget.windowTitle()
        if title and len(title) > 0 and ord(title[0]) > 127:
            title = title.split(' ', 1)[-1] if ' ' in title else title[1:].strip()
        
        # 创建dock
        dock = QDockWidget(title, self)
        dock.setObjectName("toolDock")
        dock.setWidget(tool_widget)
        dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        dock.setMinimumSize(600, 500)
        dock.setTitleBarWidget(QWidget())
        dock.setFeatures(
            QDockWidget.DockWidgetMovable |
            QDockWidget.DockWidgetFloatable |
            QDockWidget.DockWidgetClosable
        )
        
        # 保存tool_id到dock，方便后续查找
        dock.setProperty("tool_id", tool_id)
        
        # 添加到字典和主窗口
        self.tool_docks[tool_id] = dock
        self.addDockWidget(Qt.RightDockWidgetArea, dock)
        
        # 标签化处理
        if len(self.tool_docks) == 1:
            # 第一个dock，创建占位dock以显示标签栏
            if self.placeholder_dock is None:
                self.placeholder_dock = QDockWidget("", self)
                self.placeholder_dock.setWidget(QWidget())
                self.placeholder_dock.setTitleBarWidget(QWidget())
                self.placeholder_dock.setFeatures(QDockWidget.NoDockWidgetFeatures)
                self.addDockWidget(Qt.RightDockWidgetArea, self.placeholder_dock)
            self.tabifyDockWidget(self.placeholder_dock, dock)
        else:
            # 多个dock，标签化到第一个
            existing_dock = list(self.tool_docks.values())[0]
            self.tabifyDockWidget(existing_dock, dock)
        
        dock.raise_()
        self.enable_tabbar_close_buttons()
    
    def enable_tabbar_close_buttons(self):
        """为dock widget标签栏启用关闭按钮"""
        from PySide6.QtWidgets import QTabBar
        from PySide6.QtCore import QTimer
        
        def setup():
            for tabbar in self.findChildren(QTabBar):
                if id(tabbar) not in self._connected_tabbars:
                    tabbar.setTabsClosable(True)
                    tabbar.tabCloseRequested.connect(self.close_tab_by_index, Qt.UniqueConnection)
                    self._connected_tabbars.add(id(tabbar))
        
        QTimer.singleShot(100, setup)
    
    def close_tab_by_index(self, index):
        """通过标签索引关闭dock widget"""
        from PySide6.QtWidgets import QTabBar
        
        sender = self.sender()
        if not isinstance(sender, QTabBar):
            return
        
        # 获取标签文本
        tab_text = sender.tabText(index)
        if not tab_text or tab_text.strip() == "":
            return  # 跳过空标签
        
        # 查找并关闭对应的dock
        for tool_id, dock in list(self.tool_docks.items()):
            if dock.windowTitle() == tab_text:
                self.tool_docks.pop(tool_id, None)  # 先从字典移除
                dock.deleteLater()  # 然后删除dock
                return
    
    def close_tool_dock(self, tool_id):
        """关闭工具停靠面板"""
        if tool_id in self.tool_docks:
            dock = self.tool_docks[tool_id]
            dock.close()
    
    def activate_tool_dock(self, tool_id):
        """激活工具停靠面板"""
        if tool_id in self.tool_docks:
            dock = self.tool_docks[tool_id]
            dock.show()
            dock.raise_()
    
    def close_current_tool(self):
        """关闭当前激活的工具"""
        # 找到当前可见且激活的dock widget
        for tool_id, dock in self.tool_docks.items():
            if dock.isVisible() and not dock.isFloating():
                # 关闭当前选中的标签
                dock.close()
                break
    
    def resizeEvent(self, event):
        """窗口大小改变时更新缩放手柄位置"""
        super().resizeEvent(event)
        if hasattr(self, 'resize_grip'):
            self.resize_grip.move(
                self.width() - self.resize_grip.width() - 5,
                self.height() - self.resize_grip.height() - 5
            )
