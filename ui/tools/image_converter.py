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
from utils.image_convert_lib import convert_image
import shutil
import subprocess
from shutil import which
from .miku_tool_style import MIKU_TOOL_STYLE


def _save_with_shrink(img: Image.Image, dst_path: str, fmt: str, quality: int, src_size: int = None, min_quality: int = 30):
    """Save image trying to keep resulting file <= src_size by lowering quality if needed."""
    q = max(1, min(100, int(quality)))
    fmt_upper = fmt.upper()
    # Prefer system cwebp for WebP output if available with optimized parameters
    if fmt_upper == 'WEBP' and which('cwebp'):
        # write a temporary source file if img is an Image object in memory
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
            tmp_path = tmp.name
        try:
            img.save(tmp_path, 'PNG')
            # 使用最优化的cwebp参数：-m 6最高质量、-mt多线程、-af自动滤镜、-pass 10多次优化
            cwebp_path = which('cwebp')
            if q >= 95:
                # 高质量使用无损压缩
                cmd = [cwebp_path, '-lossless', '-z', '9', '-m', '6', '-mt', tmp_path, '-o', dst_path]
            else:
                # 常规质量使用有损压缩，但用最优参数
                cmd = [cwebp_path, '-q', str(q), '-m', '6', '-mt', '-af', '-pass', '10', tmp_path, '-o', dst_path]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass
        return
    while True:
        save_kwargs = {}
        if fmt_upper in ('JPG', 'JPEG'):
            save_kwargs['quality'] = q
            save_kwargs['optimize'] = True
        elif fmt_upper == 'WEBP':
            save_kwargs['quality'] = q
            save_kwargs['method'] = 6  # 最佳压缩方法
            save_kwargs['exact'] = True  # 保持颜色精度
            # 高质量时使用无损压缩
            if q >= 95:
                save_kwargs['lossless'] = True
            else:
                save_kwargs['optimize'] = True
        elif fmt_upper == 'PNG':
            save_kwargs['optimize'] = True

        # Pillow expects format name or None for TGA
        img.save(dst_path, fmt_upper if fmt_upper != 'TGA' else None, **save_kwargs)

        if src_size is None:
            break
        try:
            dst_size = os.path.getsize(dst_path)
        except Exception:
            break
        if dst_size <= src_size or q <= min_quality:
            break
        # reduce quality and retry
        q = max(min_quality, q - 10)

class ImageConverterWorker(QThread):
    """图片转换工作线程"""
    progress = Signal(int, str)  # 进度值和消息
    finished = Signal(str)
    error = Signal(str)
    
    def __init__(self, images, output_format, quality, output_folder, enable_upscale=False, upscale_factor=2, upscale_method='Lanczos', ai_model=None, mode='separate', target_resolution=None):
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
        self.mode = mode
        self.target_resolution = target_resolution  # (width, height) 或 (width, None)
        
    def run(self):
        try:
            # 调试输出：显示AI模型配置
            print(f"\n=== 转换开始 ===")
            print(f"AI模型: {self.ai_model}")
            print(f"启用放大: {self.enable_upscale}")
            print(f"放大倍率: {self.upscale_factor}")
            print(f"目标分辨率: {self.target_resolution}")
            print(f"模式: {self.mode}")
            print(f"输出格式: {self.output_format}")
            print(f"输出质量: {self.quality}\n")  # 添加质量输出
            
            total = len(self.images)
            for i, image_path in enumerate(self.images):
                file_name = Path(image_path).name
                
                # 如果不需要任何处理（相同格式、不开启放大且不需要去除透明度），直接复制文件以保证大小不变
                try:
                    with Image.open(image_path) as _img_for_check:
                        img_format = _img_for_check.format
                        img_mode = _img_for_check.mode
                except Exception:
                    img_format = None
                    img_mode = None

                src_ext = Path(image_path).suffix.lstrip('.').lower()
                target_ext = self.output_format.lower()
                need_processing = self.enable_upscale and (self.upscale_factor > 1 or self.target_resolution is not None)
                # 如果源格式与目标格式一致且不需要处理透明度或放大，直接复制
                if (img_format and img_format.lower() == target_ext and not need_processing
                        and not (img_mode == 'RGBA' and target_ext in ['jpg', 'jpeg', 'bmp'])):
                    output_name = f"{Path(image_path).stem}.{target_ext}"
                    
                    # 根据mode决定输出路径
                    if self.mode == 'direct':
                        output_path = os.path.join(Path(image_path).parent, output_name)
                    elif self.mode == 'incremental':
                        parent_dir = Path(image_path).parent
                        base_name = Path(image_path).stem
                        counter = 1
                        while True:
                            output_name = f"{base_name}_{counter:02d}.{target_ext}"
                            output_path = os.path.join(parent_dir, output_name)
                            if not os.path.exists(output_path):
                                break
                            counter += 1
                    else:
                        output_path = os.path.join(self.output_folder, output_name)
                    
                    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(image_path, output_path)
                    progress_value = int((i + 1) / total * 100)
                    self.progress.emit(progress_value, f"[{i+1}/{total}] 复制: {file_name}")
                    continue

                # 使用统一转换库进行保存（支持动画 gif->webp、优先 gif2webp/cwebp、复制无需处理的文件）
                input_name = Path(image_path).stem
                output_name = f"{input_name}.{self.output_format.lower()}"
                
                if self.mode == 'direct':
                    output_path = os.path.join(Path(image_path).parent, output_name)
                    print(f"  - Direct模式，输出: {output_path}")
                elif self.mode == 'incremental':
                    # 增量模式：在原位置生成带序号的新文件
                    parent_dir = Path(image_path).parent
                    base_name = Path(image_path).stem
                    ext = self.output_format.lower()
                    counter = 1
                    while True:
                        output_name = f"{base_name}_{counter:02d}.{ext}"
                        output_path = os.path.join(parent_dir, output_name)
                        if not os.path.exists(output_path):
                            break
                        counter += 1
                    print(f"  - Incremental模式，输出: {output_path}")
                else:
                    # separate模式：输出到目标文件夹
                    output_path = os.path.join(self.output_folder, output_name)
                    print(f"  - Separate模式，输出: {output_path}")
                
                # 创建输出目录
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)

                # If upscale needed, perform it first and pass PIL.Image to converter
                img_obj = None
                # 判断是否需要AI处理：启用了放大且（有AI模型 或 倍率>1 或 有目标分辨率）
                needs_ai_processing = self.enable_upscale and (
                    (self.ai_model and self.ai_model != 'None') or  # 有AI模型就要处理
                    self.upscale_factor > 1 or 
                    self.target_resolution is not None
                )
                
                if needs_ai_processing:
                    print(f"\n[放大] {file_name}")
                    print(f"  - AI模型: {self.ai_model}")
                    print(f"  - 倍率: {self.upscale_factor}")
                    print(f"  - 目标分辨率: {self.target_resolution}")
                    
                    # 显示正在放大的消息
                    if self.ai_model and self.ai_model != 'None':
                        # 获取AI模型的友好名称
                        model_display_name = self._get_model_display_name(self.ai_model)
                        self.progress.emit(int(i / total * 100), f"[{i+1}/{total}] AI放大中 ({model_display_name}): {file_name}")
                        print(f"  - 将使用AI模型: {model_display_name}")
                    else:
                        self.progress.emit(int(i / total * 100), f"[{i+1}/{total}] 放大中 (Lanczos): {file_name}")
                        print(f"  - 将使用传统算法: Lanczos")
                    
                    img_obj = Image.open(image_path)
                    img_obj = self.upscale_image(img_obj)
                    
                    # 显示正在转换的消息
                    self.progress.emit(int(i / total * 100), f"[{i+1}/{total}] 转换中: {file_name}")
                    
                    # if alpha and target doesn't support, make background
                    if img_obj.mode == 'RGBA' and self.output_format.upper() in ['JPG', 'JPEG', 'BMP']:
                        background = Image.new('RGB', img_obj.size, (255, 255, 255))
                        background.paste(img_obj, mask=img_obj.split()[3])
                        img_obj = background
                else:
                    # 无需放大，直接转换
                    self.progress.emit(int(i / total * 100), f"[{i+1}/{total}] 转换中: {file_name}")

                ok, msg = convert_image(img_obj if img_obj is not None else image_path, output_path, self.output_format, quality=self.quality, overwrite=True, src_path=image_path)
                print(f"  - 转换结果: ok={ok}, msg={msg}, quality={self.quality}")
                if not ok:
                    if msg == 'animation-not-supported':
                        self.error.emit(f"文件 {image_path} 为动图，但目标格式 {self.output_format} 不支持动画。请选择 WEBP 或更改输出格式。")
                        return
                    else:
                        # other conversion failure: emit non-fatal error and continue
                        self.error.emit(f"转换失败: {image_path}: {msg}")
                        self.progress.emit(int((i + 1) / total * 100), f"[{i+1}/{total}] 失败: {file_name}")
                        continue
                
                # direct 模式下删除原文件（视为替换）
                # 只有当源文件和目标文件路径不同时才删除源文件
                if self.mode == 'direct':
                    try:
                        src_path = Path(image_path).resolve()
                        dst_path = Path(output_path).resolve()
                        if src_path.exists() and src_path != dst_path:
                            src_path.unlink()
                    except Exception as e:
                        # 删除失败不影响转换结果
                        pass
                
                # 更新进度 - 完成
                progress_value = int((i + 1) / total * 100)
                self.progress.emit(progress_value, f"[{i+1}/{total}] 完成: {file_name}")
            
            # 清理AI模型资源
            if self.ai_upscaler:
                try:
                    if hasattr(self.ai_upscaler, 'model'):
                        self.ai_upscaler.model = None
                    self.ai_upscaler = None
                    # 强制释放GPU内存
                    import torch
                    if torch.cuda.is_available():
                        torch.cuda.empty_cache()
                except Exception:
                    pass
            
            self.finished.emit(f"成功转换 {total} 张图片！")
        except Exception as e:
            # 清理资源
            if self.ai_upscaler:
                try:
                    self.ai_upscaler = None
                except Exception:
                    pass
            self.error.emit(f"转换失败: {str(e)}")
    
    def _get_model_display_name(self, model_name):
        """获取AI模型的友好显示名称"""
        model_names = {
            'RealESRGAN_x4plus': '通用4x',
            'RealESRGAN_x4plus_anime_6B': '动漫4x',
            'RealESRGAN_x2plus': '通用2x',
            'realesr-general-x4v3': '通用v3',
            'RealESRNet_x4plus': '真实增强',
            'Remacri': '照片增强',
            'UltraSharp': '超锐化',
            'DigitalArt': '数字艺术',
        }
        return model_names.get(model_name, model_name)
    
    def upscale_image(self, img):
        """高清放大图片"""
        try:
            # 计算目标尺寸
            if self.target_resolution:
                target_width, target_height = self.target_resolution
                if target_height is None:
                    # 自定义宽度，高度等比例
                    aspect_ratio = img.height / img.width
                    target_height = int(target_width * aspect_ratio)
                else:
                    # 固定分辨率，选择较小的缩放比例保持等比例（不裁剪）
                    width_ratio = target_width / img.width
                    height_ratio = target_height / img.height
                    ratio = min(width_ratio, height_ratio)  # 使用较小比例确保图片不会被裁剪
                    target_width = int(img.width * ratio)
                    target_height = int(img.height * ratio)
                
                new_width, new_height = target_width, target_height
            else:
                # 使用倍数放大
                new_width = int(img.width * self.upscale_factor)
                new_height = int(img.height * self.upscale_factor)
            
            # AI放大
            if self.ai_model and self.ai_model != 'None':
                print(f"  - 开始初始化AI模型: {self.ai_model}")
                if self.ai_upscaler is None:
                    # 初始化AI放大器
                    try:
                        # 所有Real-ESRGAN模型
                        print(f"  - 正在初始化AIUpscaler...")
                        self.ai_upscaler = AIUpscaler(self.ai_model)
                        self.ai_upscaler.initialize()
                        print(f"  - AI模型初始化成功")
                    except Exception as e:
                        print(f"  - AI模型初始化失败: {e}，使用传统方法")
                        import traceback
                        traceback.print_exc()
                        self.ai_upscaler = None
                
                if self.ai_upscaler:
                    try:
                        print(f"  - 正在调用AI放大...")
                        # AI放大后，可能需要调整到目标尺寸
                        upscaled_img = self.ai_upscaler.upscale(img)
                        print(f"  - AI放大完成: {img.size} -> {upscaled_img.size}")
                        # 如果AI放大后的尺寸不等于目标尺寸，再次调整
                        if upscaled_img.size != (new_width, new_height):
                            print(f"  - 调整到目标尺寸: {upscaled_img.size} -> ({new_width}, {new_height})")
                            return upscaled_img.resize((new_width, new_height), Image.LANCZOS)
                        return upscaled_img
                    except Exception as e:
                        print(f"  - AI放大失败: {e}，使用传统方法")
                        import traceback
                        traceback.print_exc()
            
            # 传统放大方法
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
            if self.target_resolution:
                target_width, target_height = self.target_resolution
                if target_height is None:
                    aspect_ratio = img.height / img.width
                    target_height = int(target_width * aspect_ratio)
                new_width, new_height = target_width, target_height
            else:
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


class FolderConverterWorker(QThread):
    """批量文件夹转换工作线程"""
    progress = Signal(int)
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, input_folder, output_folder, output_format, quality, recursive=True, overwrite=False, preserve_names=False, mode='separate'):
        super().__init__()
        self.input_folder = Path(input_folder)
        self.output_folder = Path(output_folder) if output_folder else None
        self.output_format = output_format
        self.quality = quality
        self.recursive = recursive
        self.overwrite = overwrite
        self.preserve_names = preserve_names
        self.mode = mode  # 'separate', 'direct', 'incremental'

    def run(self):
        try:
            images = []
            if self.recursive:
                iterator = self.input_folder.rglob('*')
            else:
                iterator = self.input_folder.iterdir()

            for p in iterator:
                if p.is_file() and p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.tif', '.webp', '.tga'):
                    images.append(p)

            total = len(images)
            converted = 0
            skipped = 0
            errors = 0

            def needs_conversion(src: Path, dst: Path) -> bool:
                if self.mode == 'direct':
                    if dst.exists() and not self.overwrite:
                        return False
                    return True
                if not dst.exists():
                    return True
                if self.overwrite:
                    return True
                if self.mode == 'incremental':
                    try:
                        return src.stat().st_mtime > dst.stat().st_mtime
                    except Exception:
                        return True
                return False

            for i, src in enumerate(images):
                try:
                    # If same format and no processing needed, copy file directly
                    if self.mode == 'direct':
                        dst = src.with_suffix(f'.{self.output_format.lower()}')
                    else:
                        dst = None

                    if dst is None:
                        rel = src.relative_to(self.input_folder)
                        if self.preserve_names:
                            dst = (self.output_folder / rel).with_suffix(rel.suffix + f'.{self.output_format.lower()}')
                        else:
                            dst = (self.output_folder / rel).with_suffix(f'.{self.output_format.lower()}')

                    # decide if we can copy without re-encoding
                    can_copy = False
                    try:
                        with Image.open(src) as _img_check:
                            fmt = _img_check.format
                            mode = _img_check.mode
                        if fmt and fmt.lower() == self.output_format.lower() and not (mode == 'RGBA' and self.output_format.upper() in ['JPG', 'JPEG', 'BMP']) and not self.recursive is None:
                            # no upscale or other processing applied -> safe to copy
                            can_copy = not self.overwrite or not dst.exists()
                    except Exception:
                        can_copy = False

                    if can_copy:
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src, dst)
                        converted += 1
                        self.progress.emit(int((i + 1) / total * 100))
                        continue

                    if not needs_conversion(src, dst):
                        skipped += 1
                        self.progress.emit(int((i + 1) / total * 100))
                        continue

                    # Use shared converter to handle animated GIFs and external encoders
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    ok, msg = convert_image(str(src), str(dst), self.output_format, quality=self.quality, overwrite=self.overwrite, src_path=str(src))
                    if not ok:
                        # record error for this file but continue
                        errors += 1
                        self.error.emit(f"{src}: {msg}")
                        self.progress.emit(int((i + 1) / total * 100))
                        continue

                    # direct 模式下删除原文件（视为替换）
                    # 只有当源文件和目标文件路径不同时才删除源文件
                    if self.mode == 'direct':
                        try:
                            if src.exists() and src.resolve() != dst.resolve():
                                src.unlink()
                        except Exception:
                            pass

                    converted += 1
                    self.progress.emit(int((i + 1) / total * 100))
                except Exception as e:
                    errors += 1
                    self.progress.emit(int((i + 1) / total * 100))

            self.finished.emit(f"完成：总计 {total}，转换 {converted}，跳过 {skipped}，错误 {errors}")
        except Exception as e:
            self.error.emit(str(e))


class DropZoneWidget(QFrame):
    """拖拽区域组件，支持图片与文件夹拖放"""
    files_dropped = Signal(list)
    folder_dropped = Signal(str)
    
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
            # if it's a directory, emit folder signal
            if Path(file_path).is_dir():
                self.folder_dropped.emit(file_path)
                return
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp', '.tiff', '.tga', '.dds')):
                files.append(file_path)

        if files:
            self.files_dropped.emit(files)
            
    def browse_files(self):
        """浏览文件或选择文件夹（优先选择文件夹）"""
        # 先让用户选择一个文件夹，若未选择则允许选择多个文件
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹（或取消以选择文件）")
        if folder:
            self.folder_dropped.emit(folder)
            return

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
        
        # 应用Miku赛博朋克样式
        self.setStyleSheet(MIKU_TOOL_STYLE)
        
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
        self.drop_zone.folder_dropped.connect(self.on_folder_selected)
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
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        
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
        quality_label = QLabel("质量")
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
        
        # AI Upscaler选项
        self.upscale_checkbox = QCheckBox("启用AI Upscaler")
        self.upscale_checkbox.setObjectName("settingCheckbox")
        self.upscale_checkbox.toggled.connect(self.toggle_upscale_options)
        layout.addWidget(self.upscale_checkbox)
        
        # === 高清放大相关选项（容器）===
        self.upscale_options_widget = QWidget()
        upscale_options_layout = QVBoxLayout(self.upscale_options_widget)
        upscale_options_layout.setContentsMargins(15, 5, 0, 5)
        upscale_options_layout.setSpacing(8)
        
        # 放大模式选择（倍率或目标分辨率）
        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(8)
        mode_label = QLabel("放大模式:")
        mode_label.setObjectName("subSettingLabel")
        
        self.upscale_mode_combo = QComboBox()
        self.upscale_mode_combo.setObjectName("settingCombo")
        self.upscale_mode_combo.addItems([
            "倍率放大",
            "目标分辨率"
        ])
        self.upscale_mode_combo.currentTextChanged.connect(self.on_upscale_mode_changed)
        
        mode_layout.addWidget(mode_label)
        mode_layout.addWidget(self.upscale_mode_combo)
        mode_layout.addStretch()
        upscale_options_layout.addLayout(mode_layout)
        
        # 倍率选择（默认显示）
        scale_layout = QHBoxLayout()
        scale_layout.setSpacing(8)
        scale_label = QLabel("放大倍数:")
        scale_label.setObjectName("subSettingLabel")
        
        self.scale_combo = QComboBox()
        self.scale_combo.setObjectName("settingCombo")
        self.scale_combo.addItems(["1x", "2x", "4x", "8x"])
        self.scale_combo.setCurrentText("4x")
        self.scale_combo.setMaximumWidth(100)
        
        scale_layout.addWidget(scale_label)
        scale_layout.addWidget(self.scale_combo)
        scale_layout.addStretch()
        
        self.scale_widget = QWidget()
        self.scale_widget.setLayout(scale_layout)
        upscale_options_layout.addWidget(self.scale_widget)
        
        # 目标分辨率选择（初始隐藏）
        resolution_layout = QHBoxLayout()
        resolution_layout.setSpacing(8)
        resolution_label = QLabel("目标分辨率:")
        resolution_label.setObjectName("subSettingLabel")
        
        self.resolution_combo = QComboBox()
        self.resolution_combo.setObjectName("settingCombo")
        self.resolution_combo.addItems([
            "HD (720p)",
            "Full HD (1080p)",
            "2K (1440p)",
            "4K (2160p)",
            "8K (4320p)",
            "自定义宽度"
        ])
        self.resolution_combo.setCurrentText("Full HD (1080p)")
        self.resolution_combo.currentTextChanged.connect(self.on_resolution_changed)
        
        resolution_layout.addWidget(resolution_label)
        resolution_layout.addWidget(self.resolution_combo)
        resolution_layout.addStretch()
        
        self.resolution_widget = QWidget()
        self.resolution_widget.setLayout(resolution_layout)
        self.resolution_widget.setVisible(False)
        upscale_options_layout.addWidget(self.resolution_widget)
        
        # 自定义宽度（初始隐藏）
        custom_width_layout = QHBoxLayout()
        custom_width_layout.setSpacing(8)
        custom_width_label = QLabel("目标宽度:")
        custom_width_label.setObjectName("subSettingLabel")
        
        self.custom_width_spin = QSpinBox()
        self.custom_width_spin.setObjectName("settingSpinbox")
        self.custom_width_spin.setMinimum(64)
        self.custom_width_spin.setMaximum(16384)
        self.custom_width_spin.setValue(1920)
        self.custom_width_spin.setSuffix(" px")
        self.custom_width_spin.setMaximumWidth(120)
        
        custom_width_layout.addWidget(custom_width_label)
        custom_width_layout.addWidget(self.custom_width_spin)
        custom_width_layout.addWidget(QLabel("(高度自动等比例)"))
        custom_width_layout.addStretch()
        
        self.custom_width_widget = QWidget()
        self.custom_width_widget.setLayout(custom_width_layout)
        self.custom_width_widget.setVisible(False)
        upscale_options_layout.addWidget(self.custom_width_widget)
        
        # AI Upscaler模型
        ai_model_label = QLabel("Upscaler模型:")
        ai_model_label.setObjectName("subSettingLabel")
        upscale_options_layout.addWidget(ai_model_label)
        
        self.ai_model_combo = QComboBox()
        self.ai_model_combo.setObjectName("settingCombo")
        self.ai_model_combo.addItems([
            "无（传统插值）",
            "通用 - RealESRGAN x4plus",
            "通用v3 - 细节增强",
            "动漫 - Anime 6B",
            "照片增强 - Remacri",
            "超锐化 - UltraSharp",
            "数字艺术 - DigitalArt",
        ])
        self.ai_model_combo.currentTextChanged.connect(self.on_ai_model_changed)
        upscale_options_layout.addWidget(self.ai_model_combo)
        
        # AI模型说明
        self.ai_model_hint = QLabel("💡 首次使用需加载模型 | 基于Real-ESRGAN")
        self.ai_model_hint.setObjectName("hintLabel")
        self.ai_model_hint.setWordWrap(True)
        self.ai_model_hint.setVisible(False)
        upscale_options_layout.addWidget(self.ai_model_hint)
        
        # 初始隐藏所有放大选项
        self.upscale_options_widget.setVisible(False)
        layout.addWidget(self.upscale_options_widget)
        
        layout.addSpacing(10)
        
        # 输出文件夹
        folder_label = QLabel("📁 输出路径")
        folder_label.setObjectName("settingLabel")
        layout.addWidget(folder_label)
        
        folder_layout = QHBoxLayout()
        folder_layout.setSpacing(8)
        self.folder_path = QLabel("未选择")
        self.folder_path.setObjectName("folderPath")
        
        self.folder_btn = QPushButton("浏览")
        self.folder_btn.setObjectName("secondaryButton")
        self.folder_btn.setMinimumHeight(38)
        self.folder_btn.setMaximumHeight(42)
        self.folder_btn.setMinimumWidth(70)
        self.folder_btn.setMaximumWidth(90)
        self.folder_btn.clicked.connect(self.select_output_folder)

        folder_layout.addWidget(self.folder_path, 1)
        folder_layout.addWidget(self.folder_btn)
        layout.addLayout(folder_layout)

        # 批量转换选项
        mode_label = QLabel("🔀 批量模式")
        mode_label.setObjectName("settingLabel")
        layout.addWidget(mode_label)

        self.mode_combo = QComboBox()
        self.mode_combo.setObjectName("settingCombo")
        self.mode_combo.addItems(["separate（输出到目标文件夹）", "direct（直接替换原文件）", "incremental（增量替换）"])
        layout.addWidget(self.mode_combo)
        self.mode_combo.currentIndexChanged.connect(self.on_mode_changed)

        opts_layout = QHBoxLayout()
        self.recursive_chk = QCheckBox("递归子文件夹")
        self.recursive_chk.setChecked(True)
        self.overwrite_chk = QCheckBox("覆盖已存在")
        self.overwrite_chk.setEnabled(False)
        self.preserve_names_chk = QCheckBox("保留原名后缀(.jpg.webp)")
        opts_layout.addWidget(self.recursive_chk)
        opts_layout.addWidget(self.overwrite_chk)
        opts_layout.addWidget(self.preserve_names_chk)
        layout.addLayout(opts_layout)
        
        layout.addSpacing(12)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("convertProgress")
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setMaximumHeight(24)
        layout.addWidget(self.progress_bar)
        
        # 进度状态标签
        self.progress_status = QLabel("准备就绪")
        self.progress_status.setObjectName("progressStatus")
        self.progress_status.setAlignment(Qt.AlignCenter)
        self.progress_status.setMaximumHeight(20)
        layout.addWidget(self.progress_status)
        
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
        """切换高清放大选项的显示"""
        self.upscale_options_widget.setVisible(checked)
        if checked:
            # 根据当前选择更新显示状态
            self.on_upscale_mode_changed(self.upscale_mode_combo.currentText())
            self.on_ai_model_changed(self.ai_model_combo.currentText())
    
    def on_upscale_mode_changed(self, mode_text):
        """放大模式改变时的处理"""
        is_scale_mode = mode_text == "倍率放大"
        self.scale_widget.setVisible(is_scale_mode)
        self.resolution_widget.setVisible(not is_scale_mode)
        
        # 切换到目标分辨率模式时，隐藏自定义宽度（除非已选择）
        if not is_scale_mode:
            self.on_resolution_changed(self.resolution_combo.currentText())
        else:
            self.custom_width_widget.setVisible(False)
    
    def on_upscale_mode_changed(self, mode_text):
        """放大模式改变时的处理"""
        is_scale_mode = mode_text == "倍率放大"
        self.scale_widget.setVisible(is_scale_mode)
        self.resolution_widget.setVisible(not is_scale_mode)
        
        # 切换到目标分辨率模式时，隐藏自定义宽度（除非已选择）
        if not is_scale_mode:
            self.on_resolution_changed(self.resolution_combo.currentText())
        else:
            self.custom_width_widget.setVisible(False)
    
    def on_resolution_changed(self, text):
        """分辨率选择改变时的处理"""
        is_custom = text == "自定义宽度"
        self.custom_width_widget.setVisible(is_custom)
        self.custom_width_spin.setEnabled(is_custom and self.upscale_checkbox.isChecked())
    
    def on_ai_model_changed(self, model_text):
        """AI模型切换时的处理"""
        is_ai_model = not model_text.startswith("无")
        self.ai_model_hint.setVisible(is_ai_model)
        
        # 更新提示文本，显示模型来源
        if is_ai_model:
            model_info = {
                "通用 - RealESRGAN x4plus": "通用场景 | 全倍率支持",
                "通用v3 - 细节增强": "v3增强版 | 更好的细节",
                "动漫 - Anime 6B": "动漫/插画专用",
                "照片增强 - Remacri": "照片/人像优化",
                "超锐化 - UltraSharp": "边缘锐化增强",
                "数字艺术 - DigitalArt": "CG/数字绘画",
            }
            hint_text = model_info.get(model_text, "Real-ESRGAN")
            self.ai_model_hint.setText(f"💡 {hint_text}")

    def on_mode_changed(self, index: int):
        """Mode changed handler: enable overwrite checkbox only if output folder selected and mode == separate"""
        # mode: 0=separate, 1=direct, 2=incremental
        is_separate = (index == 0)
        has_output = bool(getattr(self, 'output_folder', None))
        self.overwrite_chk.setEnabled(has_output and is_separate)
        # hide output folder controls when direct or incremental mode chosen
        try:
            self.folder_path.setVisible(is_separate)
            self.folder_btn.setVisible(is_separate)
        except Exception:
            pass
        
    def select_output_folder(self):
        """选择输出文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择输出文件夹")
        if folder:
            self.output_folder = folder
            self.folder_path.setText(Path(folder).name)
            self.folder_path.setToolTip(folder)
            # enable overwrite checkbox when output folder selected and mode isn't direct
            self.on_mode_changed(self.mode_combo.currentIndex())
            
    def start_conversion(self):
        """开始转换"""
        # 验证
        if not self.image_files:
            QMessageBox.warning(self, "警告", "请先添加要转换的图片！")
            return
            
        # Only separate mode requires output folder
        mode = {0: 'separate', 1: 'direct', 2: 'incremental'}.get(self.mode_combo.currentIndex(), 'separate')
        if mode == 'separate' and not self.output_folder:
            QMessageBox.warning(self, "警告", "请选择输出文件夹！")
            return
            
        # 禁用按钮
        self.convert_btn.setEnabled(False)
        self.convert_btn.setText("转换中...")
        self.progress_bar.setValue(0)
        
        # 创建工作线程
        output_format = self.format_combo.currentText()
        quality = self.quality_slider.value()
        
        # 检查是否启用了放大
        enable_upscale = self.upscale_checkbox.isChecked()
        upscale_factor = 1.0
        upscale_method = "Lanczos"
        ai_model = None
        target_resolution = None
        
        if enable_upscale:
            # 获取放大模式
            upscale_mode = self.upscale_mode_combo.currentText()
            
            if upscale_mode == "倍率放大":
                # 倍率模式
                scale_text = self.scale_combo.currentText()
                upscale_factor = float(scale_text.replace('x', ''))
            else:
                # 目标分辨率模式
                resolution_text = self.resolution_combo.currentText()
                if resolution_text == "HD (720p)":
                    target_resolution = (1280, 720)
                elif resolution_text == "Full HD (1080p)":
                    target_resolution = (1920, 1080)
                elif resolution_text == "2K (1440p)":
                    target_resolution = (2560, 1440)
                elif resolution_text == "4K (2160p)":
                    target_resolution = (3840, 2160)
                elif resolution_text == "8K (4320p)":
                    target_resolution = (7680, 4320)
                elif resolution_text == "自定义宽度":
                    custom_width = self.custom_width_spin.value()
                    target_resolution = (custom_width, None)
        
        # 解析AI模型名称
        ai_model_text = self.ai_model_combo.currentText()
        ai_model = None
        
        if not ai_model_text.startswith("无"):
            # 获取选择的倍数（仅在倍率模式下）
            if self.upscale_mode_combo.currentText() == "倍率放大":
                selected_scale = self.scale_combo.currentText()
            else:
                # 目标分辨率模式默认使用4x
                selected_scale = "4x"
            
            # 1x模式优化：使用2x模型而不是4x，处理速度更快
            if selected_scale == "1x":
                # 对于1x模式，优先使用2x模型（如果有），处理完后resize回原尺寸
                if "通用 - RealESRGAN x4plus" in ai_model_text:
                    # 通用模型有2x版本
                    actual_scale = "2x"
                    print(f"提示：1x模式 - AI先放大到2x，然后缩回原尺寸（加速处理）")
                else:
                    # 其他模型只能用4x
                    actual_scale = "4x"
                    print(f"提示：1x模式 - AI先放大到4x，然后缩回原尺寸（处理较慢）")
            else:
                actual_scale = selected_scale
            
            # 模型映射关系
            model_map = {
                # 通用模型（支持1x/2x/4x/8x）
                ("通用 - RealESRGAN x4plus", "1x"): "RealESRGAN_x2plus",  # 1x使用2x模型加速
                ("通用 - RealESRGAN x4plus", "2x"): "RealESRGAN_x2plus",
                ("通用 - RealESRGAN x4plus", "4x"): "RealESRGAN_x4plus",
                ("通用 - RealESRGAN x4plus", "8x"): "RealESRGAN_x4plus",  # 8x使用4x模型两次
                
                # 其他模型（支持全倍率）
                ("通用v3 - 细节增强", "1x"): "realesr-general-x4v3",
                ("通用v3 - 细节增强", "2x"): "realesr-general-x4v3",
                ("通用v3 - 细节增强", "4x"): "realesr-general-x4v3",
                ("通用v3 - 细节增强", "8x"): "realesr-general-x4v3",
                ("动漫 - Anime 6B", "1x"): "RealESRGAN_x4plus_anime_6B",
                ("动漫 - Anime 6B", "2x"): "RealESRGAN_x4plus_anime_6B",
                ("动漫 - Anime 6B", "4x"): "RealESRGAN_x4plus_anime_6B",
                ("动漫 - Anime 6B", "8x"): "RealESRGAN_x4plus_anime_6B",
                ("照片增强 - Remacri", "1x"): "Remacri",
                ("照片增强 - Remacri", "2x"): "Remacri",
                ("照片增强 - Remacri", "4x"): "Remacri",
                ("照片增强 - Remacri", "8x"): "Remacri",
                ("超锐化 - UltraSharp", "1x"): "UltraSharp",
                ("超锐化 - UltraSharp", "2x"): "UltraSharp",
                ("超锐化 - UltraSharp", "4x"): "UltraSharp",
                ("超锐化 - UltraSharp", "8x"): "UltraSharp",
                ("数字艺术 - DigitalArt", "1x"): "DigitalArt",
                ("数字艺术 - DigitalArt", "2x"): "DigitalArt",
                ("数字艺术 - DigitalArt", "4x"): "DigitalArt",
                ("数字艺术 - DigitalArt", "8x"): "DigitalArt",
            }
            
            # 从模型文本中提取基础名称
            base_model = ai_model_text
            ai_model = model_map.get((base_model, actual_scale))
            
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
            self.output_folder if mode == 'separate' else None,  # 只有separate模式需要output_folder
            enable_upscale,
            upscale_factor,
            upscale_method,
            ai_model,
            mode=mode,
            target_resolution=target_resolution
        )
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.conversion_finished)
        self.worker.error.connect(self.conversion_error)
        self.worker.start()
    
    def update_progress(self, value, message):
        """更新进度和消息"""
        self.progress_bar.setValue(value)
        self.progress_status.setText(message)
        
    def conversion_finished(self, message):
        """转换完成"""
        # 先更新UI状态
        self.convert_btn.setEnabled(True)
        self.convert_btn.setText("🚀 开始转换")
        self.progress_bar.setValue(100)
        self.progress_status.setText("✓ 转换完成！")
        
        # 强制刷新界面
        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()
        
        # 使用延迟显示消息框，避免阻塞
        from PySide6.QtCore import QTimer
        QTimer.singleShot(100, lambda: QMessageBox.information(self, "成功", message))
        
    def conversion_error(self, error_msg):
        """转换错误"""
        # 先更新UI状态
        self.convert_btn.setEnabled(True)
        self.convert_btn.setText("🚀 开始转换")
        self.progress_bar.setValue(0)
        self.progress_status.setText("✗ 转换出错")
        
        # 强制刷新界面
        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()
        
        # 使用延迟显示错误消息
        from PySide6.QtCore import QTimer
        QTimer.singleShot(100, lambda: QMessageBox.critical(self, "错误", error_msg))

    def select_input_folder(self):
        # deprecated: input folder selection is now handled by the drop zone
        folder = QFileDialog.getExistingDirectory(self, "选择输入文件夹（批量）")
        if folder:
            self.input_folder = folder
            # in_folder_path removed from UI, set tooltip on output label instead
            self.folder_path.setToolTip(folder)

    def start_folder_conversion(self):
        # Deprecated: use main `开始转换` 按钮 to start conversion. This method kept for compatibility.
        if not hasattr(self, 'input_folder') or not self.input_folder:
            QMessageBox.warning(self, "警告", "请在左侧拖拽或点击选择一个输入文件夹！")
            return
        QMessageBox.information(self, "提示", "请点击右侧的“🚀 开始转换”按钮来启动转换。")

    def on_folder_selected(self, folder_path):
        """当用户在拖拽区选择或拖放文件夹时触发：仅填充待转换文件列表，不自动开始转换"""
        self.input_folder = folder_path
        self.folder_path.setToolTip(folder_path)

        # collect images from folder according to recursive checkbox
        files = []
        p = Path(folder_path)
        if getattr(self, 'recursive_chk', None) and self.recursive_chk.isChecked():
            iterator = p.rglob('*')
        else:
            iterator = p.iterdir()

        for it in iterator:
            if it.is_file() and it.suffix.lower() in ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.tif', '.webp', '.tga'):
                files.append(str(it))

        # Clear existing list and populate new entries for user confirmation
        self.clear_files()
        if files:
            self.add_files(files)
            QMessageBox.information(self, "已选择文件夹", f"已找到 {len(files)} 张图片，显示在待转换列表。请确认设置后点击“🚀 开始转换”。")
        else:
            QMessageBox.information(self, "未找到图片", "所选文件夹中未发现可识别的图片。")

    def folder_conversion_finished(self, message):
        # restore main convert button
        self.convert_btn.setEnabled(True)
        self.convert_btn.setText("🚀 开始转换")
        QMessageBox.information(self, "完成", message)

    def folder_conversion_error(self, error_msg):
        self.convert_btn.setEnabled(True)
        self.convert_btn.setText("🚀 开始转换")
        QMessageBox.critical(self, "错误", error_msg)
