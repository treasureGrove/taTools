from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QPushButton, QComboBox, QFileDialog,
                                QProgressBar, QMessageBox, QTextEdit, QCheckBox,
                                QSpinBox, QGroupBox, QRadioButton, QButtonGroup)
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QFont
from pathlib import Path
import os
import json
import datetime
import threading
from utils.whisper_model_manager import get_model_manager

# 导入Miku样式
try:
    from .miku_tool_style import MIKU_TOOL_STYLE
except ImportError:
    MIKU_TOOL_STYLE = ""

# 配置 moviepy 使用 imageio-ffmpeg
try:
    import imageio_ffmpeg
    os.environ["IMAGEIO_FFMPEG_EXE"] = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    pass


class SubtitleWorker(QThread):
    """字幕生成工作线程"""
    progress = Signal(int)
    progress_text = Signal(str)
    finished = Signal(str)
    error = Signal(str)
    subtitle_generated = Signal(str)  # 生成的字幕内容
    
    def __init__(self, video_path, model_size='base', language='auto', 
                 output_format='srt', translate_to_english=False, 
                 word_timestamps=False, max_line_length=42):
        super().__init__()
        self.video_path = video_path
        self.model_size = model_size
        self.language = language if language != 'auto' else None
        self.output_format = output_format
        self.translate_to_english = translate_to_english
        self.word_timestamps = word_timestamps
        self.max_line_length = max_line_length
        
    def run(self):
        try:
            import whisper
            import subprocess
            import tempfile
            from moviepy.editor import VideoFileClip
            
            # 使用模型管理器
            model_manager = get_model_manager()
            
            # 检查模型是否已下载
            if not model_manager.is_model_downloaded(self.model_size):
                self.progress_text.emit(f"首次使用，正在下载模型 {self.model_size}...")
                self.progress.emit(5)
                
                def download_progress(percent, msg):
                    self.progress_text.emit(msg)
                    self.progress.emit(5 + int(percent * 0.1))  # 5-15%
                
                success = model_manager.download_model_if_needed(
                    self.model_size, 
                    progress_callback=download_progress
                )
                
                if not success:
                    self.error.emit(f"模型下载失败\n请检查网络连接或手动安装 openai-whisper")
                    return
            
            self.progress_text.emit(f"正在加载模型 {self.model_size}...")
            self.progress.emit(15)
            
            # 加载模型（使用模型管理器）
            try:
                model = model_manager.load_model(self.model_size)
                self.progress_text.emit(f"✓ 模型加载成功: {self.model_size}")
            except Exception as e:
                self.error.emit(f"模型加载失败: {str(e)}\n请确保已安装 openai-whisper")
                return
            
            self.progress.emit(20)
            
            # 提取音频
            self.progress_text.emit("正在提取音频...")
            audio_path = None
            try:
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_audio:
                    audio_path = tmp_audio.name
                
                video = VideoFileClip(self.video_path)
                video.audio.write_audiofile(audio_path, fps=16000, logger=None)
                video.close()
                
                self.progress_text.emit("✓ 音频提取完成")
            except Exception as e:
                self.error.emit(f"音频提取失败: {str(e)}")
                return
            
            self.progress.emit(30)
            
            # 语音识别
            self.progress_text.emit("正在进行语音识别...")
            try:
                result = model.transcribe(
                    audio_path,
                    language=self.language,
                    task='translate' if self.translate_to_english else 'transcribe',
                    word_timestamps=self.word_timestamps,
                    verbose=False
                )
                self.progress_text.emit("✓ 语音识别完成")
            except Exception as e:
                self.error.emit(f"语音识别失败: {str(e)}")
                if audio_path and os.path.exists(audio_path):
                    os.remove(audio_path)
                return
            
            self.progress.emit(80)
            
            # 生成字幕文件
            self.progress_text.emit("正在生成字幕文件...")
            video_path = Path(self.video_path)
            output_path = video_path.parent / f"{video_path.stem}.{self.output_format}"
            
            try:
                if self.output_format == 'srt':
                    subtitle_content = self._generate_srt(result['segments'])
                elif self.output_format == 'vtt':
                    subtitle_content = self._generate_vtt(result['segments'])
                elif self.output_format == 'ass':
                    subtitle_content = self._generate_ass(result['segments'])
                elif self.output_format == 'txt':
                    subtitle_content = self._generate_txt(result['segments'])
                elif self.output_format == 'json':
                    subtitle_content = json.dumps(result, ensure_ascii=False, indent=2)
                else:
                    subtitle_content = self._generate_srt(result['segments'])
                
                # 保存字幕文件
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(subtitle_content)
                
                self.subtitle_generated.emit(subtitle_content)
                self.progress_text.emit(f"✓ 字幕已保存: {output_path.name}")
            except Exception as e:
                self.error.emit(f"字幕文件生成失败: {str(e)}")
                if audio_path and os.path.exists(audio_path):
                    os.remove(audio_path)
                return
            
            # 清理临时文件
            if audio_path and os.path.exists(audio_path):
                try:
                    os.remove(audio_path)
                except:
                    pass
            
            self.progress.emit(100)
            self.finished.emit(f"字幕生成成功！\n保存位置: {output_path}")
            
        except Exception as e:
            self.error.emit(f"处理失败: {str(e)}")
    
    def _format_timestamp(self, seconds, format='srt'):
        """格式化时间戳"""
        td = datetime.timedelta(seconds=seconds)
        hours = td.seconds // 3600
        minutes = (td.seconds % 3600) // 60
        secs = td.seconds % 60
        millisecs = td.microseconds // 1000
        
        if format == 'srt':
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"
        elif format == 'vtt':
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:03d}"
        elif format == 'ass':
            centisecs = millisecs // 10
            return f"{hours:01d}:{minutes:02d}:{secs:02d}.{centisecs:02d}"
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def _split_long_text(self, text, max_length):
        """分割过长的文本"""
        if len(text) <= max_length:
            return [text]
        
        words = text.split()
        lines = []
        current_line = []
        current_length = 0
        
        for word in words:
            word_length = len(word) + 1  # +1 for space
            if current_length + word_length > max_length and current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
                current_length = word_length
            else:
                current_line.append(word)
                current_length += word_length
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def _generate_srt(self, segments):
        """生成SRT格式字幕"""
        srt_content = []
        index = 1
        
        for segment in segments:
            text = segment['text'].strip()
            if not text:
                continue
            
            # 分割过长的文本
            lines = self._split_long_text(text, self.max_line_length)
            
            for line in lines:
                start = self._format_timestamp(segment['start'], 'srt')
                end = self._format_timestamp(segment['end'], 'srt')
                
                srt_content.append(f"{index}")
                srt_content.append(f"{start} --> {end}")
                srt_content.append(line)
                srt_content.append("")
                
                index += 1
        
        return '\n'.join(srt_content)
    
    def _generate_vtt(self, segments):
        """生成VTT格式字幕"""
        vtt_content = ["WEBVTT", ""]
        
        for segment in segments:
            text = segment['text'].strip()
            if not text:
                continue
            
            lines = self._split_long_text(text, self.max_line_length)
            
            for line in lines:
                start = self._format_timestamp(segment['start'], 'vtt')
                end = self._format_timestamp(segment['end'], 'vtt')
                
                vtt_content.append(f"{start} --> {end}")
                vtt_content.append(line)
                vtt_content.append("")
        
        return '\n'.join(vtt_content)
    
    def _generate_ass(self, segments):
        """生成ASS格式字幕"""
        ass_header = """[Script Info]
Title: Auto-Generated Subtitles
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: None

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,20,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,2,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        ass_content = [ass_header]
        
        for segment in segments:
            text = segment['text'].strip()
            if not text:
                continue
            
            # ASS使用\\N作为换行符
            lines = self._split_long_text(text, self.max_line_length)
            text_with_breaks = '\\N'.join(lines)
            
            start = self._format_timestamp(segment['start'], 'ass')
            end = self._format_timestamp(segment['end'], 'ass')
            
            ass_content.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text_with_breaks}")
        
        return '\n'.join(ass_content)
    
    def _generate_txt(self, segments):
        """生成纯文本格式"""
        txt_content = []
        
        for segment in segments:
            text = segment['text'].strip()
            if text:
                start = self._format_timestamp(segment['start'], 'txt')
                txt_content.append(f"[{start}] {text}")
        
        return '\n'.join(txt_content)


class DropZoneWidget(QFrame):
    """拖拽区域组件"""
    file_dropped = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.setObjectName("dropZone")
        self.setAcceptDrops(True)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        icon = QLabel("🎬")
        icon.setObjectName("dropZoneIcon")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 72px;")
        
        title = QLabel("拖拽视频文件到此处")
        title.setObjectName("dropZoneTitle")
        title.setAlignment(Qt.AlignCenter)
        
        subtitle = QLabel("支持 MP4、AVI、MKV、MOV 等格式")
        subtitle.setObjectName("dropZoneSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        
        browse_btn = QPushButton("📁 浏览文件")
        browse_btn.setObjectName("browseButton")
        browse_btn.setMinimumHeight(40)
        browse_btn.setCursor(Qt.PointingHandCursor)
        browse_btn.clicked.connect(self.browse_file)
        
        layout.addWidget(icon)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(15)
        layout.addWidget(browse_btn, 0, Qt.AlignCenter)
        
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setObjectName("dropZoneHover")
            self.style().unpolish(self)
            self.style().polish(self)
            
    def dragLeaveEvent(self, event):
        self.setObjectName("dropZone")
        self.style().unpolish(self)
        self.style().polish(self)
        
    def dropEvent(self, event: QDropEvent):
        self.setObjectName("dropZone")
        self.style().unpolish(self)
        self.style().polish(self)
        
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if Path(file_path).suffix.lower() in ['.mp4', '.avi', '.mkv', '.mov', '.flv', '.wmv', '.webm']:
                self.file_dropped.emit(file_path)
            else:
                QMessageBox.warning(self, "文件格式错误", "请选择有效的视频文件")
    
    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mkv *.mov *.flv *.wmv *.webm);;所有文件 (*.*)"
        )
        if file_path:
            self.file_dropped.emit(file_path)


class SubtitleGeneratorTool(QWidget):
    """自动字幕生成工具"""
    
    def __init__(self):
        super().__init__()
        self.video_path = None
        self.worker = None
        self.model_manager = get_model_manager()
        
        # 应用Miku赛博朋克样式
        self.setStyleSheet(MIKU_TOOL_STYLE)
        
        self.setup_ui()
        self.apply_styles()
        # 更新初始模型状态
        self._update_model_status()
        # 后台预加载默认模型
        self._preload_default_model()
        
    def _preload_default_model(self):
        """后台预加载默认模型"""
        from PySide6.QtCore import QTimer, Signal, QObject
        
        class PreloadSignals(QObject):
            finished = Signal()
        
        signals = PreloadSignals()
        signals.finished.connect(self._update_model_status)
        
        def preload():
            try:
                # 检查是否已安装whisper
                import whisper
                
                # 检查并下载默认模型（不阻塞UI）
                if not self.model_manager.is_model_downloaded('base'):
                    print("正在后台下载默认Whisper模型...")
                    self.model_manager.download_model_if_needed('base')
                    print("默认模型已就绪")
                    signals.finished.emit()
            except ImportError:
                print("Whisper未安装，跳过模型预加载")
            except Exception as e:
                print(f"模型预加载失败: {e}")
        
        # 延迟500ms后开始预加载，避免影响界面启动速度
        QTimer.singleShot(500, lambda: threading.Thread(target=preload, daemon=True).start())
        
    def setup_ui(self):
        """设置UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        title = QLabel("💬 自动字幕生成器")
        title.setObjectName("toolTitle")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        # 拖拽区域
        self.drop_zone = DropZoneWidget()
        self.drop_zone.file_dropped.connect(self.on_file_selected)
        main_layout.addWidget(self.drop_zone)
        
        # 文件信息
        self.file_label = QLabel("未选择文件")
        self.file_label.setObjectName("fileLabel")
        self.file_label.setAlignment(Qt.AlignCenter)
        self.file_label.setVisible(False)
        main_layout.addWidget(self.file_label)
        
        # 设置区域
        settings_group = QGroupBox("识别设置")
        settings_layout = QVBoxLayout()
        
        # 模型大小选择
        model_layout = QHBoxLayout()
        model_layout.addWidget(QLabel("模型大小:"))
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "tiny (最快，准确度较低)",
            "base (推荐，平衡速度和准确度) ✓",
            "small (较准确)",
            "medium (很准确)",
            "large (最准确，但很慢)"
        ])
        self.model_combo.setCurrentIndex(1)  # 默认选择base
        self.model_combo.currentIndexChanged.connect(self._on_model_changed)
        model_layout.addWidget(self.model_combo, 1)
        
        # 模型状态标签
        self.model_status_label = QLabel("")
        self.model_status_label.setStyleSheet("color: #888; font-size: 11px;")
        model_layout.addWidget(self.model_status_label)
        
        settings_layout.addLayout(model_layout)
        
        # 语言选择
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel("识别语言:"))
        self.language_combo = QComboBox()
        self.language_combo.addItems([
            "auto (自动检测)",
            "zh (中文)",
            "en (英语)",
            "ja (日语)",
            "ko (韩语)",
            "fr (法语)",
            "de (德语)",
            "es (西班牙语)",
            "ru (俄语)",
            "ar (阿拉伯语)"
        ])
        lang_layout.addWidget(self.language_combo, 1)
        settings_layout.addLayout(lang_layout)
        
        # 输出格式
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("字幕格式:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems([
            "srt (SubRip，通用)",
            "vtt (WebVTT，网页)",
            "ass (Advanced SSA，高级)",
            "txt (纯文本)",
            "json (JSON数据)"
        ])
        format_layout.addWidget(self.format_combo, 1)
        settings_layout.addLayout(format_layout)
        
        # 高级选项
        self.translate_check = QCheckBox("翻译为英文")
        settings_layout.addWidget(self.translate_check)
        
        self.word_timestamps_check = QCheckBox("生成单词级时间戳（更精确但更慢）")
        settings_layout.addWidget(self.word_timestamps_check)
        
        # 每行最大字符数
        line_length_layout = QHBoxLayout()
        line_length_layout.addWidget(QLabel("每行最大字符数:"))
        self.line_length_spin = QSpinBox()
        self.line_length_spin.setRange(20, 100)
        self.line_length_spin.setValue(42)
        line_length_layout.addWidget(self.line_length_spin)
        line_length_layout.addStretch()
        settings_layout.addLayout(line_length_layout)
        
        settings_group.setLayout(settings_layout)
        main_layout.addWidget(settings_group)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("🚀 开始生成字幕")
        self.start_btn.setObjectName("primaryButton")
        self.start_btn.setMinimumHeight(45)
        self.start_btn.setCursor(Qt.PointingHandCursor)
        self.start_btn.clicked.connect(self.start_generation)
        self.start_btn.setEnabled(False)
        
        self.clear_btn = QPushButton("🔄 清除")
        self.clear_btn.setObjectName("secondaryButton")
        self.clear_btn.setMinimumHeight(45)
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear_all)
        
        button_layout.addWidget(self.start_btn, 2)
        button_layout.addWidget(self.clear_btn, 1)
        main_layout.addLayout(button_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("progressBar")
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)
        
        # 进度文本
        self.progress_label = QLabel("")
        self.progress_label.setObjectName("progressLabel")
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.progress_label.setVisible(False)
        main_layout.addWidget(self.progress_label)
        
        # 字幕预览
        preview_group = QGroupBox("字幕预览")
        preview_layout = QVBoxLayout()
        
        self.subtitle_preview = QTextEdit()
        self.subtitle_preview.setReadOnly(True)
        self.subtitle_preview.setPlaceholderText("字幕生成后将在此显示...")
        preview_font = QFont("Consolas", 10)
        self.subtitle_preview.setFont(preview_font)
        preview_layout.addWidget(self.subtitle_preview)
        
        preview_group.setLayout(preview_layout)
        main_layout.addWidget(preview_group)
        
        main_layout.addStretch()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #444;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
    
    def on_file_selected(self, file_path):
        """文件选择回调"""
        self.video_path = file_path
        file_name = Path(file_path).name
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
        
        self.file_label.setText(f"📹 {file_name} ({file_size:.1f} MB)")
        self.file_label.setVisible(True)
        self.start_btn.setEnabled(True)
        self.drop_zone.setVisible(False)
        
        # 检查当前选择的模型状态
        self._update_model_status()
    
    def _on_model_changed(self, index):
        """模型选择改变"""
        self._update_model_status()
    
    def _update_model_status(self):
        """更新模型状态显示"""
        model_text = self.model_combo.currentText()
        model_name = model_text.split()[0]  # 提取模型名称
        
        try:
            if self.model_manager.is_model_downloaded(model_name):
                self.model_status_label.setText("✓ 已下载")
                self.model_status_label.setStyleSheet("color: #00cc88; font-size: 11px;")
            else:
                size = self.model_manager.get_model_size(model_name)
                self.model_status_label.setText(f"⬇ 需下载 ({size})")
                self.model_status_label.setStyleSheet("color: #ff9900; font-size: 11px;")
        except Exception:
            self.model_status_label.setText("")
    
    def start_generation(self):
        """开始生成字幕"""
        if not self.video_path:
            QMessageBox.warning(self, "错误", "请先选择视频文件")
            return
        
        # 检查依赖
        try:
            import whisper
        except ImportError:
            reply = QMessageBox.question(
                self,
                "缺少依赖",
                "需要安装 openai-whisper 才能使用此功能。\n\n是否现在安装？",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.install_whisper()
            return
        
        # 获取设置
        model_size = self.model_combo.currentText().split()[0]
        language = self.language_combo.currentText().split()[0]
        output_format = self.format_combo.currentText().split()[0]
        translate = self.translate_check.isChecked()
        word_timestamps = self.word_timestamps_check.isChecked()
        max_line_length = self.line_length_spin.value()
        
        # 禁用按钮
        self.start_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_label.setVisible(True)
        self.progress_label.setText("准备中...")
        self.subtitle_preview.clear()
        
        # 创建工作线程
        self.worker = SubtitleWorker(
            self.video_path,
            model_size,
            language,
            output_format,
            translate,
            word_timestamps,
            max_line_length
        )
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.progress_text.connect(self.progress_label.setText)
        self.worker.finished.connect(self.generation_finished)
        self.worker.error.connect(self.generation_error)
        self.worker.subtitle_generated.connect(self.subtitle_preview.setText)
        self.worker.start()
    
    def generation_finished(self, message):
        """生成完成"""
        self.start_btn.setEnabled(True)
        self.progress_label.setText("✅ " + message)
        QMessageBox.information(self, "完成", message)
    
    def generation_error(self, error_msg):
        """生成错误"""
        self.start_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.progress_label.setText("❌ " + error_msg)
        QMessageBox.critical(self, "错误", error_msg)
    
    def clear_all(self):
        """清除所有"""
        self.video_path = None
        self.file_label.setVisible(False)
        self.drop_zone.setVisible(True)
        self.start_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
        self.progress_bar.setValue(0)
        self.progress_label.setVisible(False)
        self.subtitle_preview.clear()
    
    def install_whisper(self):
        """安装whisper"""
        QMessageBox.information(
            self,
            "安装说明",
            "请在终端中运行以下命令安装：\n\n"
            "pip install openai-whisper\n\n"
            "或者：\n\n"
            "pip install git+https://github.com/openai/whisper.git"
        )
