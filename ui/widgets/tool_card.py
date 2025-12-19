from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QPixmap

class ToolCard(QFrame):
    """可扩展的工具卡片组件"""
    clicked = Signal(str)  # 发送工具ID
    
    def __init__(self, tool_id, icon, name, description, category="通用", parent=None):
        super().__init__(parent)
        self.tool_id = tool_id
        self.icon = icon
        self.name = name
        self.description = description
        self.category = category
        self._hover_scale = 1.0
        
        self.setObjectName("toolCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setup_ui()
        
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        
        # 顶部：图标和分类
        top_layout = QHBoxLayout()
        
        # 图标
        icon_label = QLabel(self.icon)
        icon_label.setObjectName("toolCardIcon")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setFixedSize(50, 50)
        
        top_layout.addWidget(icon_label)
        top_layout.addStretch()
        
        # 分类标签
        category_label = QLabel(self.category)
        category_label.setObjectName("toolCardCategory")
        category_label.setAlignment(Qt.AlignCenter)
        
        top_layout.addWidget(category_label)
        
        layout.addLayout(top_layout)
        layout.addSpacing(5)
        
        # 工具名称
        name_label = QLabel(self.name)
        name_label.setObjectName("toolCardName")
        name_label.setWordWrap(True)
        layout.addWidget(name_label)
        
        # 描述
        desc_label = QLabel(self.description)
        desc_label.setObjectName("toolCardDesc")
        desc_label.setWordWrap(True)
        desc_label.setAlignment(Qt.AlignTop)
        layout.addWidget(desc_label, 1)
        
        # 底部：启动按钮
        launch_btn = QPushButton("启动工具 ▶")
        launch_btn.setObjectName("toolCardButton")
        launch_btn.setCursor(Qt.PointingHandCursor)
        launch_btn.clicked.connect(lambda: self.clicked.emit(self.tool_id))
        layout.addWidget(launch_btn)
        
        # 设置固定高度
        self.setFixedHeight(240)
        self.setMinimumWidth(260)
        
    def enterEvent(self, event):
        """鼠标进入事件"""
        self.setObjectName("toolCardHover")
        self.style().unpolish(self)
        self.style().polish(self)
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        """鼠标离开事件"""
        self.setObjectName("toolCard")
        self.style().unpolish(self)
        self.style().polish(self)
        super().leaveEvent(event)


class ToolCategorySection(QFrame):
    """工具分类区域"""
    def __init__(self, category_name, tools, parent=None):
        super().__init__(parent)
        self.category_name = category_name
        self.tools = tools
        self.setup_ui()
        
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 20)
        layout.setSpacing(15)
        
        # 分类标题
        title = QLabel(f"⚡ {self.category_name}")
        title.setObjectName("categoryTitle")
        layout.addWidget(title)
        
        # 工具卡片网格
        from PySide6.QtWidgets import QGridLayout
        grid = QGridLayout()
        grid.setSpacing(15)
        
        for i, tool_data in enumerate(self.tools):
            card = ToolCard(
                tool_id=tool_data.get('id', ''),
                icon=tool_data.get('icon', '🔧'),
                name=tool_data.get('name', '未命名工具'),
                description=tool_data.get('description', '暂无描述'),
                category=self.category_name
            )
            card.clicked.connect(self.on_tool_clicked)
            grid.addWidget(card, i // 3, i % 3)
        
        layout.addLayout(grid)
        
    def on_tool_clicked(self, tool_id):
        """工具点击处理"""
        print(f"工具被点击: {tool_id}")
        # 这里可以添加工具启动逻辑
        # 发送信号到父组件处理
