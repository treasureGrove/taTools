from pathlib import Path
import os
import sys

class StyleLoader:
    """QSS样式加载器"""
    
    @staticmethod
    def get_base_path():
        """获取资源文件基础路径（兼容打包后的环境）"""
        if getattr(sys, 'frozen', False):
            # 打包后的环境
            return Path(sys._MEIPASS)
        else:
            # 开发环境
            return Path(__file__).parent.parent
    
    # 可用主题列表
    THEMES = {
        "miku": "初音未来风格 (Cyberpunk)",
        "sakura": "樱花二次元风格 (Sakura)",
        "modern": "现代化Sakura (Modern)",
        "premium": "高级3D主题 (Premium)",
        "cyberpunk": "Miku赛博朋克 (Cyberpunk)"
    }
    
    # 当前主题
    current_theme = "cyberpunk"  # 默认使用cyberpunk主题
    
    @staticmethod
    def load_stylesheet(widget, qss_path):
        """加载单个QSS样式表"""
        try:
            path = Path(qss_path)
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    widget.setStyleSheet(f.read())
            else:
                print(f"样式文件未找到: {qss_path}")
        except Exception as e:
            print(f"加载样式文件失败: {e}")
    
    @staticmethod
    def load_all_styles(widget, theme=None):
        """加载所有QSS样式表
        
        Args:
            widget: 要应用样式的widget
            theme: 主题名称 ("miku" 或 "sakura")，None则使用当前主题
        """
        # 使用指定主题或当前主题
        if theme is None:
            theme = StyleLoader.current_theme
        else:
            StyleLoader.current_theme = theme
        
        # 获取资源文件基础路径（兼容打包环境）
        base_path = StyleLoader.get_base_path() / "resources" / "qss"
        
        styles = []
        
        # 根据主题选择样式文件
        if theme == "cyberpunk":
            # Miku赛博朋克主题
            style_files = ["miku_cyberpunk.qss"]
        elif theme == "premium":
            # 高级3D主题 - 单文件
            style_files = ["premium_theme.qss"]
        elif theme == "modern":
            # 现代化主题 - 单文件
            style_files = ["modern_sakura.qss"]
        elif theme == "sakura":
            style_files = ["main_sakura.qss", "buttons_sakura.qss", "sliders_sakura.qss"]
        else:  # 默认 miku 主题
            style_files = ["main.qss", "buttons.qss", "sliders.qss"]
        
        for style_file in style_files:
            file_path = base_path / style_file
            try:
                if file_path.exists():
                    with open(file_path, 'r', encoding='utf-8') as f:
                        styles.append(f.read())
                else:
                    print(f"样式文件未找到: {file_path}")
            except Exception as e:
                print(f"加载样式文件 {style_file} 失败: {e}")
        
        # 合并并应用所有样式
        if styles:
            widget.setStyleSheet("\n\n".join(styles))
            print(f"✨ 已加载 {StyleLoader.THEMES.get(theme, theme)} 主题")
        else:
            print(f"警告: 没有加载到任何样式文件，检查路径: {base_path}")
    
    @staticmethod
    def switch_theme(widget, theme):
        """切换主题
        
        Args:
            widget: 要应用样式的widget
            theme: 主题名称 ("miku" 或 "sakura")
        """
        if theme not in StyleLoader.THEMES:
            print(f"未知主题: {theme}，可用主题: {list(StyleLoader.THEMES.keys())}")
            return
        
        StyleLoader.load_all_styles(widget, theme)
