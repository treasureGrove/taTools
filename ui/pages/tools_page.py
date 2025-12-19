from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QTableWidget, QTableWidgetItem, QPushButton,
                                QHeaderView)
from PySide6.QtCore import Qt
from ui.widgets.custom_button import CustomButton

class ToolsPage(QWidget):
    """工具管理页面"""
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # 页面标题
        header = self.create_header()
        layout.addWidget(header)
        
        # 工具列表表格
        table = self.create_tools_table()
        layout.addWidget(table, 1)
        
    def create_header(self):
        """创建页面头部"""
        frame = QFrame()
        frame.setObjectName("pageHeader")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_layout = QVBoxLayout()
        title = QLabel("🔧 工具管理")
        title.setObjectName("pageTitle")
        
        subtitle = QLabel("管理和配置所有工具")
        subtitle.setObjectName("pageSubtitle")
        
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        
        layout.addLayout(title_layout)
        layout.addStretch()
        
        # 操作按钮
        add_btn = CustomButton("+ 添加工具", "primary")
        add_btn.setMaximumWidth(150)
        layout.addWidget(add_btn)
        
        return frame
    
    def create_tools_table(self):
        """创建工具列表表格"""
        table = QTableWidget()
        table.setObjectName("toolsTable")
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["工具名称", "分类", "状态", "版本", "操作"])
        
        # 表格数据
        tools_data = [
            ("🎵 音频格式转换器", "音频处理", "✅ 可用", "v1.2.0"),
            ("🎤 人声分离工具", "音频处理", "✅ 可用", "v2.0.1"),
            ("🎼 音调调整器", "音频处理", "🔄 更新中", "v1.5.3"),
            ("✂️ 视频剪辑工具", "视频处理", "✅ 可用", "v3.1.0"),
            ("💬 字幕生成器", "视频处理", "✅ 可用", "v1.8.2"),
            ("🎬 视频合并器", "视频处理", "✅ 可用", "v2.3.0"),
            ("📊 CSV数据分析", "数据分析", "✅ 可用", "v1.0.5"),
            ("📝 JSON格式化", "数据分析", "✅ 可用", "v1.1.0"),
            ("🧹 数据清洗工具", "数据分析", "⚠️ 维护中", "v0.9.8"),
        ]
        
        table.setRowCount(len(tools_data))
        
        for row, (name, category, status, version) in enumerate(tools_data):
            table.setItem(row, 0, QTableWidgetItem(name))
            table.setItem(row, 1, QTableWidgetItem(category))
            table.setItem(row, 2, QTableWidgetItem(status))
            table.setItem(row, 3, QTableWidgetItem(version))
            
            # 操作按钮
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(5, 2, 5, 2)
            action_layout.setSpacing(5)
            
            config_btn = QPushButton("配置")
            config_btn.setObjectName("tableActionButton")
            config_btn.setMaximumWidth(60)
            
            delete_btn = QPushButton("删除")
            delete_btn.setObjectName("tableActionButton")
            delete_btn.setMaximumWidth(60)
            
            action_layout.addWidget(config_btn)
            action_layout.addWidget(delete_btn)
            action_layout.addStretch()
            
            table.setCellWidget(row, 4, action_widget)
        
        # 表格样式设置
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.Fixed)
        table.setColumnWidth(4, 150)
        
        table.verticalHeader().setVisible(False)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        return table
