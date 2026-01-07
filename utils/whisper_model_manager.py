"""Whisper模型管理器

用于管理和预加载Whisper模型，避免用户首次使用时长时间等待
"""
import os
from pathlib import Path
from typing import Optional
import threading


class WhisperModelManager:
    """Whisper模型管理器"""
    
    # 推荐的模型（平衡速度和准确度）
    DEFAULT_MODEL = 'base'
    
    # 模型信息
    MODEL_INFO = {
        'tiny': {'size': '39 MB', 'speed': '⚡⚡⚡⚡⚡', 'quality': '⭐⭐'},
        'base': {'size': '74 MB', 'speed': '⚡⚡⚡⚡', 'quality': '⭐⭐⭐'},
        'small': {'size': '244 MB', 'speed': '⚡⚡⚡', 'quality': '⭐⭐⭐⭐'},
        'medium': {'size': '769 MB', 'speed': '⚡⚡', 'quality': '⭐⭐⭐⭐⭐'},
        'large': {'size': '1550 MB', 'speed': '⚡', 'quality': '⭐⭐⭐⭐⭐'},
    }
    
    _instance = None
    _lock = threading.Lock()
    _loaded_models = {}
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化"""
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._local_model_dir = self._get_local_model_dir()
            self._cache_dir = self._get_cache_dir()
    
    @staticmethod
    def _get_local_model_dir() -> Path:
        """获取打包的本地模型目录"""
        # 支持打包后的路径
        if getattr(os.sys, 'frozen', False):
            # 打包后的路径
            base_path = Path(os.sys._MEIPASS)
        else:
            # 开发环境路径
            base_path = Path(__file__).parent.parent
        
        model_dir = base_path / 'models' / 'whisper'
        return model_dir
    
    @staticmethod
    def _get_cache_dir() -> Path:
        """获取模型缓存目录"""
        # Whisper默认缓存在用户目录
        home = Path.home()
        cache_dir = home / '.cache' / 'whisper'
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir
    
    def is_model_downloaded(self, model_name: str) -> bool:
        """检查模型是否已下载（优先检查本地打包的模型）"""
        # 1. 先检查本地打包的模型
        local_model_path = self._local_model_dir / f"{model_name}.pt"
        if local_model_path.exists():
            return True
        
        # 2. 再检查缓存目录
        try:
            import whisper
            model_path = whisper._download(whisper._MODELS[model_name], self._cache_dir, False)
            return Path(model_path).exists()
        except Exception:
            return False
    
    def get_model_path(self, model_name: str) -> Optional[Path]:
        """获取模型文件路径（优先返回本地打包的模型）"""
        # 1. 先检查本地打包的模型
        local_model_path = self._local_model_dir / f"{model_name}.pt"
        if local_model_path.exists():
            return local_model_path
        
        # 2. 再检查缓存目录
        try:
            import whisper
            model_path = whisper._download(whisper._MODELS[model_name], self._cache_dir, False)
            return Path(model_path) if Path(model_path).exists() else None
        except Exception:
            return None
    
    def preload_model(self, model_name: str, force: bool = False) -> bool:
        """预加载模型到内存"""
        try:
            # 如果已加载且不强制重新加载
            if model_name in self._loaded_models and not force:
                return True
            
            import whisper
            
            # 加载模型
            model = whisper.load_model(model_name, download_root=str(self._cache_dir))
            self._loaded_models[model_name] = model
            
            return True
        except Exception as e:
            print(f"预加载模型失败 {model_name}: {e}")
            return False
    
    def get_loaded_model(self, model_name: str):
        """获取已加载的模型"""
        return self._loaded_models.get(model_name)
    
    def load_model(self, model_name: str):
        """加载模型（优先使用本地打包的模型）"""
        if model_name in self._loaded_models:
            return self._loaded_models[model_name]
        
        try:
            import whisper
            
            # 优先使用本地打包的模型
            local_model_path = self._local_model_dir / f"{model_name}.pt"
            if local_model_path.exists():
                print(f"使用本地模型: {local_model_path}")
                model = whisper.load_model(str(local_model_path))
            else:
                # 如果本地没有，从缓存或下载
                model = whisper.load_model(model_name, download_root=str(self._cache_dir))
            
            self._loaded_models[model_name] = model
            return model
        except Exception as e:
            raise Exception(f"模型加载失败: {str(e)}")
    
    def download_model_if_needed(self, model_name: str, progress_callback=None) -> bool:
        """如果需要则下载模型"""
        try:
            if self.is_model_downloaded(model_name):
                if progress_callback:
                    progress_callback(100, f"模型 {model_name} 已存在")
                return True
            
            if progress_callback:
                progress_callback(10, f"开始下载模型 {model_name}...")
            
            import whisper
            
            # 触发下载
            whisper.load_model(model_name, download_root=str(self._cache_dir))
            
            if progress_callback:
                progress_callback(100, f"模型 {model_name} 下载完成")
            
            return True
        except Exception as e:
            if progress_callback:
                progress_callback(0, f"模型下载失败: {str(e)}")
            return False
    
    def get_available_models(self) -> list:
        """获取所有可用的模型"""
        return list(self.MODEL_INFO.keys())
    
    def get_downloaded_models(self) -> list:
        """获取已下载的模型"""
        downloaded = []
        for model_name in self.MODEL_INFO.keys():
            if self.is_model_downloaded(model_name):
                downloaded.append(model_name)
        return downloaded
    
    def get_model_size(self, model_name: str) -> str:
        """获取模型大小"""
        return self.MODEL_INFO.get(model_name, {}).get('size', '未知')
    
    def clear_loaded_models(self):
        """清除已加载的模型（释放内存）"""
        self._loaded_models.clear()
    
    def ensure_default_model(self, progress_callback=None) -> bool:
        """确保默认模型可用"""
        return self.download_model_if_needed(self.DEFAULT_MODEL, progress_callback)


# 全局实例
_model_manager = None

def get_model_manager() -> WhisperModelManager:
    """获取全局模型管理器实例"""
    global _model_manager
    if _model_manager is None:
        _model_manager = WhisperModelManager()
    return _model_manager
