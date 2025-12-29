# -*- coding: utf-8 -*-
"""
AI模型测试脚本
用于验证AI模型是否正确集成
"""

import sys
from pathlib import Path
from utils.ai_upscaler import AIUpscaler, LightweightAIUpscaler, get_resource_path

def test_model_path():
    """测试模型路径查找"""
    print("=" * 60)
    print("测试模型路径查找功能")
    print("=" * 60)
    
    test_paths = [
        "models/RealESRGAN_x4plus.pth",
        "models/RealESRGAN_x4plus_anime_6B.pth",
        "models/RealESRGAN_x2plus.pth"
    ]
    
    for test_path in test_paths:
        result_path = get_resource_path(test_path)
        exists = Path(result_path).exists() if result_path else False
        status = "✓ 找到" if exists else "✗ 未找到"
        print(f"{status} - {test_path}")
        if result_path:
            print(f"     完整路径: {result_path}")
    print()

def test_ai_upscaler():
    """测试AI放大器初始化"""
    print("=" * 60)
    print("测试AI放大器")
    print("=" * 60)
    
    models = [
        ('RealESRGAN_x4plus', '通用4x放大'),
        ('RealESRGAN_x4plus_anime_6B', '动漫4x放大'),
        ('RealESRGAN_x2plus', '通用2x放大')
    ]
    
    for model_name, desc in models:
        print(f"\n测试: {desc} ({model_name})")
        print("-" * 50)
        
        try:
            upscaler = AIUpscaler(model_name)
            upscaler.initialize()
            print(f"✓ 模型初始化成功")
            print(f"  设备: {upscaler.device}")
        except FileNotFoundError as e:
            print(f"✗ 模型文件未找到")
            print(f"  {str(e)}")
        except ImportError as e:
            print(f"✗ 缺少必要的库")
            print(f"  {str(e)}")
        except Exception as e:
            print(f"✗ 初始化失败")
            print(f"  {str(e)}")
    print()

def test_lightweight_upscaler():
    """测试轻量级放大器"""
    print("=" * 60)
    print("测试轻量级放大器")
    print("=" * 60)
    
    try:
        upscaler = LightweightAIUpscaler('ESPCN', 2)
        success = upscaler.initialize()
        if success:
            print("✓ 轻量级模型初始化成功")
        else:
            print("✗ 轻量级模型初始化失败（将使用传统算法）")
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
    print()

def test_dependencies():
    """测试依赖库"""
    print("=" * 60)
    print("测试依赖库")
    print("=" * 60)
    
    dependencies = [
        ('PySide6', 'PySide6.QtWidgets'),
        ('PIL', 'PIL.Image'),
        ('cv2', 'cv2'),
        ('numpy', 'numpy'),
        ('torch', 'torch'),
        ('basicsr', 'basicsr'),
        ('realesrgan', 'realesrgan'),
    ]
    
    for name, module in dependencies:
        try:
            __import__(module)
            print(f"✓ {name} - 已安装")
        except ImportError:
            print(f"✗ {name} - 未安装")
    print()

def test_image_processing():
    """测试图像处理（如果有测试图片）"""
    print("=" * 60)
    print("测试图像处理")
    print("=" * 60)
    
    # 查找测试图片
    test_image_paths = [
        "resources/images/test.png",
        "resources/images/test.jpg",
        "test.png",
        "test.jpg"
    ]
    
    test_image = None
    for path in test_image_paths:
        full_path = get_resource_path(path)
        if full_path and Path(full_path).exists():
            test_image = full_path
            break
    
    if not test_image:
        print("✗ 未找到测试图片")
        print("  提示: 可以在resources/images/目录下放置test.png进行测试")
        print()
        return
    
    print(f"找到测试图片: {test_image}")
    
    try:
        from PIL import Image
        
        # 测试图片加载
        img = Image.open(test_image)
        print(f"✓ 图片加载成功")
        print(f"  尺寸: {img.width}x{img.height}")
        print(f"  模式: {img.mode}")
        
        # 测试传统放大
        print("\n测试传统Lanczos放大...")
        new_size = (img.width * 2, img.height * 2)
        upscaled = img.resize(new_size, Image.LANCZOS)
        print(f"✓ 传统放大成功: {upscaled.width}x{upscaled.height}")
        
    except Exception as e:
        print(f"✗ 图像处理测试失败: {str(e)}")
    print()

def main():
    """主测试函数"""
    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║      AI模型集成测试 - TATool Miku UI                    ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()
    print(f"Python版本: {sys.version}")
    print(f"工作目录: {Path.cwd()}")
    print(f"脚本目录: {Path(__file__).parent}")
    print()
    
    # 运行所有测试
    test_dependencies()
    test_model_path()
    test_lightweight_upscaler()
    test_ai_upscaler()
    test_image_processing()
    
    print("=" * 60)
    print("测试完成")
    print("=" * 60)
    print()
    
    input("按回车键退出...")

if __name__ == "__main__":
    main()
