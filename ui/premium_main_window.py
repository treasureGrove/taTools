# -*- coding: utf-8 -*-
"""
高级3D UI主窗口 - Premium Edition
包含3D效果、粒子动画、玻璃态等高级视觉效果
"""
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                                QLabel, QFrame, QPushButton, QGraphicsDropShadowEffect,
                                QGridLayout, QScrollArea, QGraphicsOpacityEffect)
from PySide6.QtCore import (Qt, Signal, QPropertyAnimation, QEasingCurve, 
                             QParallelAnimationGroup, QSequentialAnimationGroup,
                             QTimer, QPointF, QRectF, QSize, Property, QRect)
from PySide6.QtGui import (QPainter, QColor, QPen, QLinearGradient, QRadialGradient,
                           QPainterPath, QBrush, QFont, QPalette, QTransform)
import random
import math


class Particle:
    """粒子类 - 用于背景动画"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-0.5, 0.5)
        self.vy = random.uniform(-0.5, 0.5)
        self.size = random.uniform(2, 5)
        self.opacity = random.uniform(0.3, 0.8)
        self.color = QColor(255, 140 + random.randint(-20, 20), 
                           210 + random.randint(-20, 20), 
                           int(255 * self.opacity))
    
    def update(self, width, height):
        """更新粒子位置"""
        self.x += self.vx
        self.y += self.vy
        
        # 边界检查
        if self.x < 0 or self.x > width:
            self.vx *= -1
        if self.y < 0 or self.y > height:
            self.vy *= -1


class ParticleBackground(QWidget):
    """粒子背景组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.particles = []
        self.init_particles()
        
        # 动画定时器
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_particles)
        self.timer.start(30)  # 33 FPS
        
        self.setAutoFillBackground(True)
    
    def init_particles(self):
        """初始化粒子"""
        for _ in range(50):
            x = random.uniform(0, self.width())
            y = random.uniform(0, self.height())
            self.particles.append(Particle(x, y))
    
    def update_particles(self):
        """更新所有粒子"""
        for particle in self.particles:
            particle.update(self.width(), self.height())
        self.update()
    
    def paintEvent(self, event):
        """绘制粒子"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制渐变背景
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(255, 250, 255))
        gradient.setColorAt(0.5, QColor(255, 245, 252))
        gradient.setColorAt(1, QColor(250, 240, 255))
        painter.fillRect(self.rect(), gradient)
        
        # 绘制粒子
        for particle in self.particles:
            painter.setBrush(QBrush(particle.color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(particle.x, particle.y), 
                               particle.size, particle.size)
        
        # 绘制连线
        painter.setPen(QPen(QColor(255, 180, 220, 30), 1))
        for i, p1 in enumerate(self.particles):
            for p2 in self.particles[i+1:]:
                dist = math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)
                if dist < 150:
                    painter.drawLine(QPointF(p1.x, p1.y), QPointF(p2.x, p2.y))


class Tool3DCard(QFrame):
    """3D工具卡片"""
    clicked = Signal(str)
    
    def __init__(self, tool_id, title, description, icon_text="", parent=None):
        super().__init__(parent)
        self.tool_id = tool_id
        self.title_text = title
        self.description_text = description
        self.icon_text = icon_text
        
        self.tilt_x = 0
        self.tilt_y = 0
        self._scale_value = 1.0
        self._glow_intensity = 0.0
        
        self.setObjectName("tool3DCard")
        self.setFixedSize(280, 200)
        self.setCursor(Qt.PointingHandCursor)
        self.setup_ui()
        self.setup_animations()
        
        # 添加阴影效果
        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(20)
        self.shadow.setColor(QColor(255, 140, 210, 80))
        self.shadow.setOffset(0, 5)
        self.setGraphicsEffect(self.shadow)
    
    def setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        
        # 图标区域
        icon_label = QLabel(self.icon_text)
        icon_label.setObjectName("cardIcon")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setFixedHeight(60)
        icon_label.setStyleSheet("""
            #cardIcon {
                font-size: 48px;
                color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #FF8CD2, stop:1 #DA5FFF);
            }
        """)
        
        # 标题
        title = QLabel(self.title_text)
        title.setObjectName("cardTitle")
        title.setAlignment(Qt.AlignCenter)
        title.setWordWrap(True)
        title.setStyleSheet("""
            #cardTitle {
                font-size: 18px;
                font-weight: bold;
                color: #5A5A5A;
            }
        """)
        
        # 描述
        desc = QLabel(self.description_text)
        desc.setObjectName("cardDesc")
        desc.setAlignment(Qt.AlignCenter)
        desc.setWordWrap(True)
        desc.setStyleSheet("""
            #cardDesc {
                font-size: 12px;
                color: #9B7B9B;
                line-height: 1.4;
            }
        """)
        
        layout.addWidget(icon_label)
        layout.addWidget(title)
        layout.addWidget(desc)
        layout.addStretch()
    
    def setup_animations(self):
        """设置动画"""
        # 缩放动画
        self.scale_anim = QPropertyAnimation(self, b"scale_value")
        self.scale_anim.setDuration(300)
        self.scale_anim.setEasingCurve(QEasingCurve.OutCubic)
        
        # 光晕动画
        self.glow_anim = QPropertyAnimation(self, b"glow_intensity")
        self.glow_anim.setDuration(300)
        self.glow_anim.setEasingCurve(QEasingCurve.OutCubic)
    
    def get_scale_value(self):
        return self._scale_value
    
    def set_scale_value(self, value):
        self._scale_value = value
        self.update()
    
    scale_value = Property(float, get_scale_value, set_scale_value)
    
    def get_glow_intensity(self):
        return self._glow_intensity
    
    def set_glow_intensity(self, value):
        self._glow_intensity = value
        self.shadow.setBlurRadius(20 + value * 30)
        self.shadow.setColor(QColor(255, 140, 210, int(80 + value * 100)))
    
    glow_intensity = Property(float, get_glow_intensity, set_glow_intensity)
    
    def enterEvent(self, event):
        """鼠标进入 - 卡片抬升和发光"""
        self.scale_anim.setStartValue(self.scale_value)
        self.scale_anim.setEndValue(1.05)
        self.scale_anim.start()
        
        self.glow_anim.setStartValue(self.glow_intensity)
        self.glow_anim.setEndValue(1.0)
        self.glow_anim.start()
        
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开 - 恢复"""
        self.scale_anim.setStartValue(self.scale_value)
        self.scale_anim.setEndValue(1.0)
        self.scale_anim.start()
        
        self.glow_anim.setStartValue(self.glow_intensity)
        self.glow_anim.setEndValue(0.0)
        self.glow_anim.start()
        
        self.tilt_x = 0
        self.tilt_y = 0
        self.update()
        
        super().leaveEvent(event)
    
    def mouseMoveEvent(self, event):
        """鼠标移动 - 3D倾斜效果"""
        # 计算鼠标相对位置
        center_x = self.width() / 2
        center_y = self.height() / 2
        
        mouse_x = event.pos().x()
        mouse_y = event.pos().y()
        
        # 计算倾斜角度 (-15 到 15 度)
        self.tilt_x = ((mouse_y - center_y) / center_y) * 15
        self.tilt_y = ((mouse_x - center_x) / center_x) * -15
        
        self.update()
        super().mouseMoveEvent(event)
    
    def mousePressEvent(self, event):
        """鼠标点击 - 波纹效果"""
        if event.button() == Qt.LeftButton:
            # 快速缩小
            self.scale_anim.setDuration(100)
            self.scale_anim.setStartValue(self.scale_value)
            self.scale_anim.setEndValue(0.95)
            self.scale_anim.start()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放"""
        if event.button() == Qt.LeftButton:
            # 恢复
            self.scale_anim.setDuration(300)
            self.scale_anim.setStartValue(self.scale_value)
            self.scale_anim.setEndValue(1.05)
            self.scale_anim.start()
            
            # 发射信号
            self.clicked.emit(self.tool_id)
        super().mouseReleaseEvent(event)
    
    def paintEvent(self, event):
        """自定义绘制 - 3D效果"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 应用3D变换
        transform = QTransform()
        center_x = self.width() / 2
        center_y = self.height() / 2
        
        # 移动到中心
        transform.translate(center_x, center_y)
        
        # 缩放
        transform.scale(self.scale_value, self.scale_value)
        
        # 3D旋转效果（模拟）
        skew_x = self.tilt_y * 0.5
        skew_y = self.tilt_x * 0.5
        transform.shear(skew_x / 100, skew_y / 100)
        
        # 移回原位
        transform.translate(-center_x, -center_y)
        
        painter.setTransform(transform)
        
        # 绘制玻璃态背景
        path = QPainterPath()
        path.addRoundedRect(QRectF(0, 0, self.width(), self.height()), 16, 16)
        
        # 渐变背景
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(255, 255, 255, 240))
        gradient.setColorAt(1, QColor(255, 250, 255, 230))
        painter.fillPath(path, gradient)
        
        # 边框渐变
        border_gradient = QLinearGradient(0, 0, self.width(), self.height())
        border_gradient.setColorAt(0, QColor(255, 180, 230, 150))
        border_gradient.setColorAt(1, QColor(230, 160, 255, 150))
        
        painter.setPen(QPen(QBrush(border_gradient), 2))
        painter.drawPath(path)
        
        # 绘制光晕
        if self.glow_intensity > 0:
            glow_gradient = QRadialGradient(center_x, center_y, 
                                           max(self.width(), self.height()))
            glow_gradient.setColorAt(0, QColor(255, 140, 210, int(30 * self.glow_intensity)))
            glow_gradient.setColorAt(1, QColor(255, 140, 210, 0))
            painter.fillPath(path, glow_gradient)


class PremiumMainWindow(QMainWindow):
    """高级3D主窗口"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TA工具库 - Premium 3D Edition")
        self.setMinimumSize(1400, 900)
        self.resize(1600, 1000)
        
        # 无边框
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        
        self.tool_widgets = {}
        self.setup_ui()
        self.load_styles()
    
    def setup_ui(self):
        """设置UI"""
        # 主容器
        central = QWidget()
        central.setObjectName("premiumContainer")
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 粒子背景
        self.particle_bg = ParticleBackground()
        central_layout = QVBoxLayout(self.particle_bg)
        central_layout.setContentsMargins(0, 0, 0, 0)
        
        # 顶部栏
        top_bar = self.create_top_bar()
        central_layout.addWidget(top_bar)
        
        # 标题区域
        title_area = self.create_title_area()
        central_layout.addWidget(title_area)
        
        # 工具卡片网格（可滚动）
        scroll = QScrollArea()
        scroll.setObjectName("premiumScroll")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            #premiumScroll {
                background: transparent;
                border: none;
            }
        """)
        
        grid_container = QWidget()
        grid_container.setStyleSheet("background: transparent;")
        grid_layout = QGridLayout(grid_container)
        grid_layout.setContentsMargins(50, 30, 50, 50)
        grid_layout.setSpacing(30)
        
        # 添加工具卡片
        tools = [
            ("image_converter", "图片格式转换", "批量转换图片，支持AI超分", "🖼"),
            ("image_viewer", "图片查看器", "支持HDR/EXR等格式", "📷"),
            ("video_cutter", "视频剪辑", "快速剪辑视频片段", "✂"),
            ("subtitle_generator", "字幕生成", "AI自动生成字幕", "💬"),
            ("ai_chat", "AI对话", "智能对话助手", "🤖"),
            ("rife_model", "帧插值", "AI补帧技术", "🎞"),
        ]
        
        row, col = 0, 0
        for tool_id, title, desc, icon in tools:
            card = Tool3DCard(tool_id, title, desc, icon)
            card.clicked.connect(self.open_tool)
            grid_layout.addWidget(card, row, col)
            
            col += 1
            if col >= 3:
                col = 0
                row += 1
        
        scroll.setWidget(grid_container)
        central_layout.addWidget(scroll, 1)
        
        main_layout.addWidget(self.particle_bg)
    
    def create_top_bar(self):
        """创建顶部栏"""
        bar = QFrame()
        bar.setObjectName("premiumTopBar")
        bar.setFixedHeight(60)
        bar.setStyleSheet("""
            #premiumTopBar {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 200),
                    stop:1 rgba(255, 250, 255, 180));
                border-bottom: 1px solid rgba(255, 180, 220, 100);
            }
        """)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 15, 0)
        
        # Logo
        logo = QLabel("✨ TA工具库")
        logo.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: #FF6EC7;
        """)
        layout.addWidget(logo)
        
        layout.addStretch()
        
        # 窗口按钮
        for text, slot in [("−", self.showMinimized), 
                           ("□", self.toggle_maximize), 
                           ("×", self.close)]:
            btn = QPushButton(text)
            btn.setFixedSize(45, 45)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(slot)
            
            if text == "×":
                btn.setStyleSheet("""
                    QPushButton {
                        background: transparent;
                        border: none;
                        border-radius: 8px;
                        color: #9B7B9B;
                        font-size: 24px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background: #FF6EC7;
                        color: white;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background: transparent;
                        border: none;
                        border-radius: 8px;
                        color: #9B7B9B;
                        font-size: 20px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background: rgba(255, 180, 220, 100);
                        color: #FF6EC7;
                    }
                """)
            
            layout.addWidget(btn)
        
        return bar
    
    def create_title_area(self):
        """创建标题区域"""
        area = QFrame()
        area.setStyleSheet("background: transparent;")
        area.setFixedHeight(150)
        
        layout = QVBoxLayout(area)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(0, 30, 0, 20)
        
        title = QLabel("选择工具开始创作")
        title.setStyleSheet("""
            font-size: 36px;
            font-weight: bold;
            color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #FF8CD2, stop:0.5 #DA5FFF, stop:1 #FF6EC7);
        """)
        title.setAlignment(Qt.AlignCenter)
        
        subtitle = QLabel("3D动效 · 极致体验 · 高效工具")
        subtitle.setStyleSheet("""
            font-size: 14px;
            color: #9B7B9B;
            margin-top: 10px;
        """)
        subtitle.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(title)
        layout.addWidget(subtitle)
        
        return area
    
    def load_styles(self):
        """加载样式"""
        # 全局样式已通过QSS设置
        pass
    
    def open_tool(self, tool_id):
        """打开工具"""
        print(f"Opening tool: {tool_id}")
        # TODO: 实现工具打开逻辑
        from ui.tools.tool_factory import ToolFactory
        
        # 创建新窗口显示工具
        tool_widget = ToolFactory.create_tool(tool_id)
        if tool_widget:
            from PySide6.QtWidgets import QDialog
            dialog = QDialog(self)
            dialog.setWindowTitle(tool_id)
            dialog.setMinimumSize(1000, 700)
            layout = QVBoxLayout(dialog)
            layout.addWidget(tool_widget)
            dialog.exec()
    
    def toggle_maximize(self):
        """切换最大化"""
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
    
    def mousePressEvent(self, event):
        """允许拖动窗口"""
        if event.button() == Qt.LeftButton and event.pos().y() < 60:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        """拖动窗口"""
        if event.buttons() == Qt.LeftButton and hasattr(self, 'drag_position'):
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()
