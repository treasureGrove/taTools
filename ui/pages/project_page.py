from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QScrollArea, QGridLayout
from PySide6.QtCore import Qt
from ui.widgets.custom_button import CustomButton

class ProjectPage(QWidget):
    """项目管理页面"""
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # 页面标题
        header = QFrame()
        header.setObjectName("pageHeader")
        header_layout = QHBoxLayout(header)
        
        title = QLabel("🎵 我的项目")
        title.setObjectName("pageTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        new_btn = CustomButton("+ 新建项目", "primary")
        new_btn.setMaximumWidth(150)
        header_layout.addWidget(new_btn)
        
        layout.addWidget(header)
        
        # 项目网格
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("transparentScroll")
        
        scroll_widget = QWidget()
        scroll_layout = QGridLayout(scroll_widget)
        scroll_layout.setSpacing(15)
        
        # 示例项目
        projects = [
            ("Project Alpha", "2024-12-15", "进行中"),
            ("Summer Vibes", "2024-12-10", "已完成"),
            ("Night City", "2024-12-05", "进行中"),
            ("Digital Dreams", "2024-11-28", "草稿"),
        ]
        
        for i, (name, date, status) in enumerate(projects):
            card = self.create_project_card(name, date, status)
            scroll_layout.addWidget(card, i // 3, i % 3)
        
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)
    
    def create_project_card(self, name, date, status):
        """创建项目卡片"""
        card = QFrame()
        card.setObjectName("projectCard")
        card_layout = QVBoxLayout(card)
        
        # 项目缩略图区域
        thumbnail = QFrame()
        thumbnail.setObjectName("projectThumbnail")
        thumbnail.setMinimumHeight(120)
        thumbnail_layout = QVBoxLayout(thumbnail)
        
        status_label = QLabel(status)
        status_label.setObjectName("projectStatus")
        status_label.setAlignment(Qt.AlignCenter)
        thumbnail_layout.addStretch()
        thumbnail_layout.addWidget(status_label)
        
        card_layout.addWidget(thumbnail)
        
        # 项目信息
        name_label = QLabel(name)
        name_label.setObjectName("projectName")
        
        date_label = QLabel(f"📅 {date}")
        date_label.setObjectName("projectDate")
        
        card_layout.addWidget(name_label)
        card_layout.addWidget(date_label)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        open_btn = CustomButton("打开", "secondary")
        open_btn.setMaximumHeight(30)
        btn_layout.addWidget(open_btn)
        
        card_layout.addLayout(btn_layout)
        
        return card
