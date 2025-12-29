from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QScrollArea, QLineEdit, QComboBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from ui.widgets.tool_card import ToolCategorySection

class HomePage(QWidget):
    """工具库主页"""
    tool_requested = Signal(str)  # 工具ID信号
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # 顶部横幅
        banner = self.create_banner()
        layout.addWidget(banner)
        
        # 搜索和筛选栏
        search_bar = self.create_search_bar()
        layout.addWidget(search_bar)
        
        # 可滚动的工具区域
        scroll = QScrollArea()
        scroll.setObjectName("toolScrollArea")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # 工具容器
        tool_container = QWidget()
        tool_layout = QVBoxLayout(tool_container)
        tool_layout.setContentsMargins(5, 5, 5, 5)
        tool_layout.setSpacing(30)
        
        # 添加各个分类的工具
        tool_layout.addWidget(self.create_ai_tools())
        tool_layout.addWidget(self.create_audio_tools())
        tool_layout.addWidget(self.create_video_tools())
        tool_layout.addWidget(self.create_data_tools())
        tool_layout.addStretch()
        
        scroll.setWidget(tool_container)
        layout.addWidget(scroll, 1)
    
    def create_banner(self):
        """创建顶部横幅"""
        banner = QFrame()
        banner.setObjectName("mikuBanner")
        banner.setFixedHeight(180)
        banner_layout = QVBoxLayout(banner)
        banner_layout.setAlignment(Qt.AlignCenter)
        
        # 标题
        title = QLabel("💎 初音未来工具库 💎")
        title.setObjectName("bannerTitle")
        title.setAlignment(Qt.AlignCenter)
        
        # 副标题
        subtitle = QLabel("Hatsune Miku Tool Library - 让创作更简单")
        subtitle.setObjectName("bannerSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        
        # 版本和统计
        stats = QLabel("📦 11个工具  |  ⭐ 3个已上线  |  🎵 开源免费")
        stats.setObjectName("bannerStats")
        stats.setAlignment(Qt.AlignCenter)
        
        banner_layout.addWidget(title)
        banner_layout.addSpacing(5)
        banner_layout.addWidget(subtitle)
        banner_layout.addSpacing(10)
        banner_layout.addWidget(stats)
        
        return banner
    
    def create_search_bar(self):
        """创建搜索和筛选栏"""
        frame = QFrame()
        frame.setObjectName("searchBarFrame")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 搜索框
        search = QLineEdit()
        search.setObjectName("toolSearchBox")
        search.setPlaceholderText("🔍 搜索工具...")
        search.setMinimumWidth(300)
        layout.addWidget(search)
        
        layout.addStretch()
        
        # 分类筛选
        category = QComboBox()
        category.setObjectName("categoryFilter")
        category.addItems(["全部分类", "音频处理", "图片/视频处理", "数据分析"])
        layout.addWidget(category)
        
        return frame
    
    def create_ai_tools(self):
        """创建AI工具"""
        tools = [
            {
                'id': 'ai_chat',
                'icon': '🤖',
                'name': 'AI对话助手',
                'description': '支持智谱GLM等AI模型，免费智能对话'
            }
        ]
        section = ToolCategorySection("AI工具", tools)
        # 连接工具卡片的点击信号
        for i in range(section.layout().itemAt(1).layout().count()):
            widget = section.layout().itemAt(1).layout().itemAt(i).widget()
            if widget:
                widget.clicked.connect(self.open_tool)
        return section
    
    def create_audio_tools(self):
        """创建音频处理工具"""
        tools = [
            {
                'id': 'audio_converter',
                'icon': '🎵',
                'name': '音频格式转换器',
                'description': '支持多种音频格式互转，保持高音质'
            },
            {
                'id': 'vocal_separator',
                'icon': '🎤',
                'name': '人声分离工具',
                'description': '智能分离人声和伴奏，AI技术加持'
            },
            {
                'id': 'pitch_adjuster',
                'icon': '🎼',
                'name': '音调调整器',
                'description': '调整音频音高，支持变速不变调'
            }
        ]
        section = ToolCategorySection("音频处理", tools)
        # 连接工具卡片的点击信号
        for i in range(section.layout().itemAt(1).layout().count()):
            widget = section.layout().itemAt(1).layout().itemAt(i).widget()
            if widget:
                widget.clicked.connect(self.open_tool)
        return section
    
    def create_video_tools(self):
        """创建视频处理工具"""
        tools = [
            {
                'id': 'image_converter',
                'icon': '🖼️',
                'name': '图片格式转换器',
                'description': '批量转换图片格式，支持拖拽操作'
            },
            {
                'id': 'image_viewer',
                'icon': '📷',
                'name': '图片批量预览器',
                'description': '支持TGA/HDR/EXR等格式，异步加载'
            },
            {
                'id': 'video_cutter',
                'icon': '✂️',
                'name': '视频剪辑工具',
                'description': '快速裁剪视频片段，支持多种格式'
            },
            {
                'id': 'subtitle_generator',
                'icon': '💬',
                'name': '字幕生成器',
                'description': '自动生成字幕，支持多语言识别'
            },
            {
                'id': 'video_merger',
                'icon': '🎬',
                'name': '视频合并器',
                'description': '将多个视频无缝合并为一个'
            }
        ]
        section = ToolCategorySection("图片/视频处理", tools)
        # 连接工具卡片的点击信号
        for i in range(section.layout().itemAt(1).layout().count()):
            widget = section.layout().itemAt(1).layout().itemAt(i).widget()
            if widget:
                widget.clicked.connect(self.open_tool)
        return section
    
    def create_data_tools(self):
        """创建数据分析工具"""
        tools = [
            {
                'id': 'csv_analyzer',
                'icon': '📊',
                'name': 'CSV数据分析',
                'description': '快速分析CSV文件，生成可视化报表'
            },
            {
                'id': 'json_formatter',
                'icon': '📝',
                'name': 'JSON格式化',
                'description': '美化和验证JSON数据格式'
            },
            {
                'id': 'data_cleaner',
                'icon': '🧹',
                'name': '数据清洗工具',
                'description': '批量清理和规范化数据'
            }
        ]
        section = ToolCategorySection("数据分析", tools)
        # 连接工具卡片的点击信号
        for i in range(section.layout().itemAt(1).layout().count()):
            widget = section.layout().itemAt(1).layout().itemAt(i).widget()
            if widget:
                widget.clicked.connect(self.open_tool)
        return section
    
    def open_tool(self, tool_id):
        """打开工具"""
        print(f"打开工具: {tool_id}")
        # 发送信号给主窗口
        self.tool_requested.emit(tool_id)
