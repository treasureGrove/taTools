"""测试RGBA通道滤波功能"""
from PIL import Image
import numpy as np
import os

def create_test_rgba_image():
    """创建测试用的RGBA图片"""
    # 创建一个200x200的RGBA图片
    width, height = 200, 200
    
    # 创建渐变效果
    img_array = np.zeros((height, width, 4), dtype=np.uint8)
    
    # 红色渐变（左上到右下）
    for y in range(height):
        for x in range(width):
            img_array[y, x, 0] = int((x / width) * 255)  # R通道
            img_array[y, x, 1] = int((y / height) * 255)  # G通道
            img_array[y, x, 2] = int(((width - x) / width) * 255)  # B通道
            # Alpha通道：中心透明，边缘不透明
            dist = np.sqrt((x - width/2)**2 + (y - height/2)**2)
            max_dist = np.sqrt((width/2)**2 + (height/2)**2)
            img_array[y, x, 3] = int((dist / max_dist) * 255)  # A通道
    
    # 转换为PIL Image
    img = Image.fromarray(img_array, 'RGBA')
    
    # 保存
    output_dir = 'test_images'
    os.makedirs(output_dir, exist_ok=True)
    img.save(os.path.join(output_dir, 'rgba_gradient.png'))
    print("✅ 已创建测试RGBA图片: test_images/rgba_gradient.png")
    
    # 创建纯色通道测试图
    test_colors = [
        ('red_channel.png', [255, 0, 0, 255]),
        ('green_channel.png', [0, 255, 0, 255]),
        ('blue_channel.png', [0, 0, 255, 255]),
        ('alpha_test.png', [255, 255, 255, 128])
    ]
    
    for filename, color in test_colors:
        img = Image.new('RGBA', (200, 200), tuple(color))
        img.save(os.path.join(output_dir, filename))
        print(f"✅ 已创建测试图片: test_images/{filename}")

if __name__ == '__main__':
    create_test_rgba_image()
    print("\n📷 测试图片创建完成！")
    print("💡 使用方法：")
    print("   1. 打开图片批量预览器")
    print("   2. 选择 test_images 文件夹")
    print("   3. 点击任意图片预览")
    print("   4. 使用底部的 RGBA/R/G/B/A 按钮切换通道显示")
    print("   5. 观察不同通道的颜色变化")
