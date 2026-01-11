from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QPushButton, QListWidget, QListWidgetItem,
                                QFileDialog, QScrollArea, QGridLayout, QProgressBar,
                                QMessageBox, QComboBox, QSpinBox, QCheckBox, QLineEdit,
                                QSplitter, QApplication, QListView, QStyledItemDelegate)
from PySide6.QtCore import Qt, Signal, QThread, QSize, QTimer, QMutex, QWaitCondition, QEvent
from PySide6.QtWidgets import QSizePolicy
from PySide6.QtGui import QPixmap, QImage, QIcon, QColor, QStandardItemModel, QStandardItem
from pathlib import Path
import os
import sys
from collections import deque

# 导入Miku样式
try:
    from .miku_tool_style import MIKU_TOOL_STYLE
except ImportError:
    MIKU_TOOL_STYLE = ""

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


class SingleImageLoader(QThread):
    """单张图片异步加载线程"""
    loaded = Signal(int, QPixmap, dict)  # widget_index, pixmap, metadata
    
    def __init__(self, widget_index, image_path, thumbnail_size=160):
        super().__init__()
        self.widget_index = widget_index
        self.image_path = image_path
        self.thumbnail_size = thumbnail_size
        
    def run(self):
        """执行加载"""
        try:
            loader = ImageLoaderWorker()
            loader.thumbnail_size = self.thumbnail_size
            pixmap, metadata = loader.load_image(self.image_path)
            if pixmap:
                self.loaded.emit(self.widget_index, pixmap, metadata)
        except Exception as e:
            print(f"[SingleImageLoader] 加载失败 {self.image_path}: {e}")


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
        # 固定大小，不可拉伸（像RenderDoc一样）
        self.setFixedSize(self.cell_size, self.cell_size)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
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
        try:
            print(f"[UpdateThumb] Updating thumbnail for {self.image_path}, pixmap valid={not pixmap.isNull()}")
            self._orig_pixmap = pixmap
            composed = self._compose_thumbnail(pixmap, QSize(self.cell_size, self.cell_size))
            self.image_label.setPixmap(composed)
            self.metadata = metadata
            
            # 更新信息
            info_text = f"{metadata.get('size', 'N/A')} | {metadata.get('format', 'N/A')}"
            self.info_label.setText(info_text)
            
            # 强制重绘 - 确保立即显示
            self.image_label.repaint()
            self.repaint()
            QApplication.processEvents()  # 强制处理事件
            
            print(f"[UpdateThumb] Update complete for {Path(self.image_path).name}, visible={self.isVisible()}, size={self.size().width()}x{self.size().height()}")
        except Exception as e:
            print(f"[UpdateThumb] ERROR updating thumbnail: {e}")
            import traceback
            traceback.print_exc()
        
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
        else:
            # 如果没有pixmap，绘制一个加载指示器
            painter.setPen(QColor(128, 128, 128))
            painter.drawText(target.rect(), Qt.AlignCenter, "Loading...")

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
        
        # 应用Miku赛博朋克样式
        self.setStyleSheet(MIKU_TOOL_STYLE)
        
        # 虚拟滚动相关 - 使用QListWidget内置虚拟化
        from collections import OrderedDict
        self.thumbnail_cache = OrderedDict()  # LRU缓存已加载的缩略图
        self.max_cache_size = 2000  # 增加缓存到2000个缩略图，支持快速滚动
        
        # 真正的虚拟滚动：只创建可见的项
        self.use_virtual_list = False  # 是否使用虚拟列表（大量图片时自动启用）
        self.virtual_threshold = 5000  # 超过5000张图片启用虚拟模式
        self._virtual_range = None  # 当前虚拟范围 (first_idx, last_idx)
        self._widget_index_map = {}  # 图片索引 -> widget的映射
        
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
        splitter.setHandleWidth(3)  # 设置拖动条宽度
        
        # 左侧：缩略图网格（QListView虚拟滚动）
        self.thumbnail_view = self._create_thumbnail_area()
        # 设置最小宽度确保能显示3列（约540px）
        self.thumbnail_view.setMinimumWidth(540)
        splitter.addWidget(self.thumbnail_view)
        
        # 右侧：大图预览
        self.preview_area = self._create_preview_area()
        # 设置预览区域的最小宽度
        self.preview_area.setMinimumWidth(400)
        splitter.addWidget(self.preview_area)
        
        # 设置拉伸因子：缩略图55, 预览45 (便于显示3列)
        splitter.setStretchFactor(0, 55)
        splitter.setStretchFactor(1, 45)
        # 防止左侧区域被完全折叠
        splitter.setCollapsible(0, False)
        splitter.setCollapsible(1, False)
        # 保存splitter引用，以便在需要时恢复比例
        self.main_splitter = splitter
        
        # 延迟设置初始尺寸，确保布局完成后再设置
        QTimer.singleShot(100, lambda: self._init_splitter_sizes())
        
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
        search_label = QLabel("搜索:")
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
        """创建缩略图网格区域 - 使用QListView原生虚拟滚动"""
        from PySide6.QtWidgets import QListView, QStyledItemDelegate
        from PySide6.QtGui import QStandardItemModel, QStandardItem
        from PySide6.QtCore import QSize
        
        # 使用QListView替代QScrollArea+QGridLayout
        self.thumbnail_view = QListView()
        self.thumbnail_view.setViewMode(QListView.IconMode)  # 图标模式（网格布局）
        self.thumbnail_view.setResizeMode(QListView.Adjust)  # 自动调整
        self.thumbnail_view.setUniformItemSizes(True)  # 所有item相同大小（性能优化）
        self.thumbnail_view.setSpacing(8)
        self.thumbnail_view.setWordWrap(True)
        self.thumbnail_view.setMovement(QListView.Static)  # 禁止拖动
        self.thumbnail_view.setSelectionMode(QListView.SingleSelection)
        self.thumbnail_view.setTextElideMode(Qt.ElideMiddle)  # 文本过长时中间省略
        
        # 设置样式
        self.thumbnail_view.setStyleSheet("""
            QListView {
                background-color: #1e1e1e;
                border: 2px solid #555;
                border-radius: 10px;
            }
            QListView::item {
                background-color: #2b2b2b;
                border: 2px solid #444;
                border-radius: 6px;
                padding: 5px;
            }
            QListView::item:hover {
                border-color: #0078d4;
                background-color: #333;
            }
            QListView::item:selected {
                border-color: #0078d4;
                background-color: #1e3a5f;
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
        """)
        
        # 创建Model
        self.thumbnail_model = QStandardItemModel()
        self.thumbnail_view.setModel(self.thumbnail_model)
        
        # 连接点击事件
        self.thumbnail_view.clicked.connect(self.on_thumbnail_clicked)
        
        return self.thumbnail_view
    
    def on_thumbnail_clicked(self, index):
        """缩略图点击事件"""
        try:
            item = self.thumbnail_model.itemFromIndex(index)
            if item:
                image_path = item.data(Qt.UserRole)
                self.show_preview(image_path)
        except Exception as e:
            print(f"点击缩略图失败: {e}")
    
    def on_listview_scrolled(self, value):
        """QListView滚动事件 - 延迟加载可见项"""
        print(f"[Scroll] 滚动条值变化: {value}")
        
        if hasattr(self, 'scroll_timer'):
            self.scroll_timer.stop()
        else:
            self.scroll_timer = QTimer(self)
            self.scroll_timer.setSingleShot(True)
            self.scroll_timer.timeout.connect(self.load_visible_items)
        
        self.scroll_timer.start(100)  # 减少到100ms，更快响应
    
    def load_visible_items(self):
        """加载当前可见的缩略图（QListView自动虚拟滚动）"""
        try:
            print(f"\n=== load_visible_items 被调用 ===")
            print(f"缓存数量: {len(self.thumbnail_cache)}")
            print(f"Model行数: {self.thumbnail_model.rowCount()}")
            
            # 获取可见范围
            rect = self.thumbnail_view.viewport().rect()
            print(f"视口矩形: {rect}")
            
            top_index = self.thumbnail_view.indexAt(rect.topLeft())
            bottom_index = self.thumbnail_view.indexAt(rect.bottomRight())
            
            print(f"顶部索引: valid={top_index.isValid()}, row={top_index.row() if top_index.isValid() else 'N/A'}")
            print(f"底部索引: valid={bottom_index.isValid()}, row={bottom_index.row() if bottom_index.isValid() else 'N/A'}")
            
            if not top_index.isValid() or not bottom_index.isValid():
                print("索引无效，尝试加载前100个item")
                # 如果没有可见索引，加载前面更多的items
                start_row = 0
                end_row = min(99, self.thumbnail_model.rowCount() - 1)
            else:
                start_row = top_index.row()
                end_row = bottom_index.row()
            
            # 预加载更多行
            preload = 50  # 增加预加载范围
            start_row = max(0, start_row - preload)
            end_row = min(self.thumbnail_model.rowCount() - 1, end_row + preload)
            
            print(f"加载范围: {start_row} 到 {end_row}")
            
            # 异步加载图片
            load_count = 0
            for row in range(start_row, end_row + 1):
                item = self.thumbnail_model.item(row)
                
                if row < 3:  # 只打印前3个的详细信息
                    print(f"  检查 row={row}, item={item is not None}")
                
                if item:
                    image_path = item.data(Qt.UserRole)
                    
                    if row < 3:
                        print(f"    image_path={image_path if image_path else 'None'}")
                        print(f"    在缓存中={image_path in self.thumbnail_cache if image_path else 'N/A'}")
                    
                    # 跳过已加载的
                    if image_path in self.thumbnail_cache:
                        continue
                    
                    # 限制并发加载数量
                    if load_count >= 100:  # 增加到100个并发
                        break
                    
                    # 异步加载
                    self.load_item_thumbnail_async(row, image_path)
                    load_count += 1
            
            print(f"  总共触发 {load_count} 个异步加载任务")
                
        except Exception as e:
            print(f"加载可见items失败: {e}")
    
    def load_item_thumbnail_async(self, row, image_path):
        """异步加载单个item的缩略图"""
        try:
            print(f"[LoadAsync] 启动加载 row={row}, path={os.path.basename(image_path)}")
            
            # 创建加载线程
            loader_thread = SingleImageLoader(row, image_path, 160)
            loader_thread.loaded.connect(self.on_item_thumbnail_loaded)
            
            # 清理回调
            def cleanup():
                if hasattr(self, '_loader_threads') and loader_thread in self._loader_threads:
                    self._loader_threads.remove(loader_thread)
            
            loader_thread.finished.connect(cleanup)
            
            # 保存线程引用
            if not hasattr(self, '_loader_threads'):
                self._loader_threads = []
            self._loader_threads.append(loader_thread)
            
            # 启动线程
            loader_thread.start()
            
        except Exception as e:
            print(f"启动异步加载失败 {image_path}: {e}")
    
    def on_item_thumbnail_loaded(self, row, pixmap, metadata):
        """item缩略图加载完成"""
        try:
            print(f"[OnLoaded] row={row}, pixmap isNull={pixmap.isNull() if pixmap else 'None'}")
            
            if pixmap and not pixmap.isNull():
                item = self.thumbnail_model.item(row)
                if item:
                    image_path = item.data(Qt.UserRole)
                    
                    # 更新icon
                    item.setIcon(QIcon(pixmap))
                    
                    # 更新tooltip
                    size_info = metadata.get('size', '未知')
                    format_info = metadata.get('format', '未知')
                    item.setToolTip(f"{os.path.basename(image_path)}\n{size_info}\n{format_info}")
                    
                    # 缓存
                    self.thumbnail_cache[image_path] = (pixmap, metadata)
                    
                    print(f"[OnLoaded] ✅ 成功更新 row={row}, icon已设置")
                else:
                    print(f"[OnLoaded] ❌ item is None for row={row}")
            else:
                print(f"[OnLoaded] ❌ pixmap 为空或null")
                    
        except Exception as e:
            import traceback
            print(f"更新item缩略图失败: {e}")
            traceback.print_exc()

    def eventFilter(self, obj, event):
        """监听viewport事件"""
        try:
            # QListView viewport的滚动事件
            if hasattr(self, 'thumbnail_view') and obj is self.thumbnail_view.viewport():
                # 监听Paint事件（表示viewport内容更新，可能是滚动导致的）
                if event.type() == QEvent.Paint:
                    # 延迟加载，避免在绘制时阻塞
                    if not hasattr(self, '_paint_load_timer'):
                        self._paint_load_timer = QTimer(self)
                        self._paint_load_timer.setSingleShot(True)
                        self._paint_load_timer.timeout.connect(self.load_visible_items)
                    
                    if not self._paint_load_timer.isActive():
                        self._paint_load_timer.start(200)
            
            # 旧的thumbnail_scroll viewport resize事件（如果还在使用）
            if hasattr(self, 'thumbnail_scroll') and obj is self.thumbnail_scroll.viewport() and event.type() == QEvent.Resize:
                # 延迟一点以避免频繁重排
                QTimer.singleShot(80, self.relayout_thumbnails)
                # 虚拟模式下，viewport宽度变化会改变列数，需要重新加载
                if self.use_virtual_list:
                    QTimer.singleShot(100, self.load_visible_thumbnails)
            
            # 预览标签resize事件
            elif obj is self.preview_label and event.type() == QEvent.Resize:
                # 当预览区域大小改变时，重新缩放当前图片
                if hasattr(self, 'original_pixmap') and self.original_pixmap:
                    # 延迟一点以获取正确的新尺寸
                    QTimer.singleShot(50, self.rescale_preview)
        except Exception as e:
            print(f"eventFilter错误: {e}")

        return super().eventFilter(obj, event)
    
    def rescale_preview(self):
        """重新缩放预览图片以适应新的预览区域大小"""
        try:
            if hasattr(self, 'original_pixmap') and self.original_pixmap:
                print("预览区域大小改变，重新缩放图片")
                filtered_pixmap = self.apply_channel_filter(self.original_pixmap)
                scaled_pixmap = self.scale_preview_pixmap(filtered_pixmap)
                self.preview_label.setPixmap(scaled_pixmap)
        except Exception as e:
            print(f"重新缩放预览图片失败: {e}")

    def relayout_thumbnails(self):
        """根据当前视口宽度重新计算列数并重新排列缩略图widgets（支持虚拟/正常两种模式）"""
        if not self.image_paths:
            return
        
        spacing = self.thumbnail_layout.spacing()
        viewport_w = self.thumbnail_scroll.viewport().width()
        desired = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
        cols = max(1, viewport_w // max(1, desired))
        cell_size = max(80, (viewport_w - (cols + 1) * spacing) // max(1, cols))
        
        print(f"relayout_thumbnails: viewport_w={viewport_w}, cols={cols}, cell_size={cell_size}")
        
        # 虚拟模式：清空并重新加载可见范围（避免位置错误）
        if self.use_virtual_list and hasattr(self, '_widget_index_map'):
            print(f"虚拟模式：清空所有widget并重新加载可见范围")
            
            # 清空所有现有widget
            for widget in list(self._widget_index_map.values()):
                self.thumbnail_layout.removeWidget(widget)
                if widget in self.thumbnail_widgets:
                    self.thumbnail_widgets.remove(widget)
                widget.deleteLater()
            
            self._widget_index_map.clear()
            self._virtual_range = None
            
            # 更新容器尺寸
            rows = (len(self.image_paths) + cols - 1) // cols
            total_height = rows * (cell_size + spacing) + spacing
            container_width = max(viewport_w, cols * (cell_size + spacing))
            self.thumbnail_container.setFixedSize(container_width, total_height)
            print(f"虚拟模式容器尺寸更新: {container_width}x{total_height}, 总行数={rows}, cell_size={cell_size}")
            
            # 强制更新几何信息
            self.thumbnail_container.updateGeometry()
            QApplication.processEvents()
            
            # 立即重新加载可见范围
            print("立即重新加载可见范围")
            QTimer.singleShot(10, self.load_visible_thumbnails)
            return
        
        # 虚拟模式：只重新布局可见的widget（旧代码，已废弃）
        if False and self.use_virtual_list and hasattr(self, '_widget_index_map'):
            print(f"虚拟模式重新布局: {len(self._widget_index_map)} 个widget")
            
            # 清空布局但不删除widgets
            while self.thumbnail_layout.count():
                item = self.thumbnail_layout.takeAt(0)
            
            # 重新布局_widget_index_map中的widget
            for image_idx, widget in self._widget_index_map.items():
                try:
                    widget.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
                    if hasattr(widget, 'set_cell_size'):
                        widget.set_cell_size(cell_size)
                    else:
                        widget.setFixedSize(cell_size, cell_size)
                    
                    # 根据图片索引计算网格位置
                    row = image_idx // cols
                    col = image_idx % cols
                    self.thumbnail_layout.addWidget(widget, row, col)
                except Exception as e:
                    print(f"重新布局widget {image_idx} 失败: {e}")
            
            # 更新容器尺寸 - 虚拟模式下必须使用全部图片数量来正确计算滚动条
            rows = (len(self.image_paths) + cols - 1) // cols
            total_height = rows * (cell_size + spacing) + spacing
            container_width = max(viewport_w, cols * (cell_size + spacing))
            self.thumbnail_container.setFixedSize(container_width, total_height)
            print(f"虚拟模式容器尺寸更新: {container_width}x{total_height}, 总行数={rows}, cell_size={cell_size}")
            
            # 强制更新几何信息和重绘
            self.thumbnail_container.updateGeometry()
            self.thumbnail_scroll.viewport().update()
            QApplication.processEvents()
            
            # 调试：检查第一个widget的位置
            if self._widget_index_map:
                first_idx = min(self._widget_index_map.keys())
                first_widget = self._widget_index_map[first_idx]
                print(f"[Relayout] 第一个widget[{first_idx}]重新布局后: pos={first_widget.pos()}, geometry={first_widget.geometry()}")
            
        # 正常模式：重新布局所有widget
        else:
            if not hasattr(self, 'thumbnail_widgets') or not self.thumbnail_widgets:
                return
            
            print(f"正常模式重新布局: {len(self.thumbnail_widgets)} 个widget")
            widgets = list(self.thumbnail_widgets)

            # 清空布局但不删除widgets
            while self.thumbnail_layout.count():
                item = self.thumbnail_layout.takeAt(0)

            # 重新添加
            for idx, widget in enumerate(widgets):
                try:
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

            # 更新容器尺寸
            rows = (len(self.image_paths) + cols - 1) // cols
            total_height = rows * (cell_size + spacing) + spacing
            container_width = max(viewport_w, cols * (cell_size + spacing))
            self.thumbnail_container.setFixedSize(container_width, total_height)
        
        # 强制更新
        self.thumbnail_container.updateGeometry()
        QApplication.processEvents()
    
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
        # 设置frame的尺寸策略，允许压缩但有最小尺寸
        frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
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
        # 设置一个较小的最小尺寸，避免挤压左侧缩略图区域
        self.preview_label.setMinimumSize(300, 300)
        self.preview_label.setScaledContents(False)  # 不自动拉伸，手动控制
        self.preview_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # 安装事件过滤器以监听尺寸变化
        self.preview_label.installEventFilter(self)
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
    
    def _init_splitter_sizes(self):
        """初始化splitter尺寸（在布局完成后调用）"""
        try:
            total_width = self.main_splitter.width()
            if total_width > 100:  # 确保已经有有效的宽度
                # 计算左边能容纳3列缩略图的宽度
                # 缩略图160 + 边距16 + 文字 = 约180px/列
                # 3列 = 540px，加上滚动条和边距 = 约580px
                desired_left_width = 580
                
                # 确保左边至少580px，右边至少400px
                if total_width >= 980:  # 足够宽
                    left_width = desired_left_width
                    right_width = total_width - left_width
                else:
                    # 窗口较小时，左边占55%确保3列
                    left_width = max(540, int(total_width * 0.55))
                    right_width = total_width - left_width
                
                self.main_splitter.setSizes([left_width, right_width])
                print(f"初始化splitter尺寸: 左={left_width}, 右={right_width}, 总={total_width} (目标3列)")
        except Exception as e:
            print(f"初始化splitter尺寸失败: {e}")
    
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
        
        print(f"[LoadImages] 开始加载文件夹: {folder_path}")
        
        # 清空之前的数据
        self.clear_thumbnails()
        self.image_paths.clear()
        
        print(f"[LoadImages] 清空完成，缓存数量: {len(self.thumbnail_cache)}")
        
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
        """扫描完成 - 使用QListView原生虚拟滚动"""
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
            
            # 清空旧数据
            print(f"[OnScanFinished] 清空前缓存数量: {len(self.thumbnail_cache)}")
            self.thumbnail_model.clear()
            self.thumbnail_cache.clear()
            print(f"[OnScanFinished] 清空后缓存数量: {len(self.thumbnail_cache)}")
            
            # 设置缩略图大小
            cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
            self.thumbnail_view.setIconSize(QSize(cell_size, cell_size))
            
            # 创建占位符item - QListView会自动虚拟滚动
            placeholder_pixmap = QPixmap(cell_size, cell_size)
            placeholder_pixmap.fill(QColor(60, 60, 60))
            placeholder_icon = QIcon(placeholder_pixmap)
            
            print(f"开始添加 {len(self.image_paths)} 个items到model...")
            
            for i, image_path in enumerate(self.image_paths):
                item = QStandardItem()
                item.setIcon(placeholder_icon)
                item.setText(os.path.basename(image_path))
                item.setData(image_path, Qt.UserRole)  # 存储完整路径
                item.setData(i, Qt.UserRole + 1)  # 存储索引
                item.setSizeHint(QSize(cell_size + 16, cell_size + 40))  # 包含文字高度
                self.thumbnail_model.appendRow(item)
                
                # 每1000个打印一次进度
                if (i + 1) % 1000 == 0:
                    print(f"  已添加 {i + 1}/{len(self.image_paths)} 个items")
                    QApplication.processEvents()  # 保持UI响应
            
            print(f"✅ 完成！Model中共有 {self.thumbnail_model.rowCount()} 个items")
            
            # 强制更新布局
            self.thumbnail_view.updateGeometry()
            QApplication.processEvents()
            
            # 连接滚动条信号
            scrollbar = self.thumbnail_view.verticalScrollBar()
            scrollbar.valueChanged.connect(self.on_thumbnail_scroll)
            print(f"[Setup] 滚动条已连接: max={scrollbar.maximum()}")
            
            # 立即加载第一屏可见的items
            QTimer.singleShot(100, self.load_visible_thumbnails_simple)
            
            self.load_btn.setEnabled(True)
            self.status_label.setText(f"就绪 - 共 {len(self.image_paths)} 张图片")
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "错误", f"加载失败: {str(e)}")
            self.load_btn.setEnabled(True)
            self.status_label.setText("加载失败")
    
    def on_thumbnail_scroll(self, value):
        """滚动条变化时触发加载"""
        # 延迟加载，避免滚动时频繁触发
        if not hasattr(self, '_scroll_load_timer'):
            self._scroll_load_timer = QTimer(self)
            self._scroll_load_timer.setSingleShot(True)
            self._scroll_load_timer.timeout.connect(self.load_visible_thumbnails_simple)
        
        self._scroll_load_timer.stop()
        self._scroll_load_timer.start(200)  # 200ms延迟
    
    def load_visible_thumbnails_simple(self):
        """简化版：加载可见的缩略图（类似文件管理器）"""
        try:
            # 计算可见范围 - 使用列数和行高
            cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
            spacing = 8
            viewport_width = self.thumbnail_view.viewport().width()
            viewport_height = self.thumbnail_view.viewport().height()
            
            # 计算列数
            item_width = cell_size + spacing + 16  # 包含文字和边距
            cols = max(1, viewport_width // item_width)
            
            # 计算行高
            item_height = cell_size + 40 + spacing  # 包含文字高度
            
            # 获取滚动位置
            scroll_value = self.thumbnail_view.verticalScrollBar().value()
            
            # 计算可见的行范围
            first_visible_row = max(0, scroll_value // item_height)
            visible_rows = (viewport_height // item_height) + 2  # 多加载2行
            last_visible_row = first_visible_row + visible_rows
            
            # 计算item索引范围
            start_idx = first_visible_row * cols
            end_idx = min(last_visible_row * cols, self.thumbnail_model.rowCount())
            
            print(f"\n[LoadVisible] 滚动位置={scroll_value}, 可见行={first_visible_row}-{last_visible_row}, 列数={cols}")
            print(f"[LoadVisible] 加载范围: {start_idx} 到 {end_idx}")
            
            # 加载可见范围的items
            load_count = 0
            for row in range(start_idx, end_idx):
                item = self.thumbnail_model.item(row)
                if item:
                    image_path = item.data(Qt.UserRole)
                    if image_path and image_path not in self.thumbnail_cache:
                        self.load_item_thumbnail_async(row, image_path)
                        load_count += 1
                        
                        # 限制并发数
                        if load_count >= 50:
                            break
            
            if load_count > 0:
                print(f"[LoadVisible] 启动 {load_count} 个加载任务")
                
        except Exception as e:
            import traceback
            print(f"加载可见缩略图失败: {e}")
            traceback.print_exc()
    
    def start_batch_loading(self):
        """批量加载缩略图 - 从头开始按批次加载"""
        print(f"\n=== 开始批量加载缩略图 ===")
        
        if not hasattr(self, '_batch_load_index'):
            self._batch_load_index = 0
        
        # 每批加载100个
        batch_size = 100
        start_idx = self._batch_load_index
        end_idx = min(start_idx + batch_size, self.thumbnail_model.rowCount())
        
        print(f"批次加载: {start_idx} 到 {end_idx}")
        
        for row in range(start_idx, end_idx):
            item = self.thumbnail_model.item(row)
            if item:
                image_path = item.data(Qt.UserRole)
                if image_path and image_path not in self.thumbnail_cache:
                    self.load_item_thumbnail_async(row, image_path)
        
        self._batch_load_index = end_idx
        
        # 如果还有更多，继续下一批
        if end_idx < self.thumbnail_model.rowCount():
            QTimer.singleShot(500, self.start_batch_loading)
            self.status_label.setText(f"正在加载缩略图 {end_idx}/{self.thumbnail_model.rowCount()}")
        else:
            print("批量加载完成")
            self.status_label.setText(f"就绪 - 共 {len(self.image_paths)} 张图片")
    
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
            # 重置虚拟模式状态
            self._virtual_range = None
            self._widget_index_map = {}
            self.status_label.setText(f"已扫描 {len(self.image_paths)} 张图片，请滚动查看")
            
            # 设置容器的正确高度（使用当前cell_size）
            cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
            cols = max(1, self.thumbnail_scroll.viewport().width() // cell_size)
            rows = (len(self.image_paths) + cols - 1) // cols
            
            # 设置容器高度为总行数*行高（考虑间距）
            spacing = self.thumbnail_layout.spacing()
            total_height = rows * (cell_size + spacing) + spacing
            container_width = self.thumbnail_scroll.viewport().width()
            
            print(f"虚拟模式：cell_size={cell_size}, spacing={spacing}, 列数={cols}, 行数={rows}, 容器尺寸={container_width}x{total_height}")
            
            # 必须先设置固定尺寸
            self.thumbnail_container.setFixedSize(container_width, total_height)
            
            print(f"设置后容器尺寸: {self.thumbnail_container.width()} x {self.thumbnail_container.height()}")
            
            # 只加载第一屏
            print(f"100ms后将调用load_visible_thumbnails加载第一屏...")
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
            spacing = self.thumbnail_layout.spacing()
            cols = max(1, self.thumbnail_scroll.viewport().width() // max(1, cell_size))
            rows = (len(self.image_paths) + cols - 1) // cols
            total_height = rows * (cell_size + spacing) + spacing
            container_width = max(self.thumbnail_scroll.viewport().width(), cols * (cell_size + spacing))
            self.thumbnail_container.setFixedSize(container_width, total_height)
            print(f"设置容器固定尺寸: {container_width} x {total_height} (spacing={spacing})")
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
        spacing = self.thumbnail_layout.spacing()
        row_height = cell_size + spacing  # 每行的实际高度（包括间距）
        cols = max(1, self.thumbnail_scroll.viewport().width() // max(1, cell_size))
        
        scroll_area = self.thumbnail_scroll
        scroll_value = scroll_area.verticalScrollBar().value()
        scroll_max = scroll_area.verticalScrollBar().maximum()
        viewport_height = scroll_area.viewport().height()
        
        print(f"滚动条: 当前={scroll_value}, 最大={scroll_max}, 视口高度={viewport_height}")
        print(f"容器尺寸: {self.thumbnail_container.width()} x {self.thumbnail_container.height()}")
        print(f"row_height={row_height} (cell_size={cell_size} + spacing={spacing})")
        
        first_visible_row = max(0, scroll_value // row_height)
        last_visible_row = min(
            (scroll_value + viewport_height) // row_height + 1,
            (len(self.image_paths) + cols - 1) // cols
        )
        
        # 预加载更多行以支持快速滚动
        preload_rows = 5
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
        print(f"滚动到: {value}, 正在加载可见缩略图...")
        
        # 延迟加载，避免滚动时频繁加载
        if hasattr(self, 'scroll_timer'):
            self.scroll_timer.stop()
        else:
            self.scroll_timer = QTimer(self)
            self.scroll_timer.setSingleShot(True)
            self.scroll_timer.timeout.connect(self.load_visible_thumbnails)
        
        self.scroll_timer.start(50)  # 50ms延迟（更快响应）
    
    def on_slider_released(self):
        """滚动条释放时立即加载（用于直接点击滚动条的情况）"""
        print("滚动条释放，立即加载可见缩略图")
        # 取消延迟定时器
        if hasattr(self, 'scroll_timer'):
            self.scroll_timer.stop()
        # 立即加载
        self.load_visible_thumbnails()
    
    def load_virtual_range(self, first_idx, last_idx, cols):
        """虚拟模式：只创建可见范围的widget（改进版：增量更新）"""
        print(f"load_virtual_range: 更新可见范围 {first_idx} 到 {last_idx}, cols={cols}")
        
        # 初始化
        if not hasattr(self, '_virtual_range') or self._virtual_range is None:
            print("初始化虚拟范围")
            for widget in self.thumbnail_widgets:
                self.thumbnail_layout.removeWidget(widget)
                widget.deleteLater()
            self.thumbnail_widgets.clear()
            self._virtual_range = (first_idx, last_idx)
            self._widget_index_map = {}
        else:
            old_first, old_last = self._virtual_range
            print(f"旧范围: {old_first}-{old_last}, 新范围: {first_idx}-{last_idx}")
            
            # 只移除远离可见区的widget（保留更多缓冲区）
            buffer = 100  # 保留前后100个widget的缓冲区
            widgets_to_remove = []
            for i in list(self._widget_index_map.keys()):
                if i < first_idx - buffer or i >= last_idx + buffer:
                    widgets_to_remove.append(i)
            
            if widgets_to_remove:
                print(f"移除 {len(widgets_to_remove)} 个远离可见区的widget")
                for i in widgets_to_remove:
                    widget = self._widget_index_map[i]
                    if widget in self.thumbnail_widgets:
                        self.thumbnail_widgets.remove(widget)
                    self.thumbnail_layout.removeWidget(widget)
                    widget.deleteLater()
                    del self._widget_index_map[i]
            
            self._virtual_range = (first_idx, last_idx)
        
        # 创建占位符 - 使用更明显的颜色
        cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
        placeholder_pixmap = QPixmap(cell_size, cell_size)
        placeholder_pixmap.fill(QColor(100, 100, 100))  # 使用更明显的灰色
        print(f"创建占位符: size={cell_size}x{cell_size}, isNull={placeholder_pixmap.isNull()}")
        
        # 创建新widget
        load_count = 0
        widgets_created = 0
        widgets_repositioned = 0
        for i in range(first_idx, last_idx):
            if i >= len(self.image_paths):
                break
            
            # widget已存在，确保在正确位置
            if i in self._widget_index_map:
                widget = self._widget_index_map[i]
                image_path = self.image_paths[i]
                
                # 计算期望的网格位置
                expected_row = i // cols
                expected_col = i % cols
                
                # 检查widget是否在布局中
                widget_index = self.thumbnail_layout.indexOf(widget)
                if widget_index == -1:
                    # widget不在布局中，重新添加
                    self.thumbnail_layout.addWidget(widget, expected_row, expected_col)
                    widgets_repositioned += 1
                else:
                    # widget在布局中，检查位置是否正确
                    current_pos = self.thumbnail_layout.getItemPosition(widget_index)
                    if current_pos[0] != expected_row or current_pos[1] != expected_col:
                        # 位置不对，重新添加
                        self.thumbnail_layout.removeWidget(widget)
                        self.thumbnail_layout.addWidget(widget, expected_row, expected_col)
                        widgets_repositioned += 1
                
                # ✅ 关键修复：无论widget位置如何，都要检查是否需要加载图片
                if image_path not in self.thumbnail_cache:
                    if load_count < 100:
                        from functools import partial
                        callback = partial(self.load_single_thumbnail_async, i, image_path)
                        QTimer.singleShot(load_count * 20, callback)
                        load_count += 1
                        if load_count <= 3:  # 只打印前3个
                            print(f"  -> 为已存在widget [{i}] 安排加载: {Path(image_path).name}")
                
                continue
            
            # 创建新widget
            image_path = self.image_paths[i]
            
            if image_path in self.thumbnail_cache:
                pixmap, metadata = self.thumbnail_cache[image_path]
            else:
                pixmap, metadata = placeholder_pixmap, {'size': '...', 'format': '...'}
            
            thumbnail = ImageThumbnail(image_path, pixmap, metadata, cell_size=cell_size)
            thumbnail.clicked.connect(self.show_preview)
            
            self.thumbnail_widgets.append(thumbnail)
            self._widget_index_map[i] = thumbnail
            widgets_created += 1
            
            # 计算网格位置
            row = i // cols
            col = i % cols
            self.thumbnail_layout.addWidget(thumbnail, row, col)
            
            # 异步加载真实图片
            if image_path not in self.thumbnail_cache and load_count < 100:
                from functools import partial
                callback = partial(self.load_single_thumbnail_async, i, image_path)
                QTimer.singleShot(load_count * 20, callback)
                load_count += 1
        
        print(f"虚拟范围: 创建了{widgets_created}个新widget, 重新定位了{widgets_repositioned}个widget, 总计{len(self._widget_index_map)}个, 开始加载{load_count}个缩略图")
        
        # 调试信息：检查容器和布局
        print(f"[Debug] 容器尺寸: {self.thumbnail_container.width()}x{self.thumbnail_container.height()}")
        print(f"[Debug] 容器可见性: {self.thumbnail_container.isVisible()}")
        print(f"[Debug] 视口尺寸: {self.thumbnail_scroll.viewport().width()}x{self.thumbnail_scroll.viewport().height()}")
        print(f"[Debug] 布局中widget数量: {self.thumbnail_layout.count()}")
        print(f"[Debug] 滚动条: value={self.thumbnail_scroll.verticalScrollBar().value()}, max={self.thumbnail_scroll.verticalScrollBar().maximum()}")
        
        # 强制布局更新和重绘
        self.thumbnail_layout.update()
        self.thumbnail_layout.activate()
        self.thumbnail_container.updateGeometry()
        self.thumbnail_scroll.viewport().update()
        QApplication.processEvents()
        
        # 检查前几个widget的位置（在processEvents之后）
        if self._widget_index_map:
            print(f"[Debug] 检查前5个widget的位置:")
            for i, (idx, widget) in enumerate(sorted(self._widget_index_map.items())[:5]):
                expected_row = idx // cols
                expected_col = idx % cols
                print(f"  Widget[{idx}]: row={expected_row}, col={expected_col}, pos={widget.pos()}, geometry={widget.geometry()}, isVisible={widget.isVisible()}")
        
        # 检查布局的几何信息
        print(f"[Debug] 布局几何: spacing={self.thumbnail_layout.spacing()}, margins={self.thumbnail_layout.contentsMargins()}")
        print(f"[Debug] 容器几何: pos={self.thumbnail_container.pos()}, geometry={self.thumbnail_container.geometry()}")
    
    def load_single_thumbnail_async(self, image_index, image_path):
        """异步加载单个缩略图（用于虚拟模式）- 真正的异步"""
        try:
            # 检查图片是否还在可见范围内（避免加载已经滚出视图的图片）
            if hasattr(self, '_virtual_range') and self._virtual_range:
                first_idx, last_idx = self._virtual_range
                if image_index < first_idx or image_index >= last_idx:
                    print(f"[AsyncLoad] 跳过不在可见范围的图片 {image_index}")
                    return
            
            print(f"[AsyncLoad] start loading async thumbnail for {image_path} (image_index={image_index})")
            
            # 创建异步加载线程
            loader_thread = SingleImageLoader(image_index, image_path, 160)
            loader_thread.loaded.connect(self.on_thumbnail_loaded)
            
            # 线程完成后自动清理
            def cleanup_thread():
                if hasattr(self, '_loader_threads') and loader_thread in self._loader_threads:
                    self._loader_threads.remove(loader_thread)
                    print(f"[AsyncLoad] 清理线程 {image_index}")
            
            loader_thread.finished.connect(cleanup_thread)
            
            # 保存线程引用避免被GC
            if not hasattr(self, '_loader_threads'):
                self._loader_threads = []
            
            # 限制并发加载线程数量
            if len(self._loader_threads) > 50:
                print(f"[AsyncLoad] 线程池已满({len(self._loader_threads)})，等待...")
                return
            
            self._loader_threads.append(loader_thread)
            
            # 启动线程
            loader_thread.start()
            
        except Exception as e:
            import traceback
            print(f"启动异步加载失败 {image_path}: {e}")
            traceback.print_exc()
    
    def on_thumbnail_loaded(self, image_index, pixmap, metadata):
        """缩略图加载完成回调（在主线程执行）"""
        try:
            print(f"[OnLoaded] Thumbnail loaded for image {image_index}, pixmap valid: {not pixmap.isNull()}")
            
            # 使用_widget_index_map获取widget
            if hasattr(self, '_widget_index_map') and image_index in self._widget_index_map:
                widget = self._widget_index_map[image_index]
                image_path = widget.image_path
                
                # 检查widget是否在布局中
                widget_index = self.thumbnail_layout.indexOf(widget)
                in_layout = widget_index != -1
                print(f"[OnLoaded] Widget in layout: {in_layout}, index: {widget_index}")
                
                self.thumbnail_cache[image_path] = (pixmap, metadata)
                if len(self.thumbnail_cache) > self.max_cache_size:
                    self.thumbnail_cache.popitem(last=False)
                
                # 更新widget
                print(f"[OnLoaded] Updating widget for image {image_index}: {Path(image_path).name}")
                widget.update_thumbnail(pixmap, metadata)
                
                # 如果widget不在布局中，重新添加
                if not in_layout:
                    print(f"[OnLoaded] WARNING: Widget not in layout, re-adding...")
                    # 计算位置
                    viewport_w = self.thumbnail_scroll.viewport().width()
                    cell_size = self.thumbnail_size_spin.value() if hasattr(self, 'thumbnail_size_spin') else 160
                    cols = max(1, viewport_w // max(1, cell_size))
                    row = image_index // cols
                    col = image_index % cols
                    self.thumbnail_layout.addWidget(widget, row, col)
                
                print(f"[OnLoaded] Widget updated successfully")
            else:
                if not hasattr(self, '_widget_index_map'):
                    print(f"[OnLoaded] WARNING: _widget_index_map not exists")
                elif image_index not in self._widget_index_map:
                    print(f"[OnLoaded] WARNING: image_index {image_index} not in widget_index_map (可能已滚出视图)")
                else:
                    print(f"[OnLoaded] WARNING: unknown error for image_index {image_index}")
                
        except Exception as e:
            import traceback
            print(f"[OnLoaded] 更新缩略图失败: {e}")
            traceback.print_exc()
    
    def clear_thumbnails(self):
        """清空缩略图（QListView版本）"""
        print(f"[Clear] 开始清空，当前缓存数量: {len(self.thumbnail_cache)}")
        
        # 清空model
        if hasattr(self, 'thumbnail_model'):
            self.thumbnail_model.clear()
        
        # 清空缓存
        if hasattr(self, 'thumbnail_cache'):
            self.thumbnail_cache.clear()
        
        # 停止所有加载线程
        if hasattr(self, '_loader_threads'):
            for thread in self._loader_threads:
                if thread.isRunning():
                    thread.quit()
                    thread.wait()
            self._loader_threads.clear()
        
        print("[Clear] 清空完成")
    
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
                scaled_pixmap = self.scale_preview_pixmap(filtered_pixmap)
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
    
    def get_preview_size(self):
        """获取预览区域的实际可用尺寸"""
        label_width = max(300, self.preview_label.width())
        label_height = max(300, self.preview_label.height())
        
        # 如果尺寸太小（布局未完成），使用父容器尺寸
        if label_width < 100 or label_height < 100:
            parent_size = self.preview_label.parentWidget().size()
            label_width = max(300, parent_size.width() - 40)
            label_height = max(300, parent_size.height() - 200)
        
        return label_width, label_height
    
    def scale_preview_pixmap(self, pixmap):
        """缩放图片到预览区域大小"""
        label_width, label_height = self.get_preview_size()
        
        print(f"预览图片缩放: 原始={pixmap.width()}x{pixmap.height()}, 目标区域={label_width}x{label_height}")
        
        scaled_pixmap = pixmap.scaled(
            label_width,
            label_height,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        
        print(f"缩放后: {scaled_pixmap.width()}x{scaled_pixmap.height()}")
        return scaled_pixmap
    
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
            scaled_pixmap = self.scale_preview_pixmap(filtered_pixmap)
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
