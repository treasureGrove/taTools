"""
图片批量预览器 - 功能演示脚本
创建测试图片并演示所有功能
"""

from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os
from pathlib import Path

def create_test_images():
    """创建各种格式的测试图片"""
    
    # 创建测试文件夹
    test_dir = Path("test_images")
    test_dir.mkdir(exist_ok=True)
    
    # 子文件夹
    (test_dir / "subfolder").mkdir(exist_ok=True)
    
    print("正在创建测试图片...")
    
    # 1. 创建常见格式
    print("1. 创建常见格式 (PNG, JPG, BMP)...")
    for i, fmt in enumerate(['PNG', 'JPEG', 'BMP']):
        img = Image.new('RGB', (400, 300), color=(100+i*50, 150, 200-i*30))
        draw = ImageDraw.Draw(img)
        
        # 绘制文字
        text = f"Test Image\n{fmt} Format\n{400}x{300}"
        draw.text((50, 100), text, fill='white')
        
        # 保存
        ext = 'jpg' if fmt == 'JPEG' else fmt.lower()
        img.save(test_dir / f"test_{i+1}.{ext}")
    
    # 2. 创建专业格式 (TGA, TIFF)
    print("2. 创建专业格式 (TGA, TIFF)...")
    for i, fmt in enumerate(['TGA', 'TIFF']):
        img = Image.new('RGB', (512, 512), color=(200, 100+i*50, 150))
        draw = ImageDraw.Draw(img)
        
        # 绘制图案
        for x in range(0, 512, 64):
            draw.rectangle([x, 0, x+32, 512], fill=(255-x//2, x//2, 200))
        
        text = f"{fmt}\nTexture\n512x512"
        draw.text((200, 200), text, fill='white')
        
        img.save(test_dir / f"texture_{i+1}.{fmt.lower()}")
    
    # 3. 创建 WebP
    print("3. 创建 WebP 格式...")
    img = Image.new('RGB', (300, 300), color=(150, 200, 100))
    draw = ImageDraw.Draw(img)
    
    for i in range(8):
        x1, y1 = i*30, i*30
        x2, y2 = 300-i*30, 300-i*30
        if x2 > x1 and y2 > y1:
            draw.ellipse([x1, y1, x2, y2], 
                        outline=(255-i*25, i*25, 200))
    
    draw.text((100, 130), "WebP\nFormat", fill='white')
    img.save(test_dir / "test_webp.webp", 'WebP')
    
    # 4. 创建 RGBA (带透明度)
    print("4. 创建 PNG 透明图...")
    img = Image.new('RGBA', (200, 200), color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 绘制半透明圆形
    for i in range(5):
        alpha = 255 - i * 50
        draw.ellipse([i*20, i*20, 200-i*20, 200-i*20],
                     fill=(100, 150, 200, alpha))
    
    img.save(test_dir / "transparent.png")
    
    # 5. 创建子文件夹图片
    print("5. 创建子文件夹图片...")
    for i in range(3):
        img = Image.new('RGB', (250, 250), color=(i*80, 200-i*60, 150+i*30))
        draw = ImageDraw.Draw(img)
        draw.text((80, 110), f"Sub {i+1}", fill='white')
        img.save(test_dir / "subfolder" / f"sub_image_{i+1}.png")
    
    # 6. 创建不同尺寸的图片
    print("6. 创建不同尺寸图片...")
    sizes = [(100, 100), (800, 600), (1920, 1080)]
    for i, size in enumerate(sizes):
        img = Image.new('RGB', size, color=(150+i*30, 100+i*40, 200-i*50))
        draw = ImageDraw.Draw(img)
        text = f"{size[0]}x{size[1]}"
        draw.text((size[0]//3, size[1]//3), text, fill='white')
        img.save(test_dir / f"size_{size[0]}x{size[1]}.png")
    
    # 7. 创建模拟 HDR 图片 (16位)
    print("7. 创建模拟 HDR 图片 (需要 OpenCV)...")
    try:
        import cv2
        
        # 创建高动态范围数据
        hdr_data = np.random.rand(300, 400, 3).astype(np.float32) * 10.0
        
        # 添加一些高光
        hdr_data[100:200, 150:250] = 50.0
        
        # 保存为 HDR
        cv2.imwrite(str(test_dir / "test_hdr.hdr"), hdr_data)
        print("   ✓ HDR 图片已创建")
        
    except ImportError:
        print("   ✗ OpenCV 未安装，跳过 HDR 创建")
    except Exception as e:
        print(f"   ✗ HDR 创建失败: {e}")
    
    print(f"\n✓ 测试图片创建完成！")
    print(f"位置: {test_dir.absolute()}")
    print(f"文件数: {len(list(test_dir.rglob('*.*')))} 个")
    
    return test_dir


def print_usage():
    """打印使用说明"""
    print("\n" + "="*60)
    print("图片批量预览器 - 测试指南")
    print("="*60)
    
    print("\n📁 测试步骤:")
    print("1. 运行此脚本创建测试图片")
    print("2. 运行主程序: python test_image_viewer.py")
    print("3. 在预览器中输入路径或浏览到 'test_images' 文件夹")
    print("4. 点击'加载图片'")
    print("5. 测试各项功能")
    
    print("\n🧪 功能测试清单:")
    tests = [
        "✓ 加载多种格式 (PNG, JPG, BMP, TGA, TIFF, WebP)",
        "✓ 显示缩略图网格",
        "✓ 点击缩略图查看大图",
        "✓ 查看图片信息 (尺寸、格式)",
        "✓ 测试子文件夹扫描 (勾选'包含子文件夹')",
        "✓ 测试格式过滤器",
        "✓ 调整缩略图大小",
        "✓ 复制图片路径",
        "✓ 打开所在文件夹",
        "✓ 异步加载 (界面不卡顿)",
    ]
    
    for test in tests:
        print(f"   {test}")
    
    print("\n🎨 高级测试 (需要额外库):")
    print("   - HDR 图片预览 (需要: pip install opencv-python)")
    print("   - EXR 图片预览 (需要: pip install opencv-python)")
    
    print("\n📋 性能测试:")
    print("   1. 小批量 (< 20 张): 应该很快加载")
    print("   2. 中等批量 (20-100 张): 异步加载，可看到进度")
    print("   3. 大批量 (> 100 张): 测试内存使用和加载速度")
    
    print("\n🌐 网络路径测试 (可选):")
    print("   - 如有网络共享文件夹，测试 UNC 路径")
    print("   - 例如: \\\\server\\share\\images")
    
    print("="*60)


def main():
    """主函数"""
    print("图片批量预览器 - 测试图片生成工具")
    print("-" * 60)
    
    # 检查依赖
    try:
        from PIL import Image
        print("✓ Pillow 已安装")
    except ImportError:
        print("✗ Pillow 未安装，无法创建测试图片")
        print("  请安装: pip install Pillow")
        return
    
    # 创建测试图片
    test_dir = create_test_images()
    
    # 列出创建的文件
    print("\n创建的文件:")
    for file in sorted(test_dir.rglob('*.*')):
        rel_path = file.relative_to(test_dir)
        size = file.stat().st_size / 1024  # KB
        print(f"   {rel_path} ({size:.1f} KB)")
    
    # 打印使用说明
    print_usage()
    
    print("\n现在可以运行测试:")
    print("   python test_image_viewer.py")
    print("\n或运行主程序:")
    print("   python main.py")


if __name__ == '__main__':
    main()
