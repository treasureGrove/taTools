from PySide6.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QLabel, QFrame, 
                                QHBoxLayout, QMainWindow, QToolButton)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QSize
from PySide6.QtGui import QIcon

class SidebarButton(QPushButton):
    """侧边栏按钮"""
    def __init__(self, text, icon_text, parent=None):
        super().__init__(parent)
        self.setText(f"{icon_text}  {text}")
        self.setObjectName("sidebarButton")
        self.setCheckable(True)
        self.setMinimumHeight(52)
        self.setMaximumHeight(60)
        self.setCursor(Qt.PointingHandCursor)

class SidebarPopupWindow(QMainWindow):
    """侧边栏弹出窗口"""
    closed = Signal()
    
    def __init__(self, sidebar_widget, title="侧边栏", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
        self.resize(250, 600)
        
        # 设置中央部件
        self.setCentralWidget(sidebar_widget)
        
    def closeEvent(self, event):
        """窗口关闭时发送信号"""
        self.closed.emit()
        super().closeEvent(event)


class Sidebar(QWidget):
    """侧边栏导航"""
    page_changed = Signal(int)
    
    def __init__(self):
        super().__init__()
        self.buttons = []
        self.popup_window = None
        self.is_popped_out = False
        self.setup_ui()
        
    def setup_ui(self):
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 20)
        layout.setSpacing(15)
        
        # 顶部工具栏（弹出按钮）
        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(0, 0, 0, 10)
        
        toolbar.addStretch()
        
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
                border-radius: 6px;
                font-size: 16px;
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
        toolbar.addWidget(self.popup_btn)
        
        layout.addLayout(toolbar)
        
        # Logo区域
        logo_frame = QFrame()
        logo_frame.setObjectName("logoFrame")
        logo_layout = QVBoxLayout(logo_frame)
        
        logo = QLabel("💎 MIKU")
        logo.setObjectName("logoText")
        logo.setAlignment(Qt.AlignCenter)
        
        subtitle = QLabel("Digital Diva")
        subtitle.setObjectName("logoSubtext")
        subtitle.setAlignment(Qt.AlignCenter)
        
        logo_layout.addWidget(logo)
        logo_layout.addWidget(subtitle)
        
        layout.addWidget(logo_frame)
        layout.addSpacing(20)
        
        # 导航按钮
        nav_items = [
            ("工具库", "🏠"),
            ("工具管理", "🔧"),
            ("项目", "🎵"),
            ("设置", "⚙️"),
            ("关于", "ℹ️")
        ]
        
        for i, (text, icon) in enumerate(nav_items):
            btn = SidebarButton(text, icon)
            btn.clicked.connect(lambda checked, idx=i: self.on_button_clicked(idx))
            self.buttons.append(btn)
            layout.addWidget(btn)
        
        # 默认选中第一个
        self.buttons[0].setChecked(True)
        
        layout.addStretch()
        
        # 底部用户信息
        user_frame = QFrame()
        user_frame.setObjectName("userFrame")
        user_layout = QVBoxLayout(user_frame)
        
        user_name = QLabel("👤 Producer")
        user_name.setObjectName("userName")
        user_status = QLabel("● Online")
        user_status.setObjectName("userStatus")
        
        user_layout.addWidget(user_name)
        user_layout.addWidget(user_status)
        
        layout.addWidget(user_frame)
    
    def on_button_clicked(self, index):
        """按钮点击处理"""
        for i, btn in enumerate(self.buttons):
            btn.setChecked(i == index)
        
        self.page_changed.emit(index)
    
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
        self.popup_window = SidebarPopupWindow(self, "💎 导航栏")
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
        if main_window:
            # 找到原来的位置并插入
            content_layout = self.find_content_layout(main_window)
            if content_layout:
                content_layout.insertWidget(0, self)
        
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
    
    def find_content_layout(self, main_window):
        """在主窗口中找到内容布局"""
        # 查找包含页面堆栈的布局
        from PySide6.QtWidgets import QHBoxLayout
        for child in main_window.findChildren(QHBoxLayout):
            if child.count() >= 2:  # 包含侧边栏和内容区域
                return child
        return None
