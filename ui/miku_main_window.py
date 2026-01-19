# -*- coding: utf-8 -*-
"""
Miku Creative Toolbox - 赛博朋克风格主窗口
"""
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                                QLabel, QFrame, QPushButton, QGraphicsDropShadowEffect,
                                QStackedWidget)
from PySide6.QtCore import (Qt, Signal, QPropertyAnimation, QEasingCurve, 
                             QTimer, QSize, Property)
from PySide6.QtGui import (QPainter, QColor, QPen, QLinearGradient, QRadialGradient,
                           QPainterPath, QBrush, QFont, QPixmap)
import random
import math


class CornerDecoration(QWidget):
    """角标装饰组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setStyleSheet("background: transparent;")
    
    def paintEvent(self, event):
        """绘制4个角的装饰线"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 外层亮线 - 更粗更亮
        pen = QPen(QColor(0, 255, 255, 255), 4)
        painter.setPen(pen)
        
        corner_len = 30
        margin = 8
        
        # 左上角
        painter.drawLine(margin, margin, margin + corner_len, margin)
        painter.drawLine(margin, margin, margin, margin + corner_len)
        
        # 右上角
        painter.drawLine(self.width() - margin - corner_len, margin, self.width() - margin, margin)
        painter.drawLine(self.width() - margin, margin, self.width() - margin, margin + corner_len)
        
        # 左下角
        painter.drawLine(margin, self.height() - margin, margin + corner_len, self.height() - margin)
        painter.drawLine(margin, self.height() - margin - corner_len, margin, self.height() - margin)
        
        # 右下角
        painter.drawLine(self.width() - margin - corner_len, self.height() - margin, 
                        self.width() - margin, self.height() - margin)
        painter.drawLine(self.width() - margin, self.height() - margin - corner_len, 
                        self.width() - margin, self.height() - margin)
        
        # 内层发光
        pen = QPen(QColor(100, 200, 255, 120), 1)
        painter.setPen(pen)
        margin2 = margin + 2
        corner_len2 = corner_len - 4
        
        # 左上角内层
        painter.drawLine(margin2, margin2, margin2 + corner_len2, margin2)
        painter.drawLine(margin2, margin2, margin2, margin2 + corner_len2)


class NeonToolCard(QFrame):
    """霓虹灯工具卡片"""
    clicked = Signal(str)
    
    def __init__(self, tool_id, title, icon_text, color="#00FFFF", has_neon=True, parent=None):
        super().__init__(parent)
        self.tool_id = tool_id
        self.title_text = title
        self.icon_text = icon_text
        self.neon_color = QColor(color)
        self.has_neon = has_neon
        self.is_active = False
        self._glow_intensity = 0.0
        
        self.setObjectName("neonToolCard")
        self.setFixedHeight(70)
        self.setCursor(Qt.PointingHandCursor)
        self.setup_ui()
        if has_neon:
            self.setup_effects()
        
    def setup_ui(self):
        """设置UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)
        
        # 图标
        icon_label = QLabel(self.icon_text)
        icon_label.setObjectName("neonIcon")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setFixedSize(40, 40)
        
        color_str = "#666" if not self.has_neon else self.neon_color.name()
        icon_label.setStyleSheet(f"""
            #neonIcon {{
                font-size: 28px;
                color: {color_str};
            }}
        """)
        
        # 标题
        title = QLabel(self.title_text.upper())
        title.setObjectName("neonTitle")
        title.setStyleSheet(f"""
            #neonTitle {{
                font-size: 14px;
                font-weight: bold;
                color: {color_str};
                letter-spacing: 2px;
            }}
        """)
        
        layout.addWidget(icon_label)
        layout.addWidget(title, 1)
        
        # 状态指示器
        if self.has_neon:
            self.indicator = QLabel("●")
            self.indicator.setStyleSheet(f"""
                color: {self.neon_color.name()};
                font-size: 12px;
            """)
            self.indicator.hide()
            layout.addWidget(self.indicator)
        
    def setup_effects(self):
        """设置发光效果"""
        if not self.has_neon:
            return
            
        self.glow = QGraphicsDropShadowEffect()
        self.glow.setBlurRadius(0)
        self.glow.setColor(self.neon_color)
        self.glow.setOffset(0, 0)
        self.setGraphicsEffect(self.glow)
        
        # 发光动画
        self.glow_anim = QPropertyAnimation(self, b"glow_intensity")
        self.glow_anim.setDuration(200)
        self.glow_anim.setEasingCurve(QEasingCurve.OutCubic)
    
    def get_glow_intensity(self):
        return self._glow_intensity
    
    def set_glow_intensity(self, value):
        self._glow_intensity = value
        if self.has_neon:
            self.glow.setBlurRadius(value * 20)
            color = self.neon_color
            color.setAlpha(int(150 + value * 105))
            self.glow.setColor(color)
        self.update()
    
    glow_intensity = Property(float, get_glow_intensity, set_glow_intensity)
    
    def set_active(self, active):
        """设置激活状态"""
        self.is_active = active
        if self.has_neon:
            if active:
                self.indicator.show()
                self.glow_anim.setEndValue(1.0)
            else:
                self.indicator.hide()
                self.glow_anim.setEndValue(0.0)
            self.glow_anim.start()
        self.update()
    
    def enterEvent(self, event):
        """鼠标悬停"""
        if not self.is_active and self.has_neon:
            self.glow_anim.setStartValue(self._glow_intensity)
            self.glow_anim.setEndValue(0.8)
            self.glow_anim.start()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开"""
        if not self.is_active and self.has_neon:
            self.glow_anim.setStartValue(self._glow_intensity)
            self.glow_anim.setEndValue(0.0)
            self.glow_anim.start()
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        """点击"""
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.tool_id)
        super().mousePressEvent(event)
    
    def paintEvent(self, event):
        """自定义绘制"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 背景
        path = QPainterPath()
        path.addRoundedRect(self.rect(), 6, 6)
        
        if not self.has_neon:
            # PROJECTS卡片：深色无光效
            painter.fillPath(path, QColor(30, 35, 45, 200))
            painter.setPen(QPen(QColor(50, 60, 75), 1))
            painter.drawPath(path)
            return
        
        if self.is_active:
            # 激活状态：深黑背景 + 超亮霓虹边框
            painter.fillPath(path, QColor(18, 24, 32, 250))
            
            # 外层霓虹边框（超粗超亮）
            color = self.neon_color
            painter.setPen(QPen(color, 5))
            painter.drawPath(path)
            
            # 内层高光边框
            inner_path = QPainterPath()
            inner_path.addRoundedRect(self.rect().adjusted(4, 4, -4, -4), 4, 4)
            color.setAlpha(100)
            painter.setPen(QPen(color, 2))
            painter.drawPath(inner_path)
            
            # 内部发光填充
            glow_color = self.neon_color
            glow_color.setAlpha(25)
            painter.fillPath(inner_path, glow_color)
        else:
            # 非激活：深黑背景 + 暗边框
            painter.fillPath(path, QColor(18, 24, 32, 220))
            color = self.neon_color
            alpha = 100 + int(self._glow_intensity * 155)
            color.setAlpha(alpha)
            width = 3 if self._glow_intensity > 0 else 2.5
            painter.setPen(QPen(color, width))
            painter.drawPath(path)


class WorkspaceArea(QFrame):
    """中心工作区域"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("workspaceArea")
        self.setStyleSheet("""
            #workspaceArea {
                background-color: rgba(18, 22, 28, 255);
            }
        """)
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 工具内容区域
        self.tool_stack = QStackedWidget()
        self.tool_stack.setObjectName("toolStack")
        
        # 欢迎页面
        welcome = QWidget()
        welcome_layout = QVBoxLayout(welcome)
        welcome_layout.setAlignment(Qt.AlignCenter)
        
        welcome_label = QLabel("选择左侧工具开始")
        welcome_label.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: #00D4DD;
            letter-spacing: 4px;
        """)
        welcome_label.setAlignment(Qt.AlignCenter)
        
        subtitle = QLabel("MIKU'S CREATIVE TOOLBOX V.39")
        subtitle.setStyleSheet("""
            font-size: 13px;
            color: #AAA;
            letter-spacing: 2px;
            margin-top: 10px;
        """)
        subtitle.setAlignment(Qt.AlignCenter)
        
        welcome_layout.addWidget(welcome_label)
        welcome_layout.addWidget(subtitle)
        
        self.tool_stack.addWidget(welcome)
        layout.addWidget(self.tool_stack)


class SidePanel(QFrame):
    """右侧面板"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidePanel")
        self.setFixedWidth(320)
        self.setStyleSheet("""
            #sidePanel {
                background-color: rgba(12, 16, 22, 255);
                border-left: 1px solid rgba(0, 230, 255, 30);
            }
        """)
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # 导出标题
        export_title = QLabel("EXPORT")
        export_title.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #FF00FF;
            letter-spacing: 3px;
            padding: 10px;
        """)
        
        # 导出按钮
        export_btn = QPushButton("EXPORT")
        export_btn.setObjectName("exportButton")
        export_btn.setFixedHeight(50)
        export_btn.setCursor(Qt.PointingHandCursor)
        
        # 预览标题
        preview_title = QLabel("LIVE PREVIEW")
        preview_title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #00FFFF;
            letter-spacing: 2px;
            padding: 10px;
            margin-top: 20px;
        """)
        
        # 预览区域
        preview_area = QFrame()
        preview_area.setObjectName("previewArea")
        preview_area.setMinimumHeight(300)
        preview_layout = QVBoxLayout(preview_area)
        preview_layout.setAlignment(Qt.AlignCenter)
        
        preview_label = QLabel("预览区域")
        preview_label.setStyleSheet("color: #555; font-size: 12px;")
        preview_label.setAlignment(Qt.AlignCenter)
        preview_layout.addWidget(preview_label)
        
        layout.addWidget(export_title)
        layout.addWidget(export_btn)
        layout.addWidget(preview_title)
        layout.addWidget(preview_area, 1)
        layout.addStretch()


class MikuMainWindow(QMainWindow):
    """Miku创意工具箱主窗口"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MIKU'S CREATIVE TOOLBOX V.39")
        self.setMinimumSize(1400, 900)
        self.resize(1600, 1000)
        
        # 无边框窗口
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        
        # 设置主窗口背景色为深黑
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0A0E14;
            }
            #mikuContainer {
                background-color: #0A0E14;
            }
        """)
        
        self.active_tool = None
        self.tool_cards = {}
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        # 主容器
        central = QWidget()
        central.setObjectName("mikuContainer")
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 顶部栏
        top_bar = self.create_top_bar()
        main_layout.addWidget(top_bar)
        
        # 内容区域
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # 左侧工具栏
        left_panel = self.create_left_panel()
        content_layout.addWidget(left_panel)
        
        # 中心工作区
        self.workspace = WorkspaceArea()
        content_layout.addWidget(self.workspace, 1)
        
        content_widget = QWidget()
        content_widget.setLayout(content_layout)
        main_layout.addWidget(content_widget, 1)
    
    def create_top_bar(self):
        """创建顶部栏"""
        bar = QFrame()
        bar.setObjectName("mikuTopBar")
        bar.setFixedHeight(70)
        bar.setStyleSheet("""
            #mikuTopBar {
                background-color: rgba(12, 16, 22, 255);
                border-bottom: 1px solid rgba(0, 230, 255, 40);
            }
        """)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(30, 0, 20, 0)
        
        # 标题
        title = QLabel("MIKU'S CREATIVE TOOLBOX")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #00FFFF;
            letter-spacing: 4px;
        """)
        
        # 版本号
        version = QLabel("V.39")
        version.setStyleSheet("""
            font-size: 16px;
            color: #00FFFF;
            margin-left: 15px;
            letter-spacing: 2px;
        """)
        
        layout.addWidget(title)
        layout.addWidget(version)
        layout.addStretch()
        
        # 窗口控制按钮
        for text, slot in [("−", self.showMinimized), 
                           ("□", self.toggle_maximize), 
                           ("×", self.close)]:
            btn = QPushButton(text)
            btn.setFixedSize(40, 40)
            btn.setObjectName("windowButton")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(slot)
            layout.addWidget(btn)
        
        return bar
    
    def create_left_panel(self):
        """创建左侧工具面板"""
        panel = QFrame()
        panel.setObjectName("leftPanel")
        panel.setFixedWidth(340)
        panel.setStyleSheet("""
            #leftPanel {
                background-color: rgba(12, 16, 22, 255);
                border-right: 1px solid rgba(0, 230, 255, 30);
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 15, 15, 20)
        layout.setSpacing(12)
        
        # Miku头像区域（带角标装饰和发光效果）
        avatar_frame = QFrame()
        avatar_frame.setObjectName("mikuAvatar")
        avatar_frame.setFixedHeight(240)
        
        # 添加发光效果
        avatar_glow = QGraphicsDropShadowEffect()
        avatar_glow.setBlurRadius(30)
        avatar_glow.setColor(QColor(0, 220, 255, 150))
        avatar_glow.setOffset(0, 0)
        avatar_frame.setGraphicsEffect(avatar_glow)
        
        avatar_frame.setStyleSheet("""
            #mikuAvatar {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(0, 200, 240, 40),
                    stop:0.5 rgba(0, 180, 220, 35),
                    stop:1 rgba(0, 140, 180, 30));
                border: 3px solid rgba(0, 255, 255, 150);
                border-radius: 10px;
            }
        """)
        
        avatar_layout = QVBoxLayout(avatar_frame)
        avatar_layout.setContentsMargins(0, 0, 0, 0)
        
        # Miku图片/占位符 - 使用更炫酷的设计
        miku_container = QLabel()
        miku_container.setStyleSheet("""
            font-size: 64px;
            font-weight: bold;
            color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(150, 255, 255, 255),
                stop:0.5 rgba(0, 255, 255, 240),
                stop:1 rgba(0, 200, 255, 200));
            letter-spacing: 10px;
            background: transparent;
        """)
        miku_container.setText("MIKU\n初音ミク")
        miku_container.setAlignment(Qt.AlignCenter)
        avatar_layout.addWidget(miku_container)
        
        # 添加角标装饰（在最上层）
        corner_widget = CornerDecoration(avatar_frame)
        corner_widget.setGeometry(0, 0, avatar_frame.width(), avatar_frame.height())
        corner_widget.raise_()
        
        layout.addWidget(avatar_frame)
        layout.addSpacing(15)
        
        # 工具列表 - 显示所有可用工具
        tools = [
            # 已实现的工具
            ("image_converter", "IMAGE CONVERTER", "🖼", "#00D4FF", True),
            ("image_viewer", "IMAGE VIEWER", "📷", "#FF00FF", True),
            ("video_cutter", "VIDEO CUTTER", "✂", "#00D4FF", True),
            ("subtitle_generator", "SUBTITLE GEN", "💬", "#FF00FF", True),
            ("ai_chat", "AI CHAT", "🤖", "#00D4FF", True),
            ("uasset_reader", "UE5 ASSET READER", "🎮", "#FF00FF", True),
        ]
        
        for tool_id, title, icon, color, has_neon in tools:
            card = NeonToolCard(tool_id, title, icon, color, has_neon)
            card.clicked.connect(self.on_tool_clicked)
            self.tool_cards[tool_id] = card
            layout.addWidget(card)
        
        layout.addStretch()
        
        # 设置按钮
        settings_card = NeonToolCard("settings", "SETTINGS", "⚙", "#8888FF", True)
        settings_card.clicked.connect(self.on_tool_clicked)
        self.tool_cards["settings"] = settings_card
        layout.addWidget(settings_card)
        
        return panel
    
    def on_tool_clicked(self, tool_id):
        """工具点击事件"""
        # 取消之前的激活状态
        if self.active_tool:
            self.tool_cards[self.active_tool].set_active(False)
        
        # 激活新工具
        self.active_tool = tool_id
        self.tool_cards[tool_id].set_active(True)
        
        print(f"打开工具: {tool_id}")
        
        # TODO: 加载工具内容
        from ui.tools.tool_factory import ToolFactory
        tool_widget = ToolFactory.create_tool(tool_id)
        if tool_widget:
            # 清空现有内容
            while self.workspace.tool_stack.count() > 1:
                widget = self.workspace.tool_stack.widget(1)
                self.workspace.tool_stack.removeWidget(widget)
                widget.deleteLater()
            
            # 添加新工具
            self.workspace.tool_stack.addWidget(tool_widget)
            self.workspace.tool_stack.setCurrentIndex(1)
    
    def toggle_maximize(self):
        """切换最大化"""
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
    
    def mousePressEvent(self, event):
        """允许拖动"""
        if event.button() == Qt.LeftButton and event.pos().y() < 70:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        """拖动窗口"""
        if event.buttons() == Qt.LeftButton and hasattr(self, 'drag_pos'):
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()
