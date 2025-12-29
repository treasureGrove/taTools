# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                                QLabel, QStackedWidget, QDockWidget, QTabWidget, QScrollArea)
from PySide6.QtCore import Qt
from utils.style_loader import StyleLoader
from ui.widgets.sidebar import Sidebar
from ui.widgets.top_toolbar import TopToolbar
from ui.widgets.dock_title_bar import DockTitleBar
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
        self.setMinimumSize(1000, 600)  # 设置合理的最小尺寸
        self.resize(1400, 850)
        
        # 设置无边框窗口
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        
        self.setDockNestingEnabled(True)
        self.setAnimated(True)
        self.tool_docks = {}
        self.popup_windows = {}  # 存储弹出的窗口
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
        
        # 创建 dock（先不设置自定义标题栏，因为标签化后标题栏会被隐藏）
        dock = QDockWidget(title, self)
        dock.setObjectName("toolDock")
        
        # 创建一个容器，包含自定义标题栏和工具部件
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        
        # 添加自定义标题栏
        title_bar = DockTitleBar(title)
        title_bar.close_requested.connect(lambda: self.close_tool_dock(tool_id))
        title_bar.popup_requested.connect(lambda: self.popup_tool_dock(tool_id))
        container_layout.addWidget(title_bar)
        
        # 添加工具部件
        container_layout.addWidget(tool_widget)
        
        dock.setWidget(container)
        dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        dock.setMinimumSize(600, 500)
        dock.setTitleBarWidget(QWidget())  # 隐藏系统标题栏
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
            self.tool_docks.pop(tool_id, None)
            dock.deleteLater()
        
        # 如果有弹出窗口也关闭
        if tool_id in self.popup_windows:
            window = self.popup_windows.pop(tool_id)
            window.close()
    
    def activate_tool_dock(self, tool_id):
        """激活工具停靠面板"""
        if tool_id in self.tool_docks:
            dock = self.tool_docks[tool_id]
            dock.show()
            dock.raise_()
    
    def popup_tool_dock(self, tool_id):
        """将工具弹出为独立窗口"""
        if tool_id not in self.tool_docks:
            return
        
        # 如果已经弹出，直接显示
        if tool_id in self.popup_windows:
            self.popup_windows[tool_id].show()
            self.popup_windows[tool_id].raise_()
            return
        
        dock = self.tool_docks[tool_id]
        container = dock.widget()
        title = dock.windowTitle()
        
        # 从容器中获取工具部件（跳过标题栏）
        layout = container.layout()
        tool_widget = layout.itemAt(1).widget() if layout and layout.count() > 1 else None
        
        if not tool_widget:
            return
        
        # 从容器中移除工具部件
        layout.removeWidget(tool_widget)
        
        # 创建独立窗口
        popup_window = QMainWindow(self)
        popup_window.setWindowTitle(f"🔧 {title}")
        popup_window.setWindowFlags(Qt.Window)
        popup_window.resize(800, 600)
        popup_window.setCentralWidget(tool_widget)
        
        # 保存弹出窗口和原始容器
        self.popup_windows[tool_id] = {
            'window': popup_window,
            'container': container,
            'tool_widget': tool_widget
        }
        
        # 隐藏 dock（但不删除）
        dock.hide()
        
        # 窗口关闭时恢复
        popup_window.closeEvent = lambda event: self.restore_tool_from_popup(tool_id, event)
        
        popup_window.show()
    
    def restore_tool_from_popup(self, tool_id, event):
        """从弹出窗口恢复工具到 dock"""
        if tool_id not in self.popup_windows:
            event.accept()
            return
        
        popup_data = self.popup_windows.pop(tool_id)
        popup_window = popup_data['window']
        container = popup_data['container']
        tool_widget = popup_data['tool_widget']
        
        # 从弹出窗口取回工具部件
        popup_window.setCentralWidget(None)
        
        # 恢复到容器中
        layout = container.layout()
        if layout:
            layout.addWidget(tool_widget)
        
        # 显示 dock
        if tool_id in self.tool_docks:
            dock = self.tool_docks[tool_id]
            dock.show()
            dock.raise_()
        
        event.accept()
    
    def resizeEvent(self, event):
        """窗口大小改变时更新缩放手柄位置"""
        super().resizeEvent(event)
        if hasattr(self, 'resize_grip'):
            self.resize_grip.move(
                self.width() - self.resize_grip.width() - 5,
                self.height() - self.resize_grip.height() - 5
            )
