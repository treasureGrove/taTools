from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QPushButton, QListWidget, QListWidgetItem,
                                QFileDialog, QScrollArea, QGridLayout, QProgressBar,
                                QMessageBox, QComboBox, QSpinBox, QCheckBox, QLineEdit,
                                QSplitter, QApplication)
from PySide6.QtCore import Qt, Signal, QThread, QSize, QTimer, QMutex, QWaitCondition, QEvent
from PySide6.QtWidgets import QSizePolicy
from PySide6.QtGui import QPixmap, QImage, QIcon
from pathlib import Path
import os
import sys
from collections import deque

# 尝试导入numpy
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    np = None
    print("警告: numpy未安装，通道滤波功能将不可用")

# 支持多种图片格式的库
try:
    from PIL import Image, ImageQt
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False

try:
    import imageio
    IMAGEIO_AVAILABLE = True
except ImportError:
    IMAGEIO_AVAILABLE = False


class FileScanWorker(QThread):
    """异步文件扫描线程"""
    progress = Signal(int)  # 已找到的文件数量
    finished = Signal(list)  # 所有文件列表
    
    def __init__(self, folder_path, extensions, recursive=False):
        super().__init__()
        self.folder_path = folder_path
        self.extensions = extensions
        self.recursive = recursive
        self.is_stopped = False
        
    def stop(self):
        """停止扫描"""
        self.is_stopped = True
        
    def run(self):
        """执行扫描"""
        all_files = []
        
        def fast_scan(directory):
            """使用os.scandir快速扫描"""
            if self.is_stopped:
                return
                
            try:
                with os.scandir(directory) as entries:
                    for entry in entries:
                        if self.is_stopped:
                            return
                            
                        if entry.is_file():
                            name_lower = entry.name.lower()
                            if any(name_lower.endswith(ext) for ext in self.extensions):
                                all_files.append(entry.path)
                                
                                # 每找到100个文件更新一次进度
                                if len(all_files) % 100 == 0:
                                    self.progress.emit(len(all_files))
                                    
                        elif entry.is_dir() and self.recursive:
                            fast_scan(entry.path)
            except PermissionError:
                pass  # 跳过无权限的目录
        
        # 开始扫描
        fast_scan(self.folder_path)
        
        # 发送最终结果
        if not self.is_stopped:
            self.finished.emit(all_files)


class ImageLoaderWorker(QThread):
    """异步图片加载线程"""
    image_loaded = Signal(str, QPixmap, dict)  # 路径, 缩略图, 元数据
    progress = Signal(int, int)  # 当前, 总数
    error = Signal(str, str)  # 路径, 错误信息
    finished = Signal()
    
    def __init__(self):
        super().__init__()
        self.image_paths = []
        self.thumbnail_size = 200
        self.mutex = QMutex()
        self.condition = QWaitCondition()
        self.is_paused = False
        self.is_stopped = False
        
    def set_images(self, image_paths, thumbnail_size=200):
        """设置要加载的图片列表"""
        self.image_paths = image_paths
        self.thumbnail_size = thumbnail_size
        
    def pause(self):
        """暂停加载"""
        self.is_paused = True
        
    def resume(self):
        """恢复加载"""
        self.mutex.lock()
        self.is_paused = False
        self.condition.wakeAll()
        self.mutex.unlock()
        
    def stop(self):
        """停止加载"""
        self.is_stopped = True
        self.resume()  # 确保线程能退出
        
    def run(self):
        """执行加载任务"""
        total = len(self.image_paths)
        
        for i, image_path in enumerate(self.image_paths):
            # 检查是否需要停止
            if self.is_stopped:
                break
                
            # 检查是否需要暂停
            if self.is_paused:
                self.mutex.lock()
                self.condition.wait(self.mutex)
                self.mutex.unlock()
                
            if self.is_stopped:
                break
            
            try:
                # 加载图片并创建缩略图
                pixmap, metadata = self.load_image(image_path)
                
                if pixmap:
                    self.image_loaded.emit(image_path, pixmap, metadata)
                    
            except Exception as e:
                self.error.emit(image_path, str(e))
                
            # 发送进度
            self.progress.emit(i + 1, total)
            
        self.finished.emit()
        
    def load_image(self, image_path):
        """
        加载图片并生成缩略图
        支持多种格式: PNG, JPG, TGA, HDR, EXR, TIFF, BMP, WebP等
        
        返回: (QPixmap缩略图, 元数据字典)
        """
        try:
            # 判断文件扩展名
            ext = Path(image_path).suffix.lower()

            # Debug: 输出加载尝试信息
            print(f"[ImageLoader] load_image: {image_path} ext={ext} PIL={PIL_AVAILABLE} OPENCV={OPENCV_AVAILABLE} IMAGEIO={IMAGEIO_AVAILABLE}")

            # 尝试不同的加载方法
            pixmap = None
            metadata = {}

            # 方法1: 使用PIL/Pillow (支持最多格式)
            if PIL_AVAILABLE and ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', 
                                         '.webp', '.tga', '.ico', '.pcx', '.ppm', '.pgm', 
                                         '.pbm', '.pnm', '.dds']:
                print(f"[ImageLoader] trying PIL for {image_path}")
                pixmap, metadata = self._load_with_pil(image_path)

            # 方法2: 使用OpenCV (支持HDR, EXR等)
            elif OPENCV_AVAILABLE and ext in ['.hdr', '.exr', '.pic', '.pfm']:
                print(f"[ImageLoader] trying OpenCV for {image_path}")
                pixmap, metadata = self._load_with_opencv(image_path)

            # 方法3: 使用imageio (支持科学格式)
            elif IMAGEIO_AVAILABLE:
                print(f"[ImageLoader] trying imageio for {image_path}")
                pixmap, metadata = self._load_with_imageio(image_path)

            # 方法4: 尝试Qt原生加载
            if not pixmap:
                print(f"[ImageLoader] falling back to Qt for {image_path}")
                pixmap, metadata = self._load_with_qt(image_path)

            if not pixmap:
                print(f"[ImageLoader] load_image result: pixmap is None for {image_path}")
            else:
                print(f"[ImageLoader] load_image success: {image_path} size={pixmap.width()}x{pixmap.height()}")

            return pixmap, metadata

        except Exception as e:
            print(f"加载图片失败 {image_path}: {e}")
            return None, {}
    
    def _load_with_pil(self, image_path):
        """使用PIL加载图片"""
        try:
            img = Image.open(image_path)
            
            # 获取元数据
            metadata = {
                'format': img.format,
                'mode': img.mode,
                'size': f"{img.size[0]} x {img.size[1]}",
                'width': img.size[0],
                'height': img.size[1],
            }
            
            # 如果是16位或HDR图像，需要转换
            if img.mode in ['I', 'F']:
                # 归一化到0-255
                img_array = np.array(img)
                img_array = ((img_array - img_array.min()) / 
                            (img_array.max() - img_array.min()) * 255).astype(np.uint8)
                img = Image.fromarray(img_array)
                
            # 转换为RGB模式
            if img.mode not in ['RGB', 'RGBA']:
                img = img.convert('RGB')
            
            # 创建缩略图
            img.thumbnail((self.thumbnail_size, self.thumbnail_size), Image.Resampling.LANCZOS)
            
            # 转换为QPixmap
            if img.mode == 'RGBA':
                qimage = ImageQt.ImageQt(img)
            else:
                qimage = ImageQt.ImageQt(img)
                
            pixmap = QPixmap.fromImage(qimage)
            
            return pixmap, metadata
            
        except Exception as e:
            print(f"PIL加载失败 {image_path}: {e}")
            return None, {}
    
    def _load_with_opencv(self, image_path):
        """使用OpenCV加载HDR/EXR等格式"""
        try:
            # 读取图片
            img = cv2.imread(image_path, cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR)
            
            if img is None:
                return None, {}
            
            # 获取元数据
            metadata = {
                'format': Path(image_path).suffix.upper()[1:],
                'dtype': str(img.dtype),
                'size': f"{img.shape[1]} x {img.shape[0]}",
                'width': img.shape[1],
                'height': img.shape[0],
                'channels': img.shape[2] if len(img.shape) > 2 else 1,
            }
            
            # 如果是HDR/EXR，需要色调映射
            if img.dtype == np.float32:
                # Reinhard色调映射
                img = cv2.createTonemapReinhard(1.0, 0, 0, 0).process(img)
                img = np.clip(img * 255, 0, 255).astype(np.uint8)
            elif img.dtype == np.uint16:
                # 16位转8位
                img = (img / 256).astype(np.uint8)
            
            # BGR转RGB
            if len(img.shape) == 3 and img.shape[2] == 3:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # 创建缩略图
            h, w = img.shape[:2]
            scale = min(self.thumbnail_size / w, self.thumbnail_size / h)
            new_w, new_h = int(w * scale), int(h * scale)
            img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
            
            # 转换为QPixmap
            height, width = img.shape[:2]
            if len(img.shape) == 2:
                qimage = QImage(img.data, width, height, width, QImage.Format_Grayscale8)
            else:
                bytes_per_line = 3 * width
                qimage = QImage(img.data, width, height, bytes_per_line, QImage.Format_RGB888)
            
            pixmap = QPixmap.fromImage(qimage)
            
            return pixmap, metadata
            
        except Exception as e:
            print(f"OpenCV加载失败 {image_path}: {e}")
            return None, {}
    
    def _load_with_imageio(self, image_path):
        """使用imageio加载图片"""
        try:
            img = imageio.imread(image_path)
            
            # 获取元数据
            metadata = {
                'format': Path(image_path).suffix.upper()[1:],
                'dtype': str(img.dtype),
                'size': f"{img.shape[1]} x {img.shape[0]}",
                'width': img.shape[1],
                'height': img.shape[0],
            }
            
            # 转换为8位RGB
            if img.dtype == np.float32 or img.dtype == np.float64:
                img = np.clip(img * 255, 0, 255).astype(np.uint8)
            elif img.dtype == np.uint16:
                img = (img / 256).astype(np.uint8)
            
            # 确保是RGB格式
            if len(img.shape) == 2:
                img = np.stack([img] * 3, axis=-1)
            elif img.shape[2] == 4:
                img = img[:, :, :3]
            
            # 创建缩略图
            h, w = img.shape[:2]
            scale = min(self.thumbnail_size / w, self.thumbnail_size / h)
            new_w, new_h = int(w * scale), int(h * scale)
            img_pil = Image.fromarray(img)
            img_pil.thumbnail((new_w, new_h), Image.Resampling.LANCZOS)
            
            # 转换为QPixmap
            qimage = ImageQt.ImageQt(img_pil)
            pixmap = QPixmap.fromImage(qimage)
            
            return pixmap, metadata
            
        except Exception as e:
            print(f"imageio加载失败 {image_path}: {e}")
            return None, {}
    
    def _load_with_qt(self, image_path):
        """使用Qt原生方法加载"""
        try:
            pixmap = QPixmap(image_path)
            
            if pixmap.isNull():
                return None, {}
            
            # 获取元数据
            metadata = {
                'format': Path(image_path).suffix.upper()[1:],
                'size': f"{pixmap.width()} x {pixmap.height()}",
                'width': pixmap.width(),
                'height': pixmap.height(),
            }
            
            # 创建缩略图
            pixmap = pixmap.scaled(self.thumbnail_size, self.thumbnail_size, 
                                  Qt.KeepAspectRatio, Qt.SmoothTransformation)
            
            return pixmap, metadata
            
        except Exception as e:
            print(f"Qt加载失败 {image_path}: {e}")
            return None, {}


class ImageThumbnail(QWidget):
    """图片缩略图组件"""
    clicked = Signal(str)  # 点击时发送图片路径
    
    def __init__(self, image_path, pixmap, metadata, cell_size=160):
        super().__init__()
        self.image_path = image_path
        self.metadata = metadata
        self.cell_size = cell_size
        self.setup_ui(pixmap)
        
    def setup_ui(self, pixmap):
        """设置界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setFixedSize(self.cell_size, self.cell_size)
        
        # 图片标签 - 使用统一背景并将传入 pixmap 绘制到该背景上，避免透明或边界产生白色条纹
        self.image_label = QLabel()
        # 保存原始pixmap用于后续按不同cell_size重绘
        self._orig_pixmap = pixmap
        composed = self._compose_thumbnail(pixmap, QSize(self.cell_size, self.cell_size))
        self.image_label.setPixmap(composed)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setFixedSize(self.cell_size, self.cell_size)
        self.image_label.setStyleSheet(f"""
            QLabel {{
                border: 2px solid #555;
                border-radius: 8px;
                background-color: transparent;
                padding: 0px;
            }}
            QLabel:hover {{
                border-color: #0078d4;
            }}
        """)
        
        # 在图片底部覆盖文件名和信息（半透明层），这样整个widget可以保持为正方形
        overlay_frame = QWidget()
        overlay_layout = QVBoxLayout(overlay_frame)
        overlay_layout.setContentsMargins(6, 6, 6, 6)
        overlay_layout.setSpacing(2)

        filename = Path(self.image_path).name
        if len(filename) > 18:
            filename = filename[:15] + "..."
        self.name_label = QLabel(filename)
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setStyleSheet("color: white; font-size: 11px; font-weight: bold;")
        self.name_label.setToolTip(Path(self.image_path).name)

        info_text = f"{self.metadata.get('size', 'N/A')} | {self.metadata.get('format', 'N/A')}"
        self.info_label = QLabel(info_text)
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("color: #b3d4ff; font-size: 9px;")

        overlay_layout.addStretch()
        overlay_layout.addWidget(self.name_label)
        overlay_layout.addWidget(self.info_label)
        overlay_frame.setAttribute(Qt.WA_TransparentForMouseEvents)
        overlay_frame.setStyleSheet("background: rgba(0,0,0,0.35); border-bottom-left-radius:8px; border-bottom-right-radius:8px;")

        # 使用stacked布局风格：image_label + overlay_frame
        container = QWidget()
        container.setFixedSize(self.cell_size, self.cell_size)
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        container_layout.addWidget(self.image_label)
        container_layout.addWidget(overlay_frame, 0, Qt.AlignBottom)

        layout.addWidget(container)
        
        # 设置鼠标样式
        self.setCursor(Qt.PointingHandCursor)
    
    def update_thumbnail(self, pixmap, metadata):
        """更新缩略图（用于虚拟滚动）"""
        self._orig_pixmap = pixmap
        composed = self._compose_thumbnail(pixmap, QSize(self.cell_size, self.cell_size))
        self.image_label.setPixmap(composed)
        self.metadata = metadata
        
        # 更新信息
        info_text = f"{metadata.get('size', 'N/A')} | {metadata.get('format', 'N/A')}"
        self.info_label.setText(info_text)
        
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.image_path)

    def _compose_thumbnail(self, pixmap: QPixmap, size: QSize) -> QPixmap:
        """将传入的 pixmap 居中缩放绘制到有暗色背景的 QPixmap 上，返回新的 QPixmap。"""
        w, h = size.width(), size.height()
        target = QPixmap(w, h)
        target.fill(Qt.transparent)

        # 使用深色背景填充，以避免透明区域显示为白色
        from PySide6.QtGui import QPainter, QColor
        painter = QPainter(target)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        bg = QColor(43, 43, 43)
        painter.fillRect(0, 0, w, h, bg)

        if pixmap and not pixmap.isNull():
            # 计算保持长宽比的缩放尺寸
            src_w = pixmap.width()
            src_h = pixmap.height()
            scale = min((w - 8) / src_w, (h - 32) / src_h)
            new_w = max(1, int(src_w * scale))
            new_h = max(1, int(src_h * scale))
            scaled = pixmap.scaled(new_w, new_h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            x = (w - new_w) // 2
            y = (h - new_h) // 2
            painter.drawPixmap(x, y, scaled)

        painter.end()
        return target

    def set_cell_size(self, cell_size: int):
        """调整该缩略图的方格大小并重绘内部内容"""
        try:
            self.cell_size = int(cell_size)
            self.setFixedSize(self.cell_size, self.cell_size)
            # update image label and recompose from original pixmap
            if hasattr(self, 'image_label'):
                self.image_label.setFixedSize(self.cell_size, self.cell_size)
                if hasattr(self, '_orig_pixmap') and self._orig_pixmap:
                    composed = self._compose_thumbnail(self._orig_pixmap, QSize(self.cell_size, self.cell_size))
                    self.image_label.setPixmap(composed)
        except Exception:
            pass


class ImageViewerTool(QWidget):
    """图片批量预览器工具"""
    
    # 支持的图片格式
    SUPPORTED_FORMATS = [
        # 常见格式
        '*.png', '*.jpg', '*.jpeg', '*.bmp', '*.gif', '*.webp',
        # 专业格式
        '*.tga', '*.tiff', '*.tif', 
        # HDR格式
        '*.hdr', '*.exr', '*.pic', '*.pfm',
        # 其他格式
        '*.ico', '*.pcx', '*.ppm', '*.pgm', '*.pbm', '*.pnm', '*.dds',
        '*.svg', '*.raw', '*.cr2', '*.nef', '*.arw',
    ]
    
    def __init__(self):
        super().__init__()
        self.current_folder = None
        self.image_paths = []  # 所有扫描到的图片路径
        self.all_image_paths = []  # 备份：用于搜索重置
        self.loaded_images = {}  # 路径 -> (pixmap, metadata)
        self.thumbnail_widgets = []  # 所有缩略图组件
        self.loader_worker = None
        self.channel_filter = 'RGBA'  # 当前通道: RGBA, R, G, B, A
        self.original_pixmap = None  # 保存原始图片
        self.current_preview_path = None
        self.current_metadata = {}
        
        # 虚拟滚动相关 - 使用QListWidget内置虚拟化
        from collections import OrderedDict
        self.thumbnail_cache = OrderedDict()  # LRU缓存已加载的缩略图
        self.max_cache_size = 500  # 最多缓存500个缩略图
        
        # 真正的虚拟滚动：只创建可见的项
        self.use_virtual_list = False  # 是否使用虚拟列表（大量图片时自动启用）
        self.virtual_threshold = 5000  # 超过5000张图片启用虚拟模式
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # 标题
        title = QLabel("📷 图片批量预览器")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: white;")
        layout.addWidget(title)
        
        # 说明文字
        desc = QLabel("支持TGA、HDR、EXR等多种图片格式，支持本地和网络文件夹")
        desc.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(desc)
        
        # 文件夹选择区域
        folder_frame = self._create_folder_selector()
        layout.addWidget(folder_frame)
        
        # 选项区域
        options_frame = self._create_options()
        layout.addWidget(options_frame)
        
        # 分割器：左边缩略图列表，右边大图预览
        splitter = QSplitter(Qt.Horizontal)
        
        # 左侧：缩略图网格
        self.thumbnail_scroll = self._create_thumbnail_area()
        splitter.addWidget(self.thumbnail_scroll)
        
        # 右侧：大图预览
        self.preview_area = self._create_preview_area()
        splitter.addWidget(self.preview_area)
        
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)
        
        layout.addWidget(splitter, 1)
        
        # 底部状态栏
        self.status_bar = self._create_status_bar()
        layout.addWidget(self.status_bar)
        
    def _create_folder_selector(self):
        """创建文件夹选择区域"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        
        layout = QHBoxLayout(frame)
        
        # 文件夹路径输入（支持网络路径）
        path_label = QLabel("文件夹路径:")
        path_label.setStyleSheet("color: white;")
        layout.addWidget(path_label)
        
        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText("输入本地路径或网络路径 (如: \\\\server\\share\\images)")
        self.folder_input.setStyleSheet("""
            QLineEdit {
                background-color: #1e1e1e;
                color: white;
                border: 2px solid #555;
                border-radius: 5px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #0078d4;
            }
        """)
        layout.addWidget(self.folder_input, 1)
        
        # 浏览按钮
        browse_btn = QPushButton("📁 浏览")
        browse_btn.setMinimumHeight(40)
        browse_btn.setMaximumHeight(48)
        browse_btn.setStyleSheet(self._get_button_style())
        browse_btn.clicked.connect(self.browse_folder)
        layout.addWidget(browse_btn)
        
        # 加载按钮
        self.load_btn = QPushButton("🔄 加载图片")
        self.load_btn.setMinimumHeight(40)
        self.load_btn.setMaximumHeight(48)
        self.load_btn.setStyleSheet(self._get_button_style("#0078d4", "#005a9e"))
        self.load_btn.clicked.connect(self.load_images)
        layout.addWidget(self.load_btn)
        
        return frame
    
    def _create_options(self):
        """创建选项区域"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        
        layout = QHBoxLayout(frame)
        
        # 缩略图大小
        size_label = QLabel("缩略图大小:")
        size_label.setStyleSheet("color: white;")
        layout.addWidget(size_label)
        
        self.thumbnail_size_spin = QSpinBox()
        self.thumbnail_size_spin.setRange(80, 300)
        self.thumbnail_size_spin.setValue(150)
        self.thumbnail_size_spin.setSuffix(" px")
        self.thumbnail_size_spin.setStyleSheet("""
            QSpinBox {
                background-color: #1e1e1e;
                color: white;
                border: 2px solid #555;
                border-radius: 5px;
                padding: 5px;
                min-width: 80px;
            }
        """)
        layout.addWidget(self.thumbnail_size_spin)
        
        # 递归子文件夹
        self.recursive_check = QCheckBox("包含子文件夹")
        self.recursive_check.setChecked(True)
        self.recursive_check.setStyleSheet("color: white;")
        layout.addWidget(self.recursive_check)
        
        # 格式过滤
        filter_label = QLabel("格式过滤:")
        filter_label.setStyleSheet("color: white;")
        layout.addWidget(filter_label)
        
        self.format_combo = QComboBox()
        self.format_combo.addItems([
            "全部格式",
            "常见格式 (PNG/JPG/BMP)",
            "专业格式 (TGA/TIFF)",
            "HDR格式 (HDR/EXR)",
            "自定义..."
        ])
        self.format_combo.setStyleSheet("""
            QComboBox {
                background-color: #1e1e1e;
                color: white;
                border: 2px solid #555;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        layout.addWidget(self.format_combo)
        
        # 文件名搜索
        search_label = QLabel("🔍 搜索:")
        search_label.setStyleSheet("color: white;")
        layout.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入文件名过滤...")
        self.search_input.setClearButtonEnabled(True)  # 添加清除按钮
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: #1e1e1e;
                color: white;
                border: 2px solid #555;
                border-radius: 5px;
                padding: 5px;
                min-width: 180px;
            }
            QLineEdit:focus {
                border-color: #0078d4;
            }
        """)
        self.search_input.textChanged.connect(self.filter_thumbnails)
        layout.addWidget(self.search_input)
        
        layout.addStretch()
        
        return frame
    
    def _create_thumbnail_area(self):
        """创建缩略图网格区域"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(False)  # 必须False，否则无法设置固定高度
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: #1e1e1e;
                border: 2px solid #555;
                border-radius: 10px;
            }
            QScrollBar:vertical {
                background-color: #2b2b2b;
                width: 14px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical {
                background-color: #555;
                border-radius: 7px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #0078d4;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        
        # 连接滚动信号
        scroll.verticalScrollBar().valueChanged.connect(self.on_scroll_changed)
        # 安装事件过滤器以监听视口尺寸变化，从而实现响应式重排
        scroll.viewport().installEventFilter(self)
        
        # 设置滚动模式为像素滚动（更平滑）
        scroll.verticalScrollBar().setSingleStep(20)
        
        # 容器widget
        container = QWidget()
        self.thumbnail_container = container
        self.thumbnail_layout = QGridLayout(container)
        self.thumbnail_layout.setSpacing(8)
        self.thumbnail_layout.setContentsMargins(8, 8, 8, 8)
        
        scroll.setWidget(container)
        
        return scroll

    def eventFilter(self, obj, event):
        """监听缩略图视口大小变化并触发重排"""
        try:
            if obj is self.thumbnail_scroll.viewport() and event.type() == QEvent.Resize:
                # 延迟一点以避免频繁重排
                QTimer.singleShot(80, self.relayout_thumbnails)
        except Exception:
            pass

        return super().eventFilter(obj, event)

    def relayout_thumbnails(self):
        """根据当前视口宽度重新计算列数并重新排列缩略图widgets（支持虚拟/正常两种模式）"""
        if not hasattr(self, 'thumbnail_widgets') or not self.thumbnail_widgets:
            return

        # 参考占位与边距计算每列宽度
        thumbnail_width = 170
        spacing = self.thumbnail_layout.spacing()
        viewport_w = self.thumbnail_scroll.viewport().width()
        cols = max(1, max(1, viewport_w // thumbnail_width))

        # 重新布局：移除所有widget再按新列添加
        # 保存顺序
        widgets = list(self.thumbnail_widgets)

        # 清空布局但不删除widgets
        while self.thumbnail_layout.count():
            item = self.thumbnail_layout.takeAt(0)
            # don't delete widget here

        # 重新添加
        # 计算单元格大小（保持方形）
        desired = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
        cols = max(1, viewport_w // max(1, desired))
        cell_size = max(80, (viewport_w - (cols + 1) * spacing) // max(1, cols))

        for idx, widget in enumerate(widgets):
            # update widget cell size if supported
            try:
                # enforce fixed size policy to avoid layout compression/overlap
                widget.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
                if hasattr(widget, 'set_cell_size'):
                    widget.set_cell_size(cell_size)
                else:
                    widget.setFixedSize(cell_size, cell_size)
            except Exception:
                pass

            row = idx // cols
            col = idx % cols
            self.thumbnail_layout.addWidget(widget, row, col)

        # 确保网格列宽/行高和容器尺寸正确，避免重叠
        # 设置每列最小宽度，行最小高度
        try:
            for c in range(cols):
                self.thumbnail_layout.setColumnMinimumWidth(c, cell_size)
            rows = (len(self.image_paths) + cols - 1) // cols
            for r in range(rows):
                # add spacing to row height to avoid vertical overlap in single-column layouts
                self.thumbnail_layout.setRowMinimumHeight(r, cell_size + spacing)

            # always adjust the container size to fit the grid (prevents compression/overlap)
            total_height = rows * (cell_size + spacing) + spacing
            container_width = max(self.thumbnail_scroll.viewport().width(), cols * (cell_size + spacing) + spacing)
            self.thumbnail_container.setFixedSize(container_width, total_height)
            # request geometry update
            self.thumbnail_container.updateGeometry()
            self.thumbnail_container.adjustSize()
        except Exception:
            pass
    
    def _create_preview_area(self):
        """创建大图预览区域"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border: 2px solid #555;
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 预览图片标签
        self.preview_label = QLabel("点击缩略图查看大图")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("""
            QLabel {
                color: #888;
                font-size: 16px;
                background-color: #2b2b2b;
                border-radius: 8px;
                padding: 20px;
                border: 2px dashed #555;
            }
        """)
        self.preview_label.setMinimumSize(400, 400)
        layout.addWidget(self.preview_label, 1)
        
        # 图片信息
        self.preview_info = QLabel("")
        self.preview_info.setStyleSheet("color: white; font-size: 12px; padding: 10px;")
        self.preview_info.setWordWrap(True)
        layout.addWidget(self.preview_info)
        
        # RGBA通道滤波按钮
        channel_frame = QFrame()
        channel_frame.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border-radius: 6px;
                padding: 8px;
            }
        """)
        channel_layout = QHBoxLayout(channel_frame)
        channel_layout.setContentsMargins(10, 8, 10, 8)
        channel_layout.setSpacing(8)
        
        channel_label = QLabel("🎨 通道:")
        channel_label.setStyleSheet("color: white; font-size: 13px; font-weight: bold;")
        channel_layout.addWidget(channel_label)
        
        # RGBA按钮
        self.channel_buttons = {}
        channel_configs = [
            ('RGBA', '全部', '#888888'),
            ('R', 'R', '#ff5555'),
            ('G', 'G', '#55ff55'),
            ('B', 'B', '#5555ff'),
            ('A', 'A', '#ffffff')
        ]
        
        for channel_id, label, color in channel_configs:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setChecked(channel_id == 'RGBA')
            btn.setMinimumSize(50, 36)
            btn.setMaximumSize(60, 40)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setProperty('channel_id', channel_id)  # 存储通道ID
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: #3a3a3a;
                    color: {color};
                    border: 2px solid #555;
                    border-radius: 6px;
                    font-size: 13px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: #4a4a4a;
                    border-color: {color};
                }}
                QPushButton:checked {{
                    background-color: {color};
                    color: black;
                    border-color: {color};
                }}
                QPushButton:disabled {{
                    background-color: #2a2a2a;
                    color: #444;
                    border-color: #333;
                }}
            """)
            # 使用专用的槽函数
            btn.clicked.connect(self.on_channel_button_clicked)
            btn.setEnabled(False)
            self.channel_buttons[channel_id] = btn
            channel_layout.addWidget(btn)
            print(f"创建通道按钮: {channel_id} ({label})")
        
        print(f"总共创建了 {len(self.channel_buttons)} 个通道按钮")
        channel_layout.addStretch()
        layout.addWidget(channel_frame)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        
        self.open_folder_btn = QPushButton("📂 打开所在文件夹")
        self.open_folder_btn.setMinimumHeight(40)
        self.open_folder_btn.setMaximumHeight(48)
        self.open_folder_btn.setStyleSheet(self._get_button_style())
        self.open_folder_btn.clicked.connect(self.open_in_folder)
        self.open_folder_btn.setEnabled(False)
        btn_layout.addWidget(self.open_folder_btn)
        
        self.copy_path_btn = QPushButton("📋 复制路径")
        self.copy_path_btn.setMinimumHeight(40)
        self.copy_path_btn.setMaximumHeight(48)
        self.copy_path_btn.setStyleSheet(self._get_button_style())
        self.copy_path_btn.clicked.connect(self.copy_path)
        self.copy_path_btn.setEnabled(False)
        btn_layout.addWidget(self.copy_path_btn)
        
        layout.addLayout(btn_layout)
        
        return frame
    
    def _create_status_bar(self):
        """创建状态栏"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border-radius: 5px;
                padding: 8px;
            }
        """)
        
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(10, 5, 10, 5)
        
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #0078d4; font-size: 13px; font-weight: bold;")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximumWidth(200)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #555;
                border-radius: 5px;
                background-color: #1e1e1e;
                color: white;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #0078d4;
            }
        """)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        return frame
    
    def _get_button_style(self, bg_color="#3a3a3a", hover_color="#4a4a4a"):
        """获取按钮样式"""
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                background-color: #2a2a2a;
            }}
            QPushButton:disabled {{
                background-color: #2a2a2a;
                color: #666;
            }}
        """
    
    def browse_folder(self):
        """浏览文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择图片文件夹")
        if folder:
            self.folder_input.setText(folder)
    
    def load_images(self):
        """异步扫描文件夹（不阻塞UI）"""
        folder_path = self.folder_input.text().strip()
        
        if not folder_path:
            QMessageBox.warning(self, "警告", "请先选择或输入文件夹路径")
            return
        
        # 检查路径是否存在
        if not os.path.exists(folder_path):
            QMessageBox.warning(self, "警告", "文件夹路径不存在")
            return
        
        # 清空之前的数据
        self.clear_thumbnails()
        self.thumbnail_cache.clear()
        self.image_paths.clear()
        
        self.current_folder = folder_path
        self.load_btn.setEnabled(False)
        self.status_label.setText("正在扫描文件...")
        
        # 启动后台扫描线程
        self.start_async_scan(folder_path)
    
    def start_async_scan(self, folder_path):
        """启动异步扫描"""
        # 停止之前的扫描
        if hasattr(self, 'scan_worker') and self.scan_worker.isRunning():
            self.scan_worker.stop()
            self.scan_worker.wait()
        
        # 支持的图片格式
        image_extensions = [
            '.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.tif',
            '.webp', '.tga', '.hdr', '.exr', '.ico', '.dds', '.pcx',
            '.ppm', '.pgm', '.pbm', '.pnm', '.pic', '.pfm'
        ]
        
        recursive = self.recursive_check.isChecked()
        
        # 创建扫描线程
        self.scan_worker = FileScanWorker(folder_path, image_extensions, recursive)
        self.scan_worker.progress.connect(self.on_scan_progress)
        self.scan_worker.finished.connect(self.on_scan_finished)
        self.scan_worker.start()
    
    def on_scan_progress(self, count):
        """扫描进度更新"""
        self.status_label.setText(f"正在扫描... 已找到 {count} 个文件")
        QApplication.processEvents()  # 让UI响应
    
    def on_scan_finished(self, all_files):
        """扫描完成"""
        try:
            # 排序
            all_files.sort(key=lambda x: os.path.basename(x).lower())
            self.all_image_paths = all_files  # 保存完整列表
            self.image_paths = all_files  # 当前显示列表
            
            if not self.image_paths:
                QMessageBox.information(self, "提示", "文件夹中没有找到支持的图片文件")
                self.load_btn.setEnabled(True)
                self.status_label.setText("未找到图片")
                return
            
            import time
            scan_time = time.time()
            
            # 快速创建占位符（或启用虚拟模式）
            self.create_thumbnail_placeholders()
            
            self.load_btn.setEnabled(True)
            self.status_label.setText(f"就绪 - 共 {len(self.image_paths)} 张图片（滚动时自动加载）")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载失败: {str(e)}")
            self.load_btn.setEnabled(True)
            self.status_label.setText("加载失败")
        
    def scan_images(self, folder_path):
        self.image_paths.clear()
        
        # 获取图片文件列表
        self.image_paths = self.scan_images(folder_path)
        
        if not self.image_paths:
            QMessageBox.information(self, "提示", "文件夹中没有找到支持的图片文件")
            return
        
        # 更新状态
        self.status_label.setText(f"找到 {len(self.image_paths)} 张图片，正在加载...")
        self.load_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setMaximum(len(self.image_paths))
        self.progress_bar.setValue(0)
        
        # 启动异步加载
        self.start_loading()
    
    def scan_images(self, folder_path):
        """扫描文件夹获取所有图片文件"""
        image_files = []
        
        try:
            # 获取格式过滤
            formats = self.get_format_filter()
            
            if self.recursive_check.isChecked():
                # 递归扫描
                for root, dirs, files in os.walk(folder_path):
                    for file in files:
                        if self.match_format(file, formats):
                            image_files.append(os.path.join(root, file))
            else:
                # 只扫描当前目录
                for file in os.listdir(folder_path):
                    file_path = os.path.join(folder_path, file)
                    if os.path.isfile(file_path) and self.match_format(file, formats):
                        image_files.append(file_path)
            
            # 排序
            image_files.sort()
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"扫描文件夹时出错: {str(e)}")
            
        return image_files
    
    def get_format_filter(self):
        """获取格式过滤列表"""
        filter_type = self.format_combo.currentText()
        
        if filter_type == "常见格式 (PNG/JPG/BMP)":
            return ['.png', '.jpg', '.jpeg', '.bmp', '.gif']
        elif filter_type == "专业格式 (TGA/TIFF)":
            return ['.tga', '.tiff', '.tif']
        elif filter_type == "HDR格式 (HDR/EXR)":
            return ['.hdr', '.exr', '.pic', '.pfm']
        else:
            # 全部格式
            return None
    
    def match_format(self, filename, formats):
        """检查文件是否匹配格式"""
        ext = Path(filename).suffix.lower()
        
        if formats is None:
            # 检查是否在支持的格式列表中
            for pattern in self.SUPPORTED_FORMATS:
                if ext == pattern.replace('*', ''):
                    return True
            return False
        else:
            return ext in formats
    
    def start_loading(self):
        """开始异步加载图片"""
        # 停止之前的加载任务
        if self.loader_worker and self.loader_worker.isRunning():
            self.loader_worker.stop()
            self.loader_worker.wait()
        
        # 创建新的加载线程
        self.loader_worker = ImageLoaderWorker()
        self.loader_worker.set_images(self.image_paths, self.thumbnail_size_spin.value())
        
        # 连接信号
        self.loader_worker.image_loaded.connect(self.on_image_loaded)
        self.loader_worker.progress.connect(self.on_loading_progress)
        self.loader_worker.error.connect(self.on_loading_error)
        self.loader_worker.finished.connect(self.on_loading_finished)
        
        # 启动加载
        self.loader_worker.start()
    
    def on_image_loaded(self, image_path, pixmap, metadata):
        """图片加载完成"""
        # 保存到缓存
        self.loaded_images[image_path] = (pixmap, metadata)
        
        # 添加缩略图到网格
        cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
        thumbnail = ImageThumbnail(image_path, pixmap, metadata, cell_size=cell_size)
        thumbnail.clicked.connect(self.show_preview)
        
        # 保存到列表用于搜索
        self.thumbnail_widgets.append(thumbnail)
        
        # 计算网格位置（根据实际缩略图大小动态计算）
        index = len(self.loaded_images) - 1
        thumbnail_width = 170  # 缩略图实际占用宽度（包括边距）
        cols = max(1, self.thumbnail_scroll.width() // thumbnail_width)
        row = index // cols
        col = index % cols
        
        self.thumbnail_layout.addWidget(thumbnail, row, col)
    
    def on_loading_progress(self, current, total):
        """更新加载进度"""
        self.progress_bar.setValue(current)
        self.status_label.setText(f"正在加载图片 {current}/{total}")
    
    def on_loading_error(self, image_path, error_msg):
        """加载错误"""
        print(f"加载失败 {image_path}: {error_msg}")
    
    def on_loading_finished(self):
        """加载完成"""
        self.load_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.status_label.setText(f"加载完成，共 {len(self.loaded_images)} 张图片")
    
    def create_thumbnail_placeholders(self):
        """快速创建缩略图占位符 - 对于超大量图片不创建widget，只记录路径"""
        import time
        start = time.time()
        
        # 如果图片数量超过阈值，只记录路径不创建widget
        if len(self.image_paths) > self.virtual_threshold:
            print(f"图片数量 {len(self.image_paths)} 超过 {self.virtual_threshold}，使用虚拟模式")
            self.use_virtual_list = True
            self.status_label.setText(f"已扫描 {len(self.image_paths)} 张图片，请滚动查看")
            
            # 设置容器的正确高度
            thumbnail_width = 170
            thumbnail_height = 220
            cols = max(1, self.thumbnail_scroll.width() // thumbnail_width)
            rows = (len(self.image_paths) + cols - 1) // cols
            
            # 设置容器高度为总行数*行高（固定宽度）
            total_height = rows * thumbnail_height + 16
            container_width = self.thumbnail_scroll.viewport().width()
            
            print(f"虚拟模式：列数={cols}, 行数={rows}, 容器尺寸={container_width}x{total_height}")
            
            # 必须先设置固定尺寸
            self.thumbnail_container.setFixedSize(container_width, total_height)
            
            print(f"设置后容器尺寸: {self.thumbnail_container.width()} x {self.thumbnail_container.height()}")
            
            # 只加载第一屏
            QTimer.singleShot(100, self.load_visible_thumbnails)
            return
        
        # 少于阈值：正常创建占位符
        cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
        placeholder_pixmap = QPixmap(cell_size, cell_size)
        placeholder_pixmap.fill(Qt.darkGray)
        
        thumbnail_width = 170
        cols = max(1, self.thumbnail_scroll.width() // thumbnail_width)
        
        # 每500个更新一次UI
        batch_size = 500
        for i, image_path in enumerate(self.image_paths):
            cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
            thumbnail = ImageThumbnail(image_path, placeholder_pixmap, {'size': '...', 'format': '...'}, cell_size=cell_size)
            thumbnail.clicked.connect(self.show_preview)
            self.thumbnail_widgets.append(thumbnail)
            
            row = i // cols
            col = i % cols
            self.thumbnail_layout.addWidget(thumbnail, row, col)
            
            # 批量更新UI
            if (i + 1) % batch_size == 0:
                self.status_label.setText(f"创建占位符: {i+1}/{len(self.image_paths)}")
                QApplication.processEvents()
        
        elapsed = time.time() - start
        print(f"创建 {len(self.image_paths)} 个占位符，耗时 {elapsed:.2f} 秒")
        
        # 开始加载可见的缩略图
        # 确保容器尺寸匹配网格内容，这样 QScrollArea 能正确显示子项
        try:
            cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
            cols = max(1, self.thumbnail_scroll.viewport().width() // max(1, cell_size))
            rows = (len(self.image_paths) + cols - 1) // cols
            total_height = rows * cell_size + 16
            container_width = max(self.thumbnail_scroll.viewport().width(), cols * cell_size)
            self.thumbnail_container.setFixedSize(container_width, total_height)
            print(f"设置容器固定尺寸: {container_width} x {total_height}")
        except Exception:
            pass

        QTimer.singleShot(100, self.load_visible_thumbnails)
    
    def load_visible_thumbnails(self):
        """加载当前可见的缩略图（虚拟模式或正常模式）"""
        print(f"\n=== load_visible_thumbnails 被调用 ===")
        
        if not self.image_paths:
            print("image_paths为空，退出")
            return
        
        print(f"图片总数: {len(self.image_paths)}, widgets总数: {len(self.thumbnail_widgets)}")
        
        # 使用方形单元格尺寸
        cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
        thumbnail_width = cell_size
        thumbnail_height = cell_size
        cols = max(1, self.thumbnail_scroll.width() // max(1, thumbnail_width))
        
        scroll_area = self.thumbnail_scroll
        scroll_value = scroll_area.verticalScrollBar().value()
        scroll_max = scroll_area.verticalScrollBar().maximum()
        viewport_height = scroll_area.viewport().height()
        
        print(f"滚动条: 当前={scroll_value}, 最大={scroll_max}, 视口高度={viewport_height}")
        print(f"容器尺寸: {self.thumbnail_container.width()} x {self.thumbnail_container.height()}")
        
        first_visible_row = max(0, scroll_value // thumbnail_height)
        last_visible_row = min(
            (scroll_value + viewport_height) // thumbnail_height + 1,
            (len(self.image_paths) + cols - 1) // cols
        )
        
        # 预加载2行
        preload_rows = 2
        first_load_row = max(0, first_visible_row - preload_rows)
        last_load_row = min(
            last_visible_row + preload_rows,
            (len(self.image_paths) + cols - 1) // cols
        )
        
        first_idx = first_load_row * cols
        last_idx = min(last_load_row * cols, len(self.image_paths))
        
        print(f"加载范围: {first_idx} - {last_idx}, 可见行: {first_visible_row} - {last_visible_row}, 列数: {cols}")
        
        # 虚拟模式：动态创建/销毁widget
        if self.use_virtual_list:
            print("使用虚拟模式")
            self.load_virtual_range(first_idx, last_idx, cols)
        else:
            print("使用正常模式")
            # 正常模式：只加载图片数据
            load_count = 0
            for i in range(first_idx, last_idx):
                if i < len(self.image_paths):
                    image_path = self.image_paths[i]
                    if image_path not in self.thumbnail_cache:
                        self.load_single_thumbnail(i, image_path)
                        load_count += 1
                        # 每次最多加载30个，避免卡顿
                        if load_count >= 30:
                            # 如果还有未加载的，下次滚动继续加载
                            print(f"本次加载30个，剩余 {last_idx - i - 1} 个待加载")
                            break
            
            if load_count > 0:
                print(f"已加载 {load_count} 个缩略图，缓存总数: {len(self.thumbnail_cache)}")
            else:
                print(f"无需加载（已在缓存中），缓存总数: {len(self.thumbnail_cache)}")
    
    def load_single_thumbnail(self, index, image_path):
        """加载单个缩略图"""
        try:
            print(f"正在加载缩略图 [{index}]: {Path(image_path).name}")
            
            # 使用已有的加载器
            loader = ImageLoaderWorker()
            loader.thumbnail_size = 160
            pixmap, metadata = loader.load_image(image_path)
            
            if pixmap:
                # LRU缓存管理
                self.thumbnail_cache[image_path] = (pixmap, metadata)
                
                # 如果缓存超过限制，删除最旧的
                if len(self.thumbnail_cache) > self.max_cache_size:
                    # 删除最早添加的项（OrderedDict的第一个）
                    self.thumbnail_cache.popitem(last=False)
                
                # 更新缩略图
                if index < len(self.thumbnail_widgets):
                    widget = self.thumbnail_widgets[index]
                    widget.update_thumbnail(pixmap, metadata)
                    print(f"✓ 更新缩略图 [{index}] 成功")
                else:
                    print(f"✗ 索引 {index} 超出范围，widgets总数: {len(self.thumbnail_widgets)}")
            else:
                print(f"✗ 加载失败，pixmap为空")
        except Exception as e:
            print(f"✗ 加载缩略图失败 {image_path}: {e}")
    
    def on_scroll_changed(self, value):
        """滚动条变化时加载新的可见缩略图"""
        print(f"滚动到: {value}")
        
        # 延迟加载，避免滚动时频繁加载
        if hasattr(self, 'scroll_timer'):
            self.scroll_timer.stop()
        else:
            self.scroll_timer = QTimer()
            self.scroll_timer.setSingleShot(True)
            self.scroll_timer.timeout.connect(self.load_visible_thumbnails)
        
        self.scroll_timer.start(50)  # 50ms延迟（更流畅）
    
    def load_virtual_range(self, first_idx, last_idx, cols):
        """虚拟模式：只创建可见范围的widget"""
        print(f"load_virtual_range: 创建 {first_idx} 到 {last_idx} 的widget")
        
        # 清理所有现有widget（简化逻辑）
        for widget in self.thumbnail_widgets:
            self.thumbnail_layout.removeWidget(widget)
            widget.deleteLater()
        self.thumbnail_widgets.clear()
        
        # 创建占位符pixmap
        cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
        placeholder_pixmap = QPixmap(cell_size, cell_size)
        placeholder_pixmap.fill(Qt.darkGray)
        
        # 创建可见范围的widget
        load_count = 0
        for i in range(first_idx, last_idx):
            if i >= len(self.image_paths):
                break
                
            image_path = self.image_paths[i]
            
            # 检查缓存
            if image_path in self.thumbnail_cache:
                pixmap, metadata = self.thumbnail_cache[image_path]
            else:
                pixmap, metadata = placeholder_pixmap, {'size': '...', 'format': '...'}
            
            # 创建widget
            cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
            thumbnail = ImageThumbnail(image_path, pixmap, metadata, cell_size=cell_size)
            thumbnail.clicked.connect(self.show_preview)
            self.thumbnail_widgets.append(thumbnail)
            
            # 计算网格位置
            row = i // cols
            col = i % cols
            self.thumbnail_layout.addWidget(thumbnail, row, col)
            
            # 如果是占位符，异步加载真实图片
            if image_path not in self.thumbnail_cache:
                self.load_single_thumbnail_async(i - first_idx, image_path)
                load_count += 1
                if load_count >= 30:
                    break
        
        print(f"创建了 {len(self.thumbnail_widgets)} 个widget，开始加载 {load_count} 个缩略图")
    
    def load_single_thumbnail_async(self, widget_index, image_path):
        """异步加载单个缩略图（用于虚拟模式）"""
        try:
            print(f"[AsyncLoad] start loading async thumbnail for {image_path} (widget_index={widget_index})")
            loader = ImageLoaderWorker()
            loader.thumbnail_size = 160
            pixmap, metadata = loader.load_image(image_path)

            print(f"[AsyncLoad] loader returned pixmap={bool(pixmap)} for {image_path}")

            if pixmap:
                # 添加到缓存
                self.thumbnail_cache[image_path] = (pixmap, metadata)
                if len(self.thumbnail_cache) > self.max_cache_size:
                    self.thumbnail_cache.popitem(last=False)

                # 更新widget
                if widget_index < len(self.thumbnail_widgets):
                    widget = self.thumbnail_widgets[widget_index]
                    print(f"[AsyncLoad] updating widget {widget_index} with image {image_path}")
                    widget.update_thumbnail(pixmap, metadata)
        except Exception as e:
            print(f"异步加载失败 {image_path}: {e}")
    
    def clear_thumbnails(self):
        """清空缩略图"""
        while self.thumbnail_layout.count():
            item = self.thumbnail_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.thumbnail_widgets.clear()
    
    def show_preview(self, image_path):
        """显示大图预览"""
        try:
            # 加载完整图片
            pixmap, metadata = self.load_full_image(image_path)
            
            if pixmap:
                # 保存原始图片
                self.original_pixmap = pixmap
                self.current_preview_path = image_path
                self.current_metadata = metadata
                
                # 应用当前通道滤波
                filtered_pixmap = self.apply_channel_filter(pixmap)
                
                # 缩放到预览区域大小
                scaled_pixmap = filtered_pixmap.scaled(
                    self.preview_label.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.preview_label.setPixmap(scaled_pixmap)
                
                # 显示信息
                info_text = f"<b>文件名:</b> {Path(image_path).name}<br>"
                info_text += f"<b>路径:</b> {image_path}<br>"
                info_text += f"<b>尺寸:</b> {metadata.get('size', 'N/A')}<br>"
                info_text += f"<b>格式:</b> {metadata.get('format', 'N/A')}<br>"
                if 'mode' in metadata:
                    info_text += f"<b>模式:</b> {metadata['mode']}<br>"
                if 'dtype' in metadata:
                    info_text += f"<b>数据类型:</b> {metadata['dtype']}<br>"
                
                self.preview_info.setText(info_text)
                
                # 启用通道按钮（如果图片有对应通道）
                has_alpha = metadata.get('mode') in ['RGBA', 'LA', 'PA'] if 'mode' in metadata else False
                print(f"图片模式: {metadata.get('mode', 'Unknown')}, 有Alpha通道: {has_alpha}")
                for channel_id, btn in self.channel_buttons.items():
                    if channel_id == 'A':
                        btn.setEnabled(has_alpha)
                        print(f"  {channel_id}按钮: {'启用' if has_alpha else '禁用'}")
                    else:
                        btn.setEnabled(True)
                        print(f"  {channel_id}按钮: 启用")
                
                # 启用操作按钮
                self.open_folder_btn.setEnabled(True)
                self.copy_path_btn.setEnabled(True)
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"预览图片失败: {str(e)}")
    
    def load_full_image(self, image_path):
        """加载完整大小的图片"""
        # 使用与缩略图相同的加载方法，但不限制大小
        loader = ImageLoaderWorker()
        loader.thumbnail_size = 2000  # 设置较大的尺寸
        return loader.load_image(image_path)
    
    def open_in_folder(self):
        """在文件管理器中打开"""
        if hasattr(self, 'current_preview_path'):
            folder = str(Path(self.current_preview_path).parent)
            if sys.platform == 'win32':
                os.system(f'explorer /select,"{self.current_preview_path}"')
            elif sys.platform == 'darwin':
                os.system(f'open -R "{self.current_preview_path}"')
            else:
                os.system(f'xdg-open "{folder}"')
    
    def copy_path(self):
        """复制路径到剪贴板"""
        if hasattr(self, 'current_preview_path'):
            from PySide6.QtWidgets import QApplication
            clipboard = QApplication.clipboard()
            clipboard.setText(self.current_preview_path)
            self.status_label.setText("路径已复制到剪贴板")
            
            # 3秒后恢复状态文本
            QTimer.singleShot(3000, lambda: self.status_label.setText(
                f"加载完成，共 {len(self.loaded_images)} 张图片"))
    
    def on_channel_button_clicked(self):
        """通道按钮点击处理"""
        sender = self.sender()
        if sender:
            channel_id = sender.property('channel_id')
            print(f"按钮被点击: {channel_id}")
            self.set_channel_filter(channel_id)
    
    def set_channel_filter(self, channel):
        """设置通道滤波"""
        print(f"设置通道滤波: {channel}")
        self.channel_filter = channel
        
        # 更新按钮状态
        for channel_id, btn in self.channel_buttons.items():
            btn.setChecked(channel_id == channel)
        
        # 如果有预览图片，重新应用滤波
        if self.original_pixmap:
            print(f"应用滤波到图片: {self.current_preview_path}")
            filtered_pixmap = self.apply_channel_filter(self.original_pixmap)
            scaled_pixmap = filtered_pixmap.scaled(
                self.preview_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.preview_label.setPixmap(scaled_pixmap)
            print("滤波应用完成")
        else:
            print("警告: 没有原始图片，无法应用滤波")
    
    def apply_channel_filter(self, pixmap):
        """应用通道滤波到图片 - 参考RenderDoc的实现思路，显示为灰度图"""
        if self.channel_filter == 'RGBA':
            return pixmap
        
        try:
            # 转换QPixmap到QImage
            image = pixmap.toImage()
            
            # 确保转换为RGBA8888格式
            if image.format() != QImage.Format_RGBA8888:
                image = image.convertToFormat(QImage.Format_RGBA8888)
            
            width = image.width()
            height = image.height()
            
            print(f"开始应用{self.channel_filter}通道滤波: {width}x{height}")
            
            # 检查依赖
            if not NUMPY_AVAILABLE:
                print("错误: numpy未安装，无法进行通道滤波")
                return pixmap
            
            # 获取图像数据指针
            ptr = image.constBits()
            if ptr is None:
                print("错误: 无法获取图像数据")
                return pixmap
            
            # 转换为numpy数组（兼容不同Qt版本）
            try:
                # 尝试新版本方法
                if hasattr(ptr, 'tobytes'):
                    buffer = ptr.tobytes()
                elif hasattr(ptr, 'asstring'):
                    buffer = ptr.asstring(width * height * 4)
                else:
                    # 使用memoryview
                    buffer = bytes(ptr)
            except Exception as e:
                print(f"数据转换错误: {e}")
                # 尝试其他方法
                try:
                    import sip
                    buffer = sip.unwrapinstance(ptr)
                except:
                    buffer = bytes(ptr[:width * height * 4])
            
            arr = np.frombuffer(buffer, dtype=np.uint8).reshape((height, width, 4))
            
            # 创建副本用于修改
            filtered = arr.copy()
            
            # 应用通道滤波 - RenderDoc风格：显示为灰度图
            if self.channel_filter == 'R':
                # 红色通道：R值作为灰度显示
                r_channel = filtered[:, :, 0].copy()
                filtered[:, :, 0] = r_channel  # R = R值
                filtered[:, :, 1] = r_channel  # G = R值（灰度）
                filtered[:, :, 2] = r_channel  # B = R值（灰度）
                filtered[:, :, 3] = 255        # A = 完全不透明
                print("应用红色通道滤波（灰度显示）")
                
            elif self.channel_filter == 'G':
                # 绿色通道：G值作为灰度显示
                g_channel = filtered[:, :, 1].copy()
                filtered[:, :, 0] = g_channel  # R = G值（灰度）
                filtered[:, :, 1] = g_channel  # G = G值
                filtered[:, :, 2] = g_channel  # B = G值（灰度）
                filtered[:, :, 3] = 255        # A = 完全不透明
                print("应用绿色通道滤波（灰度显示）")
                
            elif self.channel_filter == 'B':
                # 蓝色通道：B值作为灰度显示
                b_channel = filtered[:, :, 2].copy()
                filtered[:, :, 0] = b_channel  # R = B值（灰度）
                filtered[:, :, 1] = b_channel  # G = B值（灰度）
                filtered[:, :, 2] = b_channel  # B = B值
                filtered[:, :, 3] = 255        # A = 完全不透明
                print("应用蓝色通道滤波（灰度显示）")
                
            elif self.channel_filter == 'A':
                # Alpha通道：Alpha值作为灰度显示
                alpha = filtered[:, :, 3].copy()
                filtered[:, :, 0] = alpha  # R = Alpha值（灰度）
                filtered[:, :, 1] = alpha  # G = Alpha值（灰度）
                filtered[:, :, 2] = alpha  # B = Alpha值（灰度）
                filtered[:, :, 3] = 255    # A = 完全不透明
                print("应用Alpha通道滤波（灰度显示）")
            
            # 确保数据连续
            filtered = np.ascontiguousarray(filtered)
            
            # 创建新的QImage
            bytes_per_line = 4 * width
            result_image = QImage(
                filtered.tobytes(),
                width,
                height,
                bytes_per_line,
                QImage.Format_RGBA8888
            )
            
            # 必须复制，否则数据会失效
            result_image = result_image.copy()
            
            print(f"通道滤波完成: {self.channel_filter}（灰度显示）")
            return QPixmap.fromImage(result_image)
            
        except Exception as e:
            print(f"通道滤波错误: {e}")
            import traceback
            traceback.print_exc()
            return pixmap
    
    def filter_thumbnails(self):
        """根据搜索框内容过滤缩略图 - Windows文件浏览器风格"""
        search_text = self.search_input.text().lower().strip()
        
        if not self.all_image_paths:
            return
        
        # 清空当前显示
        self.clear_thumbnails()
        self.thumbnail_cache.clear()
        
        if not search_text:
            # 搜索框为空：显示所有图片
            self.image_paths = self.all_image_paths.copy()
        else:
            # 过滤路径列表
            self.image_paths = [
                path for path in self.all_image_paths
                if search_text in Path(path).name.lower()
            ]
        
        # 重新创建占位符
        if self.image_paths:
            self.create_thumbnail_placeholders()
            self.status_label.setText(f"找到 {len(self.image_paths)} 张匹配图片（共 {len(self.all_image_paths)} 张）")
            
            # 加载可见缩略图
            QTimer.singleShot(100, self.load_visible_thumbnails)
        else:
            self.status_label.setText(f"未找到匹配的图片（共 {len(self.all_image_paths)} 张）")
