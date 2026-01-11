"""
更新对话框UI
"""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QProgressBar, QTextEdit, QGroupBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from utils.updater import UpdateInfo


class UpdateDialog(QDialog):
    """更新提示对话框"""
    
    update_confirmed = Signal()  # 用户确认更新
    update_cancelled = Signal()  # 用户取消更新
    
    def __init__(self, update_info: UpdateInfo, parent=None):
        super().__init__(parent)
        self.update_info = update_info
        self.setWindowTitle("发现新版本")
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title_label = QLabel("🎉 发现新版本！")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 版本信息组
        version_group = QGroupBox("版本信息")
        version_layout = QVBoxLayout()
        
        version_label = QLabel(f"最新版本: {self.update_info.version}")
        version_label.setStyleSheet("font-size: 12pt;")
        version_layout.addWidget(version_label)
        
        if self.update_info.force_update:
            force_label = QLabel("⚠️ 这是一个强制更新")
            force_label.setStyleSheet("color: #ff6b6b; font-weight: bold;")
            version_layout.addWidget(force_label)
        
        version_group.setLayout(version_layout)
        layout.addWidget(version_group)
        
        # 更新日志组
        changelog_group = QGroupBox("更新内容")
        changelog_layout = QVBoxLayout()
        
        self.changelog_text = QTextEdit()
        self.changelog_text.setReadOnly(True)
        self.changelog_text.setPlainText(self.update_info.changelog or "暂无更新说明")
        self.changelog_text.setMaximumHeight(150)
        changelog_layout.addWidget(self.changelog_text)
        
        changelog_group.setLayout(changelog_layout)
        layout.addWidget(changelog_group)
        
        # 下载进度组（初始隐藏）
        self.progress_group = QGroupBox("下载进度")
        progress_layout = QVBoxLayout()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        progress_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("准备下载...")
        progress_layout.addWidget(self.progress_label)
        
        self.progress_group.setLayout(progress_layout)
        self.progress_group.hide()
        layout.addWidget(self.progress_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.update_button = QPushButton("立即更新")
        self.update_button.setMinimumWidth(100)
        self.update_button.clicked.connect(self.on_update_clicked)
        button_layout.addWidget(self.update_button)
        
        if not self.update_info.force_update:
            self.cancel_button = QPushButton("稍后提醒")
            self.cancel_button.setMinimumWidth(100)
            self.cancel_button.clicked.connect(self.on_cancel_clicked)
            button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
    
    def on_update_clicked(self):
        """用户点击更新按钮"""
        self.update_button.setEnabled(False)
        if hasattr(self, 'cancel_button'):
            self.cancel_button.setEnabled(False)
        
        # 显示进度条
        self.progress_group.show()
        self.update_confirmed.emit()
    
    def on_cancel_clicked(self):
        """用户点击取消按钮"""
        self.update_cancelled.emit()
        self.reject()
    
    def update_progress(self, downloaded: int, total: int):
        """更新下载进度"""
        if total > 0:
            percentage = int(downloaded * 100 / total)
            self.progress_bar.setValue(percentage)
            
            # 转换为MB显示
            downloaded_mb = downloaded / (1024 * 1024)
            total_mb = total / (1024 * 1024)
            self.progress_label.setText(
                f"已下载: {downloaded_mb:.2f} MB / {total_mb:.2f} MB"
            )
    
    def show_download_error(self, error_msg: str):
        """显示下载错误"""
        self.progress_label.setText(f"❌ {error_msg}")
        self.progress_label.setStyleSheet("color: red;")
        self.update_button.setEnabled(True)
        if hasattr(self, 'cancel_button'):
            self.cancel_button.setEnabled(True)
    
    def show_download_success(self):
        """显示下载成功"""
        self.progress_bar.setValue(100)
        self.progress_label.setText("✅ 下载完成，正在安装更新...")
        self.progress_label.setStyleSheet("color: green;")


class UpdateProgressDialog(QDialog):
    """简单的更新进度对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("正在更新")
        self.setModal(True)
        self.setMinimumWidth(400)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        self.status_label = QLabel("正在检查更新...")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # 不确定进度
        layout.addWidget(self.progress_bar)
    
    def set_status(self, status: str):
        """设置状态文本"""
        self.status_label.setText(status)
