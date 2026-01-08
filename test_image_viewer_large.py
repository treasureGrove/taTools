#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试图片浏览器大规模图片加载功能

用法：
1. 准备一个包含大量图片的文件夹
2. 运行此脚本
3. 在应用中加载该文件夹
4. 快速滚动并观察是否能正确加载图片
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from ui.tools.image_viewer import ImageViewerTool

def main():
    """主函数"""
    print("=" * 60)
    print("图片浏览器大规模加载测试")
    print("=" * 60)
    print("\n测试步骤：")
    print("1. 点击'浏览'按钮选择包含大量图片的文件夹")
    print("2. 点击'加载图片'按钮")
    print("3. 等待扫描完成（会显示进度）")
    print("4. 如果图片数量 > 5000，自动启用虚拟模式")
    print("5. 快速滚动滑动条")
    print("6. 观察图片是否能正确加载和显示")
    print("\n预期结果：")
    print("✅ 容器高度正确，滚动条范围准确")
    print("✅ 滚动时能正确计算可见范围")
    print("✅ 缩略图能在滚动后正确加载和显示")
    print("✅ 快速滚动时响应流畅")
    print("\n" + "=" * 60 + "\n")
    
    app = QApplication(sys.argv)
    
    # 创建主窗口
    window = QMainWindow()
    window.setWindowTitle("图片浏览器测试 - 大规模图片加载")
    window.resize(1400, 900)
    
    # 创建中央widget
    central_widget = QWidget()
    layout = QVBoxLayout(central_widget)
    layout.setContentsMargins(0, 0, 0, 0)
    
    # 创建图片浏览器
    viewer = ImageViewerTool()
    layout.addWidget(viewer)
    
    window.setCentralWidget(central_widget)
    window.show()
    
    print("应用已启动，请按照上述步骤测试")
    print("查看控制台输出可以看到详细的加载日志\n")
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
