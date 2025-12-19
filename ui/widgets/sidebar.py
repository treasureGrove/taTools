from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QFrame
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QSize
from PySide6.QtGui import QIcon

class SidebarButton(QPushButton):
    """侧边栏按钮"""
    def __init__(self, text, icon_text, parent=None):
        super().__init__(parent)
        self.setText(f"{icon_text}  {text}")
        self.setObjectName("sidebarButton")
        self.setCheckable(True)
        self.setMinimumHeight(50)
        self.setCursor(Qt.PointingHandCursor)

class Sidebar(QWidget):
    """侧边栏导航"""
    page_changed = Signal(int)
    
    def __init__(self):
        super().__init__()
        self.buttons = []
        self.setup_ui()
        
    def setup_ui(self):
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 20, 10, 20)
        layout.setSpacing(15)
        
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
