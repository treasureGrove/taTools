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
        
        # AI设置
        ai_section = self.create_ai_section()
        layout.addWidget(ai_section)
        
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
    
    def create_ai_section(self):
        """创建AI设置区块"""
        from PySide6.QtWidgets import QLineEdit, QPushButton
        from utils.ai_config import ai_config
        
        section = QFrame()
        section.setObjectName("glassPanel")
        section_layout = QVBoxLayout(section)
        
        title = QLabel("🤖 AI配置")
        title.setObjectName("sectionTitle")
        section_layout.addWidget(title)
        
        # GLM配置
        glm_layout = QHBoxLayout()
        glm_label = QLabel("智谱GLM API Key")
        glm_label.setObjectName("settingLabel")
        glm_layout.addWidget(glm_label)
        glm_layout.addStretch()
        
        self.glm_key_input = QLineEdit()
        self.glm_key_input.setObjectName("glassInput")
        self.glm_key_input.setEchoMode(QLineEdit.Password)
        self.glm_key_input.setPlaceholderText("输入GLM API Key")
        self.glm_key_input.setText(ai_config.get_api_key("glm"))
        self.glm_key_input.setMinimumWidth(250)
        glm_layout.addWidget(self.glm_key_input)
        
        save_glm_btn = QPushButton("💾 保存")
        save_glm_btn.setObjectName("glassButton")
        save_glm_btn.setMaximumWidth(80)
        save_glm_btn.clicked.connect(lambda: self.save_api_key("glm", self.glm_key_input.text()))
        glm_layout.addWidget(save_glm_btn)
        
        section_layout.addLayout(glm_layout)
        
        # 提示信息
        hint = QLabel("💡 获取免费GLM API Key: https://open.bigmodel.cn/")
        hint.setObjectName("settingHint")
        hint.setStyleSheet("color: #00d9d9; font-size: 12px; padding: 5px;")
        section_layout.addWidget(hint)
        
        return section
    
    def save_api_key(self, provider, api_key):
        """保存API Key"""
        from PySide6.QtWidgets import QMessageBox
        from utils.ai_config import ai_config
        
        if api_key.strip():
            ai_config.set_api_key(provider, api_key.strip())
            QMessageBox.information(self, "成功", f"{provider.upper()} API Key 已保存")
        else:
            QMessageBox.warning(self, "警告", "API Key不能为空")
