from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QPushButton, QComboBox, QSlider,
                                QFileDialog, QListWidget, QListWidgetItem,
                                QProgressBar, QMessageBox)
from PySide6.QtCore import Qt, Signal, QThread, QMimeData
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QPixmap
from pathlib import Path
from PIL import Image
import os

class ImageConverterWorker(QThread):
    """图片转换工作线程"""
    progress = Signal(int)
    finished = Signal(str)
    error = Signal(str)
    
    def __init__(self, images, output_format, quality, output_folder):
        super().__init__()
        self.images = images
        self.output_format = output_format
        self.quality = quality
        self.output_folder = output_folder
        
    def run(self):
        try:
            total = len(self.images)
            for i, image_path in enumerate(self.images):
                # 打开图片
                img = Image.open(image_path)
                
                # 如果是RGBA模式且目标格式不支持透明度，转换为RGB
                if img.mode == 'RGBA' and self.output_format.upper() in ['JPG', 'JPEG', 'BMP']:
                    # 创建白色背景
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[3])  # 使用alpha通道作为mask
                    img = background
                
                # 生成输出文件名
                input_name = Path(image_path).stem
                output_name = f"{input_name}.{self.output_format.lower()}"
                output_path = os.path.join(self.output_folder, output_name)
                
                # 保存图片
                save_kwargs = {}
                if self.output_format.upper() in ['JPG', 'JPEG']:
                    save_kwargs['quality'] = self.quality
                    save_kwargs['optimize'] = True
                elif self.output_format.upper() == 'PNG':
                    save_kwargs['optimize'] = True
                elif self.output_format.upper() == 'WEBP':
                    save_kwargs['quality'] = self.quality
                
                img.save(output_path, **save_kwargs)
                
                # 更新进度
                progress_value = int((i + 1) / total * 100)
                self.progress.emit(progress_value)
            
            self.finished.emit(f"成功转换 {total} 张图片！")
        except Exception as e:
            self.error.emit(f"转换失败: {str(e)}")


class DropZoneWidget(QFrame):
    """拖拽区域组件"""
    files_dropped = Signal(list)
    
    def __init__(self):
        super().__init__()
        self.setObjectName("dropZone")
        self.setAcceptDrops(True)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        icon = QLabel("🖼️")
        icon.setObjectName("dropZoneIcon")
        icon.setAlignment(Qt.AlignCenter)
        
        title = QLabel("拖拽图片到此处")
        title.setObjectName("dropZoneTitle")
        title.setAlignment(Qt.AlignCenter)
        
        subtitle = QLabel("或点击下方按钮选择文件")
        subtitle.setObjectName("dropZoneSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        
        browse_btn = QPushButton("📁 浏览文件")
        browse_btn.setObjectName("browseButton")
        browse_btn.setCursor(Qt.PointingHandCursor)
        browse_btn.clicked.connect(self.browse_files)
        
        layout.addWidget(icon)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(15)
        layout.addWidget(browse_btn, 0, Qt.AlignCenter)
        
    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setObjectName("dropZoneHover")
            self.style().unpolish(self)
            self.style().polish(self)
            
    def dragLeaveEvent(self, event):
        """拖拽离开事件"""
        self.setObjectName("dropZone")
        self.style().unpolish(self)
        self.style().polish(self)
        
    def dropEvent(self, event: QDropEvent):
        """放下文件事件"""
        self.setObjectName("dropZone")
        self.style().unpolish(self)
        self.style().polish(self)
        
        files = []
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp', '.tiff')):
                files.append(file_path)
        
        if files:
            self.files_dropped.emit(files)
            
    def browse_files(self):
        """浏览文件"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择图片文件",
            "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.webp *.tiff)"
        )
        if files:
            self.files_dropped.emit(files)


class ImageConverterTool(QWidget):
    """图片格式转换工具"""
    def __init__(self):
        super().__init__()
        self.image_files = []
        self.output_folder = ""
        self.worker = None
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # 标题
        header = self.create_header()
        layout.addWidget(header)
        
        # 主内容区域
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # 左侧：拖拽区域和文件列表
        left_panel = self.create_left_panel()
        content_layout.addWidget(left_panel, 3)
        
        # 右侧：设置面板
        right_panel = self.create_right_panel()
        content_layout.addWidget(right_panel, 2)
        
        layout.addLayout(content_layout, 1)
        
    def create_header(self):
        """创建头部"""
        frame = QFrame()
        frame.setObjectName("toolHeader")
        layout = QVBoxLayout(frame)
        
        title = QLabel("🖼️ 图片格式转换器")
        title.setObjectName("toolTitle")
        
        desc = QLabel("支持批量转换图片格式，保持高质量输出")
        desc.setObjectName("toolDesc")
        
        layout.addWidget(title)
        layout.addWidget(desc)
        
        return frame
        
    def create_left_panel(self):
        """创建左侧面板"""
        frame = QFrame()
        frame.setObjectName("toolPanel")
        layout = QVBoxLayout(frame)
        
        # 拖拽区域
        self.drop_zone = DropZoneWidget()
        self.drop_zone.files_dropped.connect(self.add_files)
        layout.addWidget(self.drop_zone)
        
        # 文件列表标题
        list_header = QHBoxLayout()
        list_title = QLabel("📋 待转换文件")
        list_title.setObjectName("sectionTitle")
        list_header.addWidget(list_title)
        list_header.addStretch()
        
        clear_btn = QPushButton("清空列表")
        clear_btn.setObjectName("secondaryButton")
        clear_btn.clicked.connect(self.clear_files)
        list_header.addWidget(clear_btn)
        
        layout.addLayout(list_header)
        
        # 文件列表
        self.file_list = QListWidget()
        self.file_list.setObjectName("fileList")
        layout.addWidget(self.file_list, 1)
        
        return frame
        
    def create_right_panel(self):
        """创建右侧设置面板"""
        frame = QFrame()
        frame.setObjectName("toolPanel")
        layout = QVBoxLayout(frame)
        
        # 输出格式
        format_label = QLabel("🎨 输出格式")
        format_label.setObjectName("settingLabel")
        layout.addWidget(format_label)
        
        self.format_combo = QComboBox()
        self.format_combo.setObjectName("settingCombo")
        self.format_combo.addItems(["PNG", "JPG", "JPEG", "BMP", "WEBP", "GIF", "TIFF"])
        layout.addWidget(self.format_combo)
        
        layout.addSpacing(15)
        
        # 图片质量
        quality_label = QLabel("⭐ 图片质量")
        quality_label.setObjectName("settingLabel")
        layout.addWidget(quality_label)
        
        quality_layout = QHBoxLayout()
        self.quality_slider = QSlider(Qt.Horizontal)
        self.quality_slider.setObjectName("qualitySlider")
        self.quality_slider.setMinimum(1)
        self.quality_slider.setMaximum(100)
        self.quality_slider.setValue(95)
        self.quality_slider.valueChanged.connect(self.update_quality_label)
        
        self.quality_value = QLabel("95")
        self.quality_value.setObjectName("qualityValue")
        self.quality_value.setMinimumWidth(30)
        
        quality_layout.addWidget(self.quality_slider)
        quality_layout.addWidget(self.quality_value)
        layout.addLayout(quality_layout)
        
        layout.addSpacing(15)
        
        # 输出文件夹
        folder_label = QLabel("📁 输出文件夹")
        folder_label.setObjectName("settingLabel")
        layout.addWidget(folder_label)
        
        folder_layout = QHBoxLayout()
        self.folder_path = QLabel("未选择")
        self.folder_path.setObjectName("folderPath")
        
        folder_btn = QPushButton("选择")
        folder_btn.setObjectName("secondaryButton")
        folder_btn.clicked.connect(self.select_output_folder)
        
        folder_layout.addWidget(self.folder_path, 1)
        folder_layout.addWidget(folder_btn)
        layout.addLayout(folder_layout)
        
        layout.addSpacing(20)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("convertProgress")
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        layout.addWidget(self.progress_bar)
        
        layout.addSpacing(10)
        
        # 转换按钮
        self.convert_btn = QPushButton("🚀 开始转换")
        self.convert_btn.setObjectName("primaryButton")
        self.convert_btn.setCursor(Qt.PointingHandCursor)
        self.convert_btn.clicked.connect(self.start_conversion)
        layout.addWidget(self.convert_btn)
        
        layout.addStretch()
        
        return frame
        
    def add_files(self, files):
        """添加文件到列表"""
        for file in files:
            if file not in self.image_files:
                self.image_files.append(file)
                item = QListWidgetItem(f"📄 {Path(file).name}")
                item.setToolTip(file)
                self.file_list.addItem(item)
        
    def clear_files(self):
        """清空文件列表"""
        self.image_files.clear()
        self.file_list.clear()
        
    def update_quality_label(self, value):
        """更新质量标签"""
        self.quality_value.setText(str(value))
        
    def select_output_folder(self):
        """选择输出文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择输出文件夹")
        if folder:
            self.output_folder = folder
            self.folder_path.setText(Path(folder).name)
            self.folder_path.setToolTip(folder)
            
    def start_conversion(self):
        """开始转换"""
        # 验证
        if not self.image_files:
            QMessageBox.warning(self, "警告", "请先添加要转换的图片！")
            return
            
        if not self.output_folder:
            QMessageBox.warning(self, "警告", "请选择输出文件夹！")
            return
            
        # 禁用按钮
        self.convert_btn.setEnabled(False)
        self.convert_btn.setText("转换中...")
        self.progress_bar.setValue(0)
        
        # 创建工作线程
        output_format = self.format_combo.currentText()
        quality = self.quality_slider.value()
        
        self.worker = ImageConverterWorker(
            self.image_files,
            output_format,
            quality,
            self.output_folder
        )
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.finished.connect(self.conversion_finished)
        self.worker.error.connect(self.conversion_error)
        self.worker.start()
        
    def conversion_finished(self, message):
        """转换完成"""
        self.convert_btn.setEnabled(True)
        self.convert_btn.setText("🚀 开始转换")
        QMessageBox.information(self, "成功", message)
        
    def conversion_error(self, error_msg):
        """转换错误"""
        self.convert_btn.setEnabled(True)
        self.convert_btn.setText("🚀 开始转换")
        QMessageBox.critical(self, "错误", error_msg)
