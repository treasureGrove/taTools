#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试图片浏览器 - 网络路径大量图片

测试路径: \\booming.com\dev\mars-art-creative\mars-videos\COD19美术资源\Greyhound-1.49.8.0\exported_files\modern_warfare_5\ximages
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PySide6.QtCore import QTimer
from ui.tools.image_viewer import ImageViewerTool

def main():
    """主函数"""
    # 测试路径
    test_path = r"\\booming.com\dev\mars-art-creative\mars-videos\COD19美术资源\Greyhound-1.49.8.0\exported_files\modern_warfare_5\ximages"
    
    print("=" * 80)
    print("图片浏览器网络路径测试")
    print("=" * 80)
    print(f"\n测试路径: {test_path}")
    print("\n测试步骤：")
    print("1. 应用启动后会自动加载测试路径")
    print("2. 等待扫描完成")
    print("3. 如果图片数量 > 5000，自动启用虚拟模式")
    print("4. 滚动查看缩略图是否正确加载")
    print("\n" + "=" * 80 + "\n")
    
    app = QApplication(sys.argv)
    
    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle(f"图片浏览器测试 - 网络路径")
    window.resize(1600, 900)
    
    # 创建中央widget
    central_widget = QWidget()
    layout = QVBoxLayout(central_widget)
    layout.setContentsMargins(0, 0, 0, 0)
    
    # 创建图片浏览器
    viewer = ImageViewerTool()
    layout.addWidget(viewer)
    
    window.setCentralWidget(central_widget)
    window.show()
    
    # 延迟设置路径并自动加载
    def auto_load():
        try:
            print(f"\n自动设置路径: {test_path}")
            viewer.folder_input.setText(test_path)
            
            # 延迟加载，确保UI完全初始化
            QTimer.singleShot(500, lambda: viewer.load_images())
        except Exception as e:
            print(f"自动加载失败: {e}")
            import traceback
            traceback.print_exc()
    
    QTimer.singleShot(1000, auto_load)
    
    print("应用已启动，1秒后将自动加载测试路径")
    print("请观察控制台输出和UI显示\n")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
