"""
图片批量预览器测试脚本
用于测试各种格式的图片加载功能
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication
from ui.tools.image_viewer import ImageViewerTool

def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置应用样式
    app.setStyle('Fusion')
    
    # 创建预览器窗口
    viewer = ImageViewerTool()
    viewer.setWindowTitle("图片批量预览器 - 测试")
    viewer.resize(1400, 850)
    viewer.show()
    
    print("=" * 60)
    print("图片批量预览器测试")
    print("=" * 60)
    print("支持的格式:")
    print("- 常见: PNG, JPG, BMP, GIF, WebP")
    print("- 专业: TGA, TIFF")
    print("- HDR: HDR, EXR, PIC, PFM")
    print("- 其他: ICO, PCX, PPM, PGM, PBM, DDS, SVG, RAW")
    print("=" * 60)
    print("\n使用说明:")
    print("1. 点击'浏览'选择包含图片的文件夹")
    print("2. 或直接输入路径（支持网络路径，如: \\\\server\\share）")
    print("3. 设置缩略图大小和格式过滤")
    print("4. 点击'加载图片'开始异步加载")
    print("5. 点击缩略图查看大图预览")
    print("=" * 60)
    
    # 检查依赖库
    print("\n依赖库检查:")
    try:
        from PIL import Image
        print("✓ Pillow (PIL) - 已安装")
    except ImportError:
        print("✗ Pillow (PIL) - 未安装 (建议安装: pip install Pillow)")
    
    try:
        import cv2
        print("✓ OpenCV - 已安装")
    except ImportError:
        print("✗ OpenCV - 未安装 (建议安装: pip install opencv-python)")
    
    try:
        import imageio
        print("✓ imageio - 已安装")
    except ImportError:
        print("✗ imageio - 未安装 (可选: pip install imageio)")
    
    print("\n注意: 至少需要 Pillow 才能正常工作")
    print("=" * 60)
    
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
