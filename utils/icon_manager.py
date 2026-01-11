# -*- coding: utf-8 -*-
"""
图标管理器 - 支持AI生成的图标
"""
from pathlib import Path
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtCore import QSize
import sys


class IconManager:
    """图标管理器 - 集中管理所有图标资源"""
    
    @staticmethod
    def get_base_path():
        """获取资源文件基础路径（兼容打包后的环境）"""
        if getattr(sys, 'frozen', False):
            # 打包后的环境
            return Path(sys._MEIPASS)
        else:
            # 开发环境
            return Path(__file__).parent.parent
    
    def __init__(self):
        self.icon_cache = {}
        self.icon_base_path = self.get_base_path() / "resources" / "icons"
        self.icon_base_path.mkdir(parents=True, exist_ok=True)
        
        # 工具图标映射 - 可以使用AI生成的图标
        self.tool_icons = {
            "image_converter": "image_convert.png",
            "image_viewer": "image_view.png",
            "video_cutter": "video_cut.png",
            "subtitle_generator": "subtitle.png",
            "ai_chat": "ai_chat.png",
            "rife_model": "frame_interpolation.png",
            "settings": "settings.png",
        }
    
    def get_icon(self, icon_name, fallback_text=""):
        """
        获取图标
        
        Args:
            icon_name: 图标名称（可以是工具ID或文件名）
            fallback_text: 如果图标不存在，使用的后备文本
        
        Returns:
            QIcon对象
        """
        # 检查缓存
        if icon_name in self.icon_cache:
            return self.icon_cache[icon_name]
        
        # 如果是工具ID，转换为文件名
        icon_file = self.tool_icons.get(icon_name, icon_name)
        
        # 构建完整路径
        if not icon_file.endswith(('.png', '.jpg', '.svg', '.ico')):
            icon_file += '.png'
        
        icon_path = self.icon_base_path / icon_file
        
        # 加载图标
        if icon_path.exists():
            icon = QIcon(str(icon_path))
            self.icon_cache[icon_name] = icon
            return icon
        else:
            # 返回空图标，使用文本替代
            return QIcon()
    
    def get_pixmap(self, icon_name, size=QSize(64, 64)):
        """
        获取图标的pixmap
        
        Args:
            icon_name: 图标名称
            size: 图标大小
        
        Returns:
            QPixmap对象
        """
        icon = self.get_icon(icon_name)
        if not icon.isNull():
            return icon.pixmap(size)
        return QPixmap()
    
    def set_custom_icon(self, tool_id, icon_path):
        """
        设置自定义图标（可以是AI生成的）
        
        Args:
            tool_id: 工具ID
            icon_path: 图标文件路径
        """
        icon_path = Path(icon_path)
        if icon_path.exists():
            # 复制到resources/icons目录
            target_path = self.icon_base_path / f"{tool_id}.png"
            
            # 加载并保存（支持格式转换）
            pixmap = QPixmap(str(icon_path))
            if not pixmap.isNull():
                pixmap.save(str(target_path))
                
                # 更新映射
                self.tool_icons[tool_id] = f"{tool_id}.png"
                
                # 清除缓存
                if tool_id in self.icon_cache:
                    del self.icon_cache[tool_id]
                
                return True
        return False
    
    def list_available_icons(self):
        """列出所有可用的图标"""
        icons = []
        if self.icon_base_path.exists():
            for icon_file in self.icon_base_path.glob("*.png"):
                icons.append(icon_file.stem)
        return icons
    
    def clear_cache(self):
        """清除图标缓存"""
        self.icon_cache.clear()


# 全局图标管理器实例
icon_manager = IconManager()
