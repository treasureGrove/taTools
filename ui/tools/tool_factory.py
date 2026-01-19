from PySide6.QtWidgets import QWidget, QMessageBox, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

# 静态导入所有工具类（兼容PyInstaller打包）
try:
    from .ai_chat import AIChatTool
except ImportError as e:
    print(f"导入AIChatTool失败: {e}")
    AIChatTool = None

try:
    from .image_converter import ImageConverterTool
except ImportError as e:
    print(f"导入ImageConverterTool失败: {e}")
    ImageConverterTool = None

try:
    from .image_viewer import ImageViewerTool
except ImportError as e:
    print(f"导入ImageViewerTool失败: {e}")
    ImageViewerTool = None

try:
    from .video_cutter import VideoCutterTool
except ImportError as e:
    print(f"导入VideoCutterTool失败: {e}")
    VideoCutterTool = None

try:
    from .subtitle_generator import SubtitleGeneratorTool
except ImportError as e:
    print(f"导入SubtitleGeneratorTool失败: {e}")
    SubtitleGeneratorTool = None

try:
    from .uasset_reader import UAssetReaderTool
except ImportError as e:
    print(f"导入UAssetReaderTool失败: {e}")
    UAssetReaderTool = None


class ToolFactory:
    """工具工厂 - 负责创建各种工具实例"""
    
    @staticmethod
    def create_tool(tool_id):
        """
        根据工具ID创建工具实例
        
        Args:
            tool_id: 工具唯一标识符
            
        Returns:
            QWidget: 工具组件实例
        """
        # 工具类映射（使用静态导入的类）
        tool_class_map = {
            'ai_chat': (AIChatTool, '🤖 AI对话助手'),
            'image_converter': (ImageConverterTool, '🖼️ 图片格式转换器'),
            'image_viewer': (ImageViewerTool, '📷 图片批量预览器'),
            'video_cutter': (VideoCutterTool, '✂️ 视频剪辑工具'),
            'subtitle_generator': (SubtitleGeneratorTool, '💬 自动字幕生成器'),
            'uasset_reader': (UAssetReaderTool, '🎮 UE5 UAsset读取器'),
        }
        
        # 未实现的工具
        placeholder_tools = {
            'audio_converter': '🎵 音频格式转换器',
            'vocal_separator': '🎤 人声分离工具',
            'pitch_adjuster': '🎼 音调调整器',
            'video_merger': '🎬 视频合并器',
            'csv_analyzer': '📊 CSV数据分析',
            'json_formatter': '📝 JSON格式化',
            'data_cleaner': '🧹 数据清洗工具',
        }
        
        # 如果是未实现的工具
        if tool_id in placeholder_tools:
            return ToolFactory._create_placeholder(placeholder_tools[tool_id])
        
        # 如果是已实现的工具
        if tool_id not in tool_class_map:
            return None
        
        tool_class, title = tool_class_map[tool_id]
        
        # 如果类导入失败
        if tool_class is None:
            return ToolFactory._create_error_placeholder(title, "工具模块未正确加载")
        
        # 创建工具实例
        try:
            tool_instance = tool_class()
            tool_instance.setWindowTitle(title)
            return tool_instance
        except Exception as e:
            print(f"创建工具实例失败 {tool_id}: {e}")
            import traceback
            traceback.print_exc()
            return ToolFactory._create_error_placeholder(title, f"加载失败: {e}")
    
    @staticmethod
    def _create_placeholder(title):
        """创建开发中占位页面"""
        placeholder = QWidget()
        placeholder.setWindowTitle(title)
        placeholder.setObjectName("placeholderWidget")
        
        layout = QVBoxLayout(placeholder)
        layout.setAlignment(Qt.AlignCenter)
        
        # 图标
        icon = QLabel("🚧")
        icon.setObjectName("placeholderIcon")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 72px;")
        
        # 标题
        title_label = QLabel(title)
        title_label.setObjectName("placeholderTitle")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #00ffcc; margin: 20px;")
        
        # 提示信息
        info = QLabel("此工具正在开发中\n敬请期待...")
        info.setObjectName("placeholderInfo")
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("font-size: 16px; color: #888888;")
        
        layout.addWidget(icon)
        layout.addWidget(title_label)
        layout.addWidget(info)
        
        return placeholder
    
    @staticmethod
    def _create_error_placeholder(title, error_msg):
        """创建错误占位页面"""
        placeholder = QWidget()
        placeholder.setWindowTitle(title)
        placeholder.setObjectName("errorPlaceholderWidget")
        
        layout = QVBoxLayout(placeholder)
        layout.setAlignment(Qt.AlignCenter)
        
        # 图标
        icon = QLabel("❌")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 72px;")
        
        # 标题
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #ff4444; margin: 20px;")
        
        # 错误信息
        error_label = QLabel(f"加载失败:\n{error_msg}")
        error_label.setAlignment(Qt.AlignCenter)
        error_label.setWordWrap(True)
        error_label.setStyleSheet("font-size: 14px; color: #ff8888; padding: 10px;")
        
        layout.addWidget(icon)
        layout.addWidget(title_label)
        layout.addWidget(error_label)
        
        return placeholder
    
    @staticmethod
    def get_tool_info(tool_id):
        """获取工具信息"""
        tool_info = {
            'ai_chat': {
                'name': 'AI对话助手',
                'icon': '🤖',
                'description': '支持智谱GLM等AI模型，免费对话',
                'category': 'AI工具',
                'implemented': True
            },
            'image_converter': {
                'name': '图片格式转换器',
                'icon': '🖼️',
                'description': '批量转换图片格式，支持AI高清放大、DDS/TGA格式',
                'category': '图片/视频处理',
                'implemented': True
            },
            'video_cutter': {
                'name': '视频剪辑工具',
                'icon': '✂️',
                'description': '视频剪辑，支持AI补帧和超分辨率处理',
                'category': '图片/视频处理',
                'implemented': True
            },
            'audio_converter': {
                'name': '音频格式转换器',
                'icon': '🎵',
                'description': '支持多种音频格式互转，保持高音质',
                'category': '音频处理',
                'implemented': False
            },
            'vocal_separator': {
                'name': '人声分离工具',
                'icon': '🎤',
                'description': '智能分离人声和伴奏，AI技术加持',
                'category': '音频处理',
                'implemented': False
            },
            'pitch_adjuster': {
                'name': '音调调整器',
                'icon': '🎼',
                'description': '调整音频音高，支持变速不变调',
                'category': '音频处理',
                'implemented': False
            },
            'subtitle_generator': {
                'name': '字幕生成器',
                'icon': '💬',
                'description': '自动生成字幕，支持多语言识别',
                'category': '图片/视频处理',
                'implemented': False
            },
            'video_merger': {
                'name': '视频合并器',
                'icon': '🎬',
                'description': '将多个视频无缝合并为一个',
                'category': '图片/视频处理',
                'implemented': False
            },
            'csv_analyzer': {
                'name': 'CSV数据分析',
                'icon': '📊',
                'description': '快速分析CSV文件，生成可视化报表',
                'category': '数据分析',
                'implemented': False
            },
            'json_formatter': {
                'name': 'JSON格式化',
                'icon': '📝',
                'description': '美化和验证JSON数据格式',
                'category': '数据分析',
                'implemented': False
            },
            'data_cleaner': {
                'name': '数据清洗工具',
                'icon': '🧹',
                'description': '批量清理和规范化数据',
                'category': '数据分析',
                'implemented': False
            },
            'uasset_reader': {
                'name': 'UE5 UAsset读取器',
                'icon': '🎮',
                'description': '读取和解析UE5的.uasset文件信息',
                'category': '游戏开发',
                'implemented': True
            },
        }
        return tool_info.get(tool_id, {})
