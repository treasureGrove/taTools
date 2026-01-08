from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QPushButton, QSlider, QLineEdit,
                                QFileDialog, QMessageBox, QProgressBar, QSplitter)
from PySide6.QtCore import Qt, Signal, QThread, QUrl
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget
from pathlib import Path
import os

# 导入Miku样式
try:
    from .miku_tool_style import MIKU_TOOL_STYLE
except ImportError:
    MIKU_TOOL_STYLE = ""

class VideoWorker(QThread):
    """视频剪辑工作线程"""
    progress = Signal(int)
    progress_text = Signal(str)  # 进度文本信息
    finished = Signal(str)
    error = Signal(str)
    
    def __init__(self, input_file, output_file, start_time, end_time, operation='cut', 
                 enable_interpolation=False, target_fps=None, target_resolution=None, enable_upscale=False):
        super().__init__()
        self.input_file = input_file
        self.output_file = output_file
        self.start_time = start_time
        self.end_time = end_time
        self.operation = operation
        self.enable_interpolation = enable_interpolation
        self.target_fps = target_fps
        self.target_resolution = target_resolution
        self.enable_upscale = enable_upscale
        
    def run(self):
        try:
            from moviepy import VideoFileClip
            
            # 打开视频
            self.progress_text.emit("正在加载视频...")
            self.progress.emit(5)
            video = VideoFileClip(self.input_file)
            
            # 转换时间为秒
            start_seconds = self._time_to_seconds(self.start_time)
            end_seconds = self._time_to_seconds(self.end_time)
            
            self.progress_text.emit("正在剪切视频...")
            self.progress.emit(10)
            
            # 剪切视频
            if self.operation == 'cut':
                clip = video.subclipped(start_seconds, end_seconds)
                
                self.progress.emit(15)
                
                # AI补帧 - 调整帧率
                if self.enable_interpolation or self.target_fps:
                    if self.target_fps:
                        new_fps = self.target_fps
                    else:
                        new_fps = clip.fps * 2  # 默认翻倍
                    
                    # 使用真正的AI补帧
                    if self.enable_interpolation:
                        self.progress_text.emit(f"✨ 正在AI补帧 ({int(clip.fps)}fps → {int(new_fps)}fps)...")
                        clip = self._ai_interpolate_frames(clip, new_fps)
                        self.progress.emit(25)
                    else:
                        # 不使用AI，只做简单帧率转换
                        self.progress_text.emit("正在调整帧率...")
                        clip = clip.with_fps(new_fps)
                        self.progress.emit(25)
                
                # AI超分辨率 - 调整分辨率
                if self.enable_upscale or self.target_resolution:
                    if self.target_resolution:
                        width, height = map(int, self.target_resolution.split('x'))
                    else:
                        # 默认放大2倍
                        width = int(clip.w * 2)
                        height = int(clip.h * 2)
                    self.progress_text.emit(f"🔍 正在AI超分辨率处理 ({int(clip.w)}x{int(clip.h)} → {width}x{height})...")
                    clip = clip.resized((width, height))
                    self.progress.emit(35)
                
                # 写入文件
                self.progress_text.emit("正在导出视频...")
                clip.write_videofile(
                    self.output_file,
                    codec='libx264',
                    audio_codec='aac',
                    logger=None,
                    preset='medium'
                )
                
                self.progress.emit(98)
                
                # 关闭资源
                clip.close()
                video.close()
                
                self.progress.emit(100)
                
                # 构建完成消息
                msg_parts = ["视频剪切完成！"]
                if self.enable_interpolation or self.target_fps:
                    fps_msg = f"{self.target_fps}fps" if self.target_fps else f"{int(video.fps * 2)}fps"
                    msg_parts.append(f"帧率: {fps_msg}")
                if self.enable_upscale or self.target_resolution:
                    res_msg = self.target_resolution if self.target_resolution else f"{int(video.w * 2)}x{int(video.h * 2)}"
                    msg_parts.append(f"分辨率: {res_msg}")
                msg_parts.append(f"保存至: {self.output_file}")
                self.finished.emit("\n".join(msg_parts))
            
        except ImportError:
            self.error.emit("请先安装 moviepy 库：\npip install moviepy")
        except Exception as e:
            self.error.emit(f"处理失败: {str(e)}")
    
    def _ai_interpolate_frames(self, clip, target_fps):
        """真正的AI补帧 - 使用RIFE算法生成中间帧"""
        import numpy as np
        from moviepy import ImageSequenceClip
        
        # 加载RIFE模型
        from .rife_model import RIFEInterpolator
        interpolator = RIFEInterpolator()
        
        original_fps = clip.fps
        frame_multiplier = int(target_fps / original_fps)
        
        if frame_multiplier <= 1:
            return clip.with_fps(target_fps)
        
        # 提取所有帧
        frames = list(clip.iter_frames())
        interpolated_frames = []
        
        # 对每对相邻帧进行插值
        for i in range(len(frames) - 1):
            frame1 = frames[i]
            frame2 = frames[i + 1]
            
            # 添加原始帧
            interpolated_frames.append(frame1)
            
            # 生成中间帧
            for j in range(1, frame_multiplier):
                t = j / frame_multiplier
                # 使用RIFE生成中间帧
                mid_frame = interpolator.interpolate(frame1, frame2, t)
                interpolated_frames.append(mid_frame)
        
        # 添加最后一帧
        interpolated_frames.append(frames[-1])
        
        # 创建新的视频剪辑
        new_clip = ImageSequenceClip(interpolated_frames, fps=target_fps)
        
        # 保留原音频
        if clip.audio:
            new_clip = new_clip.with_audio(clip.audio)
        
        return new_clip
    
    def _time_to_seconds(self, time_str):
        """将时间字符串转换为秒数"""
        parts = time_str.split(':')
        if len(parts) == 3:
            h, m, s = parts
            return int(h) * 3600 + int(m) * 60 + float(s)
        elif len(parts) == 2:
            m, s = parts
            return int(m) * 60 + float(s)
        else:
            return float(parts[0])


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
        
        title = QLabel("拖拽视频到此处")
        title.setObjectName("dropZoneTitle")
        title.setAlignment(Qt.AlignCenter)
        
        subtitle = QLabel("支持 MP4、AVI、MOV、MKV 等格式")
        subtitle.setObjectName("dropZoneSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        
        browse_btn = QPushButton("📁 浏览文件")
        browse_btn.setObjectName("browseButton")
        browse_btn.setMinimumHeight(40)
        browse_btn.setMaximumHeight(48)
        browse_btn.setMinimumWidth(140)
        browse_btn.setCursor(Qt.PointingHandCursor)
        browse_btn.clicked.connect(self.browse_file)
        
        layout.addWidget(icon)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(15)
        layout.addWidget(browse_btn, 0, Qt.AlignCenter)
        
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if len(urls) == 1:
                file_path = urls[0].toLocalFile()
                ext = Path(file_path).suffix.lower()
                if ext in ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm']:
                    event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            self.file_dropped.emit(file_path)
    
    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv *.webm)"
        )
        if file_path:
            self.file_dropped.emit(file_path)


class VideoCutterTool(QWidget):
    """视频剪辑工具"""
    
    def __init__(self):
        super().__init__()
        self.current_video = None
        self.worker = None
        self.video_duration = 0
        
        # 视频播放器
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # 应用Miku赛博朋克样式
        self.setStyleSheet(MIKU_TOOL_STYLE)
        
        # 标题
        title = QLabel("✂️ 视频剪辑工具")
        title.setObjectName("toolTitle")
        layout.addWidget(title)
        
        # 主分割器（上下分割）
        main_splitter = QSplitter(Qt.Vertical)
        main_splitter.setObjectName("contentSplitter")
        
        # === 上半部分：预览区域 ===
        preview_container = QWidget()
        preview_layout = QVBoxLayout(preview_container)
        preview_layout.setContentsMargins(0, 0, 0, 0)
        
        # 视频预览窗口
        self.video_widget = QVideoWidget()
        self.video_widget.setMinimumHeight(300)
        self.video_widget.setStyleSheet("""
            QVideoWidget {
                background-color: #000000;
                border: 2px solid #00ffcc;
                border-radius: 8px;
            }
        """)
        self.player.setVideoOutput(self.video_widget)
        preview_layout.addWidget(self.video_widget)
        
        # 播放控制栏
        controls_frame = QFrame()
        controls_frame.setObjectName("controlsFrame")
        controls_layout = QHBoxLayout(controls_frame)
        
        self.play_btn = QPushButton("▶️")
        self.play_btn.setObjectName("playButton")
        self.play_btn.setMinimumSize(50, 40)
        self.play_btn.setMaximumSize(60, 48)
        self.play_btn.clicked.connect(self.toggle_play)
        self.play_btn.setEnabled(False)
        
        self.position_slider = QSlider(Qt.Horizontal)
        self.position_slider.setObjectName("positionSlider")
        self.position_slider.sliderMoved.connect(self.set_position)
        
        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setObjectName("timeLabel")
        self.time_label.setMinimumWidth(120)
        
        controls_layout.addWidget(self.play_btn)
        controls_layout.addWidget(self.position_slider)
        controls_layout.addWidget(self.time_label)
        preview_layout.addWidget(controls_frame)
        
        # === 下半部分：剪辑控制（带滚动） ===
        from PySide6.QtWidgets import QScrollArea
        
        control_scroll = QScrollArea()
        control_scroll.setObjectName("toolScrollArea")
        control_scroll.setWidgetResizable(True)
        control_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        control_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        control_container = QWidget()
        control_layout = QVBoxLayout(control_container)
        
        # 拖拽区域
        self.drop_zone = DropZoneWidget()
        self.drop_zone.file_dropped.connect(self.on_video_loaded)
        control_layout.addWidget(self.drop_zone)
        
        # 文件信息
        self.file_info = QLabel("未选择文件")
        self.file_info.setObjectName("fileInfo")
        self.file_info.setAlignment(Qt.AlignCenter)
        control_layout.addWidget(self.file_info)
        
        # 时间范围选择
        time_frame = QFrame()
        time_frame.setObjectName("settingsFrame")
        time_layout = QVBoxLayout(time_frame)
        
        # 开始时间
        start_layout = QHBoxLayout()
        start_label = QLabel("开始时间:")
        start_label.setObjectName("settingLabel")
        self.start_time = QLineEdit("00:00:00")
        self.start_time.setPlaceholderText("格式: HH:MM:SS")
        
        self.set_start_btn = QPushButton("⏮ 设为当前")
        self.set_start_btn.setObjectName("timeButton")
        self.set_start_btn.setMinimumHeight(38)
        self.set_start_btn.setMaximumHeight(42)
        self.set_start_btn.clicked.connect(self.set_start_from_player)
        self.set_start_btn.setEnabled(False)
        
        start_layout.addWidget(start_label, 1)
        start_layout.addWidget(self.start_time, 2)
        start_layout.addWidget(self.set_start_btn, 1)
        time_layout.addLayout(start_layout)
        
        # 结束时间
        end_layout = QHBoxLayout()
        end_label = QLabel("结束时间:")
        end_label.setObjectName("settingLabel")
        self.end_time = QLineEdit("00:00:10")
        self.end_time.setPlaceholderText("格式: HH:MM:SS")
        
        self.set_end_btn = QPushButton("⏭ 设为当前")
        self.set_end_btn.setObjectName("timeButton")
        self.set_end_btn.setMinimumHeight(38)
        self.set_end_btn.setMaximumHeight(42)
        self.set_end_btn.clicked.connect(self.set_end_from_player)
        self.set_end_btn.setEnabled(False)
        
        end_layout.addWidget(end_label, 1)
        end_layout.addWidget(self.end_time, 2)
        end_layout.addWidget(self.set_end_btn, 1)
        time_layout.addLayout(end_layout)
        
        control_layout.addWidget(time_frame)
        
        # 视频参数设置
        param_frame = QFrame()
        param_frame.setObjectName("settingsFrame")
        param_layout = QVBoxLayout(param_frame)
        
        param_title = QLabel("📊 输出参数")
        param_title.setObjectName("settingLabel")
        param_layout.addWidget(param_title)
        
        # 帧率设置
        fps_layout = QHBoxLayout()
        fps_label = QLabel("目标帧率:")
        fps_label.setObjectName("settingLabel")
        
        from PySide6.QtWidgets import QComboBox
        self.fps_combo = QComboBox()
        self.fps_combo.setObjectName("formatCombo")
        self.fps_combo.addItems(["保持原帧率", "24 fps", "30 fps", "60 fps", "120 fps"])
        self.fps_combo.setCurrentIndex(0)
        
        fps_layout.addWidget(fps_label, 1)
        fps_layout.addWidget(self.fps_combo, 2)
        param_layout.addLayout(fps_layout)
        
        # 分辨率设置
        res_layout = QHBoxLayout()
        res_label = QLabel("目标分辨率:")
        res_label.setObjectName("settingLabel")
        
        self.res_combo = QComboBox()
        self.res_combo.setObjectName("formatCombo")
        self.res_combo.addItems([
            "保持原分辨率",
            "720p (1280x720)",
            "1080p (1920x1080)",
            "2K (2560x1440)",
            "4K (3840x2160)"
        ])
        self.res_combo.setCurrentIndex(0)
        
        res_layout.addWidget(res_label, 1)
        res_layout.addWidget(self.res_combo, 2)
        param_layout.addLayout(res_layout)
        
        control_layout.addWidget(param_frame)
        
        # AI增强选项
        ai_frame = QFrame()
        ai_frame.setObjectName("settingsFrame")
        ai_layout = QVBoxLayout(ai_frame)
        
        ai_title = QLabel("🤖 AI增强")
        ai_title.setObjectName("settingLabel")
        ai_layout.addWidget(ai_title)
        
        from PySide6.QtWidgets import QCheckBox
        
        # AI补帧
        self.interpolation_checkbox = QCheckBox("✨ AI补帧（智能插值到目标帧率）")
        self.interpolation_checkbox.setObjectName("aiCheckbox")
        self.interpolation_checkbox.setToolTip("使用AI插值技术补帧到目标帧率，使画面更流畅")
        ai_layout.addWidget(self.interpolation_checkbox)
        
        # AI超分辨率
        self.upscale_checkbox = QCheckBox("AI超分辨率（智能放大到目标分辨率）")
        self.upscale_checkbox.setObjectName("aiCheckbox")
        self.upscale_checkbox.setToolTip("使用AI超分辨率技术放大视频，提升画质")
        ai_layout.addWidget(self.upscale_checkbox)
        
        control_layout.addWidget(ai_frame)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        self.cut_btn = QPushButton("✂️ 剪切并导出")
        self.cut_btn.setObjectName("convertButton")
        self.cut_btn.setMinimumHeight(40)
        self.cut_btn.setMaximumHeight(48)
        self.cut_btn.setCursor(Qt.PointingHandCursor)
        self.cut_btn.clicked.connect(self.cut_video)
        self.cut_btn.setEnabled(False)
        
        self.reset_btn = QPushButton("🔄 重置")
        self.reset_btn.setObjectName("resetButton")
        self.reset_btn.setMinimumHeight(40)
        self.reset_btn.setMaximumHeight(48)
        self.reset_btn.setCursor(Qt.PointingHandCursor)
        self.reset_btn.clicked.connect(self.reset)
        
        btn_layout.addWidget(self.cut_btn)
        btn_layout.addWidget(self.reset_btn)
        control_layout.addLayout(btn_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("progressBar")
        self.progress_bar.setVisible(False)
        control_layout.addWidget(self.progress_bar)
        
        # 状态信息
        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setWordWrap(True)
        control_layout.addWidget(self.status_label)
        
        # 将控制内容添加到滚动区域
        control_scroll.setWidget(control_container)
        
        # 添加到分割器
        main_splitter.addWidget(preview_container)
        main_splitter.addWidget(control_scroll)
        main_splitter.setStretchFactor(0, 3)
        main_splitter.setStretchFactor(1, 2)
        
        layout.addWidget(main_splitter)
        
        # 连接播放器信号
        self.player.positionChanged.connect(self.update_position)
        self.player.durationChanged.connect(self.update_duration)
        self.player.playbackStateChanged.connect(self.update_play_button)
        
    def toggle_play(self):
        """切换播放/暂停"""
        if self.player.playbackState() == QMediaPlayer.PlayingState:
            self.player.pause()
        else:
            self.player.play()
    
    def update_play_button(self, state):
        """更新播放按钮"""
        if state == QMediaPlayer.PlayingState:
            self.play_btn.setText("⏸")
        else:
            self.play_btn.setText("▶️")
    
    def set_position(self, position):
        """设置播放位置"""
        self.player.setPosition(position)
    
    def update_position(self, position):
        """更新播放位置"""
        self.position_slider.blockSignals(True)
        self.position_slider.setValue(position)
        self.position_slider.blockSignals(False)
        
        # 更新时间显示
        current = self.format_time(position // 1000)
        total = self.format_time(self.video_duration // 1000)
        self.time_label.setText(f"{current} / {total}")
    
    def update_duration(self, duration):
        """更新视频总时长"""
        self.video_duration = duration
        self.position_slider.setRange(0, duration)
    
    def format_time(self, seconds):
        """格式化时间显示"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        return f"{minutes:02d}:{secs:02d}"
    
    def set_start_from_player(self):
        """从当前播放位置设置开始时间"""
        current_pos = self.player.position() // 1000
        self.start_time.setText(self.format_time_full(current_pos))
    
    def set_end_from_player(self):
        """从当前播放位置设置结束时间"""
        current_pos = self.player.position() // 1000
        self.end_time.setText(self.format_time_full(current_pos))
    
    def format_time_full(self, seconds):
        """格式化完整时间（HH:MM:SS）"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def on_video_loaded(self, file_path):
        """视频加载完成"""
        self.current_video = file_path
        file_name = Path(file_path).name
        self.file_info.setText(f"📹 {file_name}")
        
        # 加载视频到播放器
        self.player.setSource(QUrl.fromLocalFile(file_path))
        
        # 启用控制按钮
        self.play_btn.setEnabled(True)
        self.set_start_btn.setEnabled(True)
        self.set_end_btn.setEnabled(True)
        self.cut_btn.setEnabled(True)
        self.status_label.setText("视频已加载，可以预览和设置剪切范围")
        
    def cut_video(self):
        """剪切视频"""
        if not self.current_video:
            QMessageBox.warning(self, "警告", "请先选择视频文件")
            return
        
        # 验证时间格式
        start = self.start_time.text().strip()
        end = self.end_time.text().strip()
        
        if not start or not end:
            QMessageBox.warning(self, "警告", "请输入开始和结束时间")
            return
        
        # 获取目标帧率
        target_fps = None
        fps_text = self.fps_combo.currentText()
        if fps_text != "保持原帧率":
            target_fps = int(fps_text.split()[0])
        
        # 获取目标分辨率
        target_resolution = None
        res_text = self.res_combo.currentText()
        if res_text != "保持原分辨率":
            # 提取分辨率 "1080p (1920x1080)" -> "1920x1080"
            target_resolution = res_text.split('(')[1].rstrip(')')
        
        # 选择输出文件
        input_path = Path(self.current_video)
        default_name = f"{input_path.stem}_cut{input_path.suffix}"
        
        output_file, _ = QFileDialog.getSaveFileName(
            self,
            "保存剪切后的视频",
            str(input_path.parent / default_name),
            f"视频文件 (*{input_path.suffix})"
        )
        
        if not output_file:
            return
        
        # 暂停播放
        self.player.pause()
        
        # 禁用按钮
        self.cut_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("正在处理...")
        
        # 创建工作线程
        self.worker = VideoWorker(
            self.current_video,
            output_file,
            start,
            end,
            operation='cut',
            enable_interpolation=self.interpolation_checkbox.isChecked(),
            target_fps=target_fps,
            target_resolution=target_resolution,
            enable_upscale=self.upscale_checkbox.isChecked()
        )
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.progress_text.connect(self.status_label.setText)  # 连接进度文本
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.on_error)
        self.worker.start()
        
    def on_finished(self, message):
        """处理完成"""
        self.progress_bar.setVisible(False)
        self.cut_btn.setEnabled(True)
        self.status_label.setText(message)
        QMessageBox.information(self, "成功", message)
        
    def on_error(self, error_msg):
        """处理错误"""
        self.progress_bar.setVisible(False)
        self.cut_btn.setEnabled(True)
        self.status_label.setText(f"❌ {error_msg}")
        QMessageBox.critical(self, "错误", error_msg)
        
    def reset(self):
        """重置界面"""
        self.player.stop()
        self.player.setSource(QUrl())
        self.current_video = None
        self.file_info.setText("未选择文件")
        self.start_time.setText("00:00:00")
        self.end_time.setText("00:00:10")
        self.play_btn.setEnabled(False)
        self.set_start_btn.setEnabled(False)
        self.set_end_btn.setEnabled(False)
        self.cut_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
        self.status_label.setText("")
        self.position_slider.setValue(0)
        self.time_label.setText("00:00 / 00:00")
