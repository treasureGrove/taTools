from pathlib import Path
import os

class StyleLoader:
    """QSS样式加载器"""
    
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
    def load_all_styles(widget):
        """加载所有QSS样式表"""
        # 获取当前文件所在目录的父目录（taTools目录）
        current_dir = Path(__file__).parent.parent
        base_path = current_dir / "resources" / "qss"
        
        styles = []
        
        # 按顺序加载样式文件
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
        else:
            print(f"警告: 没有加载到任何样式文件，检查路径: {base_path}")
