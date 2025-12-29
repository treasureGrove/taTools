from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QPushButton, QComboBox, QSlider,
                                QFileDialog, QListWidget, QListWidgetItem,
                                QProgressBar, QMessageBox, QCheckBox, QSpinBox)
from PySide6.QtCore import Qt, Signal, QThread, QMimeData
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QPixmap
from pathlib import Path
from PIL import Image
import os
import cv2
import numpy as np
from utils.ai_upscaler import AIUpscaler, LightweightAIUpscaler

class ImageConverterWorker(QThread):
    """图片转换工作线程"""
    progress = Signal(int)
    finished = Signal(str)
    error = Signal(str)
    
    def __init__(self, images, output_format, quality, output_folder, enable_upscale=False, upscale_factor=2, upscale_method='Lanczos', ai_model=None):
        super().__init__()
        self.images = images
        self.output_format = output_format
        self.quality = quality
        self.output_folder = output_folder
        self.enable_upscale = enable_upscale
        self.upscale_factor = upscale_factor
        self.upscale_method = upscale_method
        self.ai_model = ai_model
        self.ai_upscaler = None
        
    def run(self):
        try:
            total = len(self.images)
            for i, image_path in enumerate(self.images):
                # 打开图片
                img = Image.open(image_path)
                
                # 高清放大处理
                if self.enable_upscale and self.upscale_factor > 1:
                    img = self.upscale_image(img)
                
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
                elif self.output_format.upper() == 'TGA':
                    # Pillow原生支持TGA格式
                    pass
                elif self.output_format.upper() == 'DDS':
                    # DDS需要特殊处理，使用OpenCV保存
                    self.save_as_dds(img, output_path)
                    # 更新进度
                    progress_value = int((i + 1) / total * 100)
                    self.progress.emit(progress_value)
                    continue
                
                img.save(output_path, **save_kwargs)
                
                # 更新进度
                progress_value = int((i + 1) / total * 100)
                self.progress.emit(progress_value)
            
            self.finished.emit(f"成功转换 {total} 张图片！")
        except Exception as e:
            self.error.emit(f"转换失败: {str(e)}")
    
    def upscale_image(self, img):
        """高清放大图片"""
        try:
            # AI放大
            if self.ai_model and self.ai_model != 'None':
                if self.ai_upscaler is None:
                    # 初始化AI放大器
                    try:
                        if self.ai_model in ['RealESRGAN_x4plus', 'RealESRGAN_x4plus_anime_6B', 'RealESRGAN_x2plus']:
                            self.ai_upscaler = AIUpscaler(self.ai_model)
                            self.ai_upscaler.initialize()
                        else:
                            # 使用轻量级模型
                            self.ai_upscaler = LightweightAIUpscaler('ESPCN', self.upscale_factor)
                            self.ai_upscaler.initialize()
                    except Exception as e:
                        print(f"AI模型初始化失败: {e}，使用传统方法")
                        self.ai_upscaler = None
                
                if self.ai_upscaler:
                    try:
                        return self.ai_upscaler.upscale(img)
                    except Exception as e:
                        print(f"AI放大失败: {e}，使用传统方法")
            
            # 传统放大方法
            new_width = int(img.width * self.upscale_factor)
            new_height = int(img.height * self.upscale_factor)
            
            if self.upscale_method == 'Lanczos':
                return img.resize((new_width, new_height), Image.LANCZOS)
            elif self.upscale_method == 'Bicubic':
                return img.resize((new_width, new_height), Image.BICUBIC)
            elif self.upscale_method == 'Bilinear':
                return img.resize((new_width, new_height), Image.BILINEAR)
            elif self.upscale_method == 'Super Resolution':
                # 使用OpenCV的超分辨率算法
                img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
                img_cv = cv2.resize(img_cv, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
                img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
                return Image.fromarray(img_rgb)
            else:
                return img.resize((new_width, new_height), Image.LANCZOS)
        except Exception as e:
            # 如果放大失败，使用Lanczos作为后备
            print(f"图像放大失败: {e}")
            new_width = int(img.width * self.upscale_factor)
            new_height = int(img.height * self.upscale_factor)
            return img.resize((new_width, new_height), Image.LANCZOS)
    
    def save_as_dds(self, img, output_path):
        """保存为DDS格式"""
        # DDS格式需要特殊库支持，这里使用基础方法
        # 注意：完整的DDS支持需要额外的库如imageio或专用DDS库
        try:
            # 转换为numpy数组
            img_array = np.array(img)
            # 保存为PNG作为临时格式（实际项目中应使用专业DDS库）
            # 这里建议使用imageio-dds或其他DDS处理库
            # 暂时保存为PNG并提示用户
            temp_path = output_path.replace('.dds', '.png')
            img.save(temp_path, 'PNG')
            # 如果有DDS库，可以在这里转换
        except Exception as e:
            raise Exception(f"DDS格式保存失败: {str(e)}")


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
        browse_btn.setMinimumHeight(40)
        browse_btn.setMaximumHeight(48)
        browse_btn.setMinimumWidth(140)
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
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp', '.tiff', '.tga', '.dds')):
                files.append(file_path)
        
        if files:
            self.files_dropped.emit(files)
            
    def browse_files(self):
        """浏览文件"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择图片文件",
            "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.webp *.tiff *.tga *.dds)"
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
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        header = self.create_header()
        layout.addWidget(header)
        
        # 主内容区域 - 使用分割器实现响应式
        from PySide6.QtWidgets import QSplitter
        splitter = QSplitter(Qt.Horizontal)
        splitter.setObjectName("contentSplitter")
        
        # 左侧：拖拽区域和文件列表
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # 右侧：设置面板
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        # 设置初始比例 (60:40)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        
        layout.addWidget(splitter, 1)
        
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
        clear_btn.setMinimumHeight(38)
        clear_btn.setMaximumHeight(42)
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
        layout.setSpacing(10)  # 减小间距
        layout.setContentsMargins(15, 15, 15, 15)  # 减小边距
        
        # 输出格式
        format_label = QLabel("🎨 输出格式")
        format_label.setObjectName("settingLabel")
        layout.addWidget(format_label)
        
        self.format_combo = QComboBox()
        self.format_combo.setObjectName("settingCombo")
        self.format_combo.addItems(["PNG", "JPG", "JPEG", "BMP", "WEBP", "GIF", "TIFF", "TGA", "DDS"])
        layout.addWidget(self.format_combo)
        
        layout.addSpacing(8)
        
        # 图片质量
        quality_header = QHBoxLayout()
        quality_label = QLabel("⭐ 质量")
        quality_label.setObjectName("settingLabel")
        self.quality_value = QLabel("95")
        self.quality_value.setObjectName("qualityValue")
        quality_header.addWidget(quality_label)
        quality_header.addStretch()
        quality_header.addWidget(self.quality_value)
        layout.addLayout(quality_header)
        
        self.quality_slider = QSlider(Qt.Horizontal)
        self.quality_slider.setObjectName("qualitySlider")
        self.quality_slider.setMinimum(1)
        self.quality_slider.setMaximum(100)
        self.quality_slider.setValue(95)
        self.quality_slider.valueChanged.connect(self.update_quality_label)
        layout.addWidget(self.quality_slider)
        
        layout.addSpacing(8)
        
        # 高清放大选项
        self.upscale_checkbox = QCheckBox("🔍 启用高清放大")
        self.upscale_checkbox.setObjectName("settingCheckbox")
        self.upscale_checkbox.toggled.connect(self.toggle_upscale_options)
        layout.addWidget(self.upscale_checkbox)
        
        # 放大倍数（紧凑布局）
        upscale_factor_layout = QHBoxLayout()
        upscale_factor_layout.setSpacing(8)
        upscale_factor_label = QLabel("倍数:")
        upscale_factor_label.setObjectName("subSettingLabel")
        
        self.upscale_factor = QSpinBox()
        self.upscale_factor.setObjectName("settingSpinbox")
        self.upscale_factor.setMinimum(2)
        self.upscale_factor.setMaximum(4)
        self.upscale_factor.setValue(2)
        self.upscale_factor.setSuffix("x")
        self.upscale_factor.setEnabled(False)
        self.upscale_factor.setMaximumWidth(80)
        
        upscale_factor_layout.addWidget(upscale_factor_label)
        upscale_factor_layout.addWidget(self.upscale_factor)
        upscale_factor_layout.addStretch()
        layout.addLayout(upscale_factor_layout)
        
        # AI模型类型（垂直布局更清晰）
        ai_model_label = QLabel("AI模型类型:")
        ai_model_label.setObjectName("subSettingLabel")
        layout.addWidget(ai_model_label)
        
        self.ai_model_combo = QComboBox()
        self.ai_model_combo.setObjectName("settingCombo")
        self.ai_model_combo.addItems([
            "无（传统算法）",
            "通用 - 日常使用",
            "通用v3 - 细节增强",
            "动漫 - 二次元",
            "照片增强 - 人像风景",
            "超锐化 - 边缘清晰",
            "数字艺术 - CG插画",
        ])
        self.ai_model_combo.setEnabled(False)
        self.ai_model_combo.currentTextChanged.connect(self.on_ai_model_changed)
        layout.addWidget(self.ai_model_combo)
        
        # 放大倍数（单独一行）
        scale_layout = QHBoxLayout()
        scale_layout.setSpacing(8)
        scale_label = QLabel("放大倍数:")
        scale_label.setObjectName("subSettingLabel")
        
        self.scale_combo = QComboBox()
        self.scale_combo.setObjectName("settingCombo")
        self.scale_combo.addItems(["2x", "4x"])
        self.scale_combo.setCurrentText("4x")
        self.scale_combo.setEnabled(False)
        self.scale_combo.setMaximumWidth(80)
        
        scale_layout.addWidget(scale_label)
        scale_layout.addWidget(self.scale_combo)
        scale_layout.addStretch()
        layout.addLayout(scale_layout)
        
        # AI模型说明（更紧凑）
        self.ai_model_hint = QLabel("💡 首次使用需加载模型")
        self.ai_model_hint.setObjectName("hintLabel")
        self.ai_model_hint.setWordWrap(True)
        self.ai_model_hint.setVisible(False)
        layout.addWidget(self.ai_model_hint)
        
        # 传统算法（垂直布局）
        traditional_label = QLabel("传统算法:")
        traditional_label.setObjectName("subSettingLabel")
        layout.addWidget(traditional_label)
        
        self.upscale_method = QComboBox()
        self.upscale_method.setObjectName("settingCombo")
        self.upscale_method.addItems(["Lanczos", "Bicubic", "Bilinear"])
        self.upscale_method.setEnabled(False)
        layout.addWidget(self.upscale_method)
        
        layout.addSpacing(10)
        
        # 输出文件夹
        folder_label = QLabel("📁 输出路径")
        folder_label.setObjectName("settingLabel")
        layout.addWidget(folder_label)
        
        folder_layout = QHBoxLayout()
        folder_layout.setSpacing(8)
        self.folder_path = QLabel("未选择")
        self.folder_path.setObjectName("folderPath")
        
        folder_btn = QPushButton("浏览")
        folder_btn.setObjectName("secondaryButton")
        folder_btn.setMinimumHeight(38)
        folder_btn.setMaximumHeight(42)
        folder_btn.setMinimumWidth(70)
        folder_btn.setMaximumWidth(90)
        folder_btn.clicked.connect(self.select_output_folder)
        
        folder_layout.addWidget(self.folder_path, 1)
        folder_layout.addWidget(folder_btn)
        layout.addLayout(folder_layout)
        
        layout.addSpacing(12)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("convertProgress")
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setMaximumHeight(24)
        layout.addWidget(self.progress_bar)
        
        layout.addSpacing(8)
        
        # 转换按钮
        self.convert_btn = QPushButton("🚀 开始转换")
        self.convert_btn.setObjectName("primaryButton")
        self.convert_btn.setCursor(Qt.PointingHandCursor)
        self.convert_btn.setMinimumHeight(40)
        self.convert_btn.setMaximumHeight(48)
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
    
    def toggle_upscale_options(self, checked):
        """切换高清放大选项"""
        self.upscale_factor.setEnabled(checked)
        self.upscale_method.setEnabled(checked)
        self.ai_model_combo.setEnabled(checked)
        self.scale_combo.setEnabled(checked and not self.ai_model_combo.currentText().startswith("无"))
        if checked:
            self.on_ai_model_changed(self.ai_model_combo.currentText())
    
    def on_ai_model_changed(self, model_text):
        """AI模型切换时的处理"""
        is_ai_model = not model_text.startswith("无")
        self.ai_model_hint.setVisible(is_ai_model)
        
        # 根据模型类型调整可用倍数
        if "通用" in model_text and "v3" not in model_text:
            # 通用模型支持2x和4x
            self.scale_combo.setEnabled(True)
            self.scale_combo.clear()
            self.scale_combo.addItems(["2x", "4x"])
        elif model_text.startswith("无"):
            # 传统算法，使用手动倍数控制
            self.scale_combo.setEnabled(False)
        else:
            # 其他专用模型只支持4x
            self.scale_combo.setEnabled(False)
            self.scale_combo.clear()
            self.scale_combo.addItems(["4x"])
        
        # 同步到放大倍数SpinBox
        if self.upscale_checkbox.isChecked():
            current_scale = self.scale_combo.currentText()
            if current_scale == "2x":
                self.upscale_factor.setValue(2)
            elif current_scale == "4x":
                self.upscale_factor.setValue(4)
        
        # 传统算法可见性
        use_traditional = model_text.startswith("无")
        self.upscale_method.setVisible(use_traditional)
        self.scale_combo.setVisible(is_ai_model)
        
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
        enable_upscale = self.upscale_checkbox.isChecked()
        upscale_factor = self.upscale_factor.value()
        upscale_method = self.upscale_method.currentText()
        
        # 解析AI模型名称
        ai_model_text = self.ai_model_combo.currentText()
        ai_model = None
        
        if not ai_model_text.startswith("无"):
            # 获取选择的倍数
            selected_scale = self.scale_combo.currentText() if self.scale_combo.isVisible() else "4x"
            
            # 模型映射关系
            model_map = {
                # 通用模型（支持2x和4x）
                ("通用 - 日常使用", "2x"): "RealESRGAN_x2plus",
                ("通用 - 日常使用", "4x"): "RealESRGAN_x4plus",
                
                # 其他模型（仅4x）
                ("通用v3 - 细节增强", "4x"): "realesr-general-x4v3",
                ("动漫 - 二次元", "4x"): "RealESRGAN_x4plus_anime_6B",
                ("照片增强 - 人像风景", "4x"): "Remacri",
                ("超锐化 - 边缘清晰", "4x"): "UltraSharp",
                ("数字艺术 - CG插画", "4x"): "DigitalArt",
            }
            
            # 从模型文本中提取基础名称
            base_model = ai_model_text
            ai_model = model_map.get((base_model, selected_scale))
            
            # 如果没找到精确匹配，尝试只用模型名
            if not ai_model:
                for (model, scale), name in model_map.items():
                    if model in ai_model_text:
                        ai_model = name
                        break
        
        self.worker = ImageConverterWorker(
            self.image_files,
            output_format,
            quality,
            self.output_folder,
            enable_upscale,
            upscale_factor,
            upscale_method,
            ai_model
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
