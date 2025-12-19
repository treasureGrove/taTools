from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QComboBox, QCheckBox
from PySide6.QtCore import Qt
from ui.widgets.custom_slider import CustomSlider

class SettingsPage(QWidget):
    """设置页面"""
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # 页面标题
        title = QLabel("⚙️ 设置")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        
        # 外观设置
        appearance = self.create_section("🎨 外观", [
            ("主题", "combo", ["初音未来", "黑暗模式", "亮色模式"]),
            ("语言", "combo", ["简体中文", "English", "日本語"]),
        ])
        layout.addWidget(appearance)
        
        # 音频设置
        audio = self.create_audio_section()
        layout.addWidget(audio)
        
        # 通知设置
        notifications = self.create_section("🔔 通知", [
            ("启用桌面通知", "check", None),
            ("启用声音提示", "check", None),
        ])
        layout.addWidget(notifications)
        
        layout.addStretch()
    
    def create_section(self, title, items):
        """创建设置区块"""
        section = QFrame()
        section.setObjectName("glassPanel")
        section_layout = QVBoxLayout(section)
        
        title_label = QLabel(title)
        title_label.setObjectName("sectionTitle")
        section_layout.addWidget(title_label)
        
        for label_text, control_type, options in items:
            item_layout = QHBoxLayout()
            
            label = QLabel(label_text)
            label.setObjectName("settingLabel")
            item_layout.addWidget(label)
            
            item_layout.addStretch()
            
            if control_type == "combo":
                combo = QComboBox()
                combo.setObjectName("glassCombo")
                combo.addItems(options)
                combo.setMinimumWidth(200)
                item_layout.addWidget(combo)
            elif control_type == "check":
                checkbox = QCheckBox()
                checkbox.setObjectName("glassCheckbox")
                checkbox.setChecked(True)
                item_layout.addWidget(checkbox)
            
            section_layout.addLayout(item_layout)
        
        return section
    
    def create_audio_section(self):
        """创建音频设置区块"""
        section = QFrame()
        section.setObjectName("glassPanel")
        section_layout = QVBoxLayout(section)
        
        title = QLabel("🎚️ 音频")
        title.setObjectName("sectionTitle")
        section_layout.addWidget(title)
        
        # 主音量
        volume_layout = QVBoxLayout()
        volume_label = QLabel("主音量: 39%")
        volume_label.setObjectName("settingLabel")
        volume_layout.addWidget(volume_label)
        
        volume_slider = CustomSlider()
        volume_slider.setValue(39)
        volume_layout.addWidget(volume_slider)
        
        section_layout.addLayout(volume_layout)
        
        # 采样率
        sample_layout = QHBoxLayout()
        sample_label = QLabel("采样率")
        sample_label.setObjectName("settingLabel")
        sample_layout.addWidget(sample_label)
        sample_layout.addStretch()
        
        sample_combo = QComboBox()
        sample_combo.setObjectName("glassCombo")
        sample_combo.addItems(["44.1 kHz", "48 kHz", "96 kHz"])
        sample_combo.setMinimumWidth(200)
        sample_layout.addWidget(sample_combo)
        
        section_layout.addLayout(sample_layout)
        
        return section
