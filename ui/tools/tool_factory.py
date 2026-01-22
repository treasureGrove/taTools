from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

# Static imports for PyInstaller compatibility
try:
    from .ai_chat import AIChatTool
except ImportError as e:
    print(f"Import AIChatTool failed: {e}")
    AIChatTool = None

try:
    from .image_converter import ImageConverterTool
except ImportError as e:
    print(f"Import ImageConverterTool failed: {e}")
    ImageConverterTool = None

try:
    from .image_viewer import ImageViewerTool
except ImportError as e:
    print(f"Import ImageViewerTool failed: {e}")
    ImageViewerTool = None

try:
    from .video_cutter import VideoCutterTool
except ImportError as e:
    print(f"Import VideoCutterTool failed: {e}")
    VideoCutterTool = None

try:
    from .subtitle_generator import SubtitleGeneratorTool
except ImportError as e:
    print(f"Import SubtitleGeneratorTool failed: {e}")
    SubtitleGeneratorTool = None

try:
    from .uasset_reader import UAssetReaderTool
except ImportError as e:
    print(f"Import UAssetReaderTool failed: {e}")
    UAssetReaderTool = None


class ToolFactory:
    """Tool factory: create tool widgets by id."""

    @staticmethod
    def create_tool(tool_id):
        tool_class_map = {
            'ai_chat': (AIChatTool, 'AI Chat'),
            'image_converter': (ImageConverterTool, 'Image Converter'),
            'image_viewer': (ImageViewerTool, 'Image Viewer'),
            'video_cutter': (VideoCutterTool, 'Video Cutter'),
            'subtitle_generator': (SubtitleGeneratorTool, 'Subtitle Generator'),
            'uasset_reader': (UAssetReaderTool, 'UE5 UAsset Reader'),
        }

        placeholder_tools = {
            'audio_converter': 'Audio Converter',
            'vocal_separator': 'Vocal Separator',
            'pitch_adjuster': 'Pitch Adjuster',
            'video_merger': 'Video Merger',
            'csv_analyzer': 'CSV Analyzer',
            'json_formatter': 'JSON Formatter',
            'data_cleaner': 'Data Cleaner',
        }

        if tool_id in placeholder_tools:
            return ToolFactory._create_placeholder(placeholder_tools[tool_id])

        if tool_id not in tool_class_map:
            return None

        tool_class, title = tool_class_map[tool_id]
        if tool_class is None:
            return ToolFactory._create_error_placeholder(title, "Tool module not loaded")

        try:
            tool_instance = tool_class()
            tool_instance.setWindowTitle(title)
            return tool_instance
        except Exception as e:
            print(f"Create tool failed {tool_id}: {e}")
            import traceback
            traceback.print_exc()
            return ToolFactory._create_error_placeholder(title, f"Load failed: {e}")

    @staticmethod
    def _create_placeholder(title):
        placeholder = QWidget()
        placeholder.setWindowTitle(title)
        placeholder.setObjectName("placeholderWidget")

        layout = QVBoxLayout(placeholder)
        layout.setAlignment(Qt.AlignCenter)

        icon = QLabel("??")
        icon.setObjectName("placeholderIcon")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 72px;")

        title_label = QLabel(title)
        title_label.setObjectName("placeholderTitle")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #00ffcc; margin: 20px;")

        info = QLabel("This tool is under development. Please wait...")
        info.setObjectName("placeholderInfo")
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("font-size: 16px; color: #888888;")

        layout.addWidget(icon)
        layout.addWidget(title_label)
        layout.addWidget(info)
        return placeholder

    @staticmethod
    def _create_error_placeholder(title, error_msg):
        placeholder = QWidget()
        placeholder.setWindowTitle(title)
        placeholder.setObjectName("errorPlaceholderWidget")

        layout = QVBoxLayout(placeholder)
        layout.setAlignment(Qt.AlignCenter)

        icon = QLabel("?")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 72px;")

        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #ff4444; margin: 20px;")

        error_label = QLabel(f"Load failed:\n{error_msg}")
        error_label.setAlignment(Qt.AlignCenter)
        error_label.setWordWrap(True)
        error_label.setStyleSheet("font-size: 14px; color: #ff8888; padding: 10px;")

        layout.addWidget(icon)
        layout.addWidget(title_label)
        layout.addWidget(error_label)
        return placeholder

    @staticmethod
    def get_tool_info(tool_id):
        tool_info = {
            'ai_chat': {
                'name': 'AI Chat',
                'icon': '??',
                'description': 'Chat with AI models',
                'category': 'AI',
                'implemented': True,
            },
            'image_converter': {
                'name': 'Image Converter',
                'icon': '???',
                'description': 'Batch convert images',
                'category': 'Image/Video',
                'implemented': True,
            },
            'image_viewer': {
                'name': 'Image Viewer',
                'icon': '??',
                'description': 'Preview images in batch',
                'category': 'Image/Video',
                'implemented': True,
            },
            'video_cutter': {
                'name': 'Video Cutter',
                'icon': '??',
                'description': 'Cut and edit videos',
                'category': 'Image/Video',
                'implemented': True,
            },
            'subtitle_generator': {
                'name': 'Subtitle Generator',
                'icon': '??',
                'description': 'Generate subtitles automatically',
                'category': 'Image/Video',
                'implemented': True,
            },
            'uasset_reader': {
                'name': 'UE5 UAsset Reader',
                'icon': '??',
                'description': 'Parse UE5 uasset files',
                'category': 'Game Dev',
                'implemented': True,
            },
        }
        return tool_info.get(tool_id, {})
