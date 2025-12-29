"""
创建演示RGB通道灰度显示的测试图片
"""
from PIL import Image
import numpy as np
import os

# 创建目录
test_dir = "test_images"
os.makedirs(test_dir, exist_ok=True)

print("=" * 60)
print("创建RGB通道灰度测试图片")
print("=" * 60)

# 1. 创建红色渐变图（R通道有数据，G和B为0）
print("\n1. 创建红色渐变图...")
width, height = 256, 256
img_r = np.zeros((height, width, 4), dtype=np.uint8)
for x in range(width):
    value = int((x / width) * 255)
    img_r[:, x, 0] = value  # R通道：左到右渐变
    img_r[:, x, 1] = 0      # G通道：全0
    img_r[:, x, 2] = 0      # B通道：全0
    img_r[:, x, 3] = 255    # Alpha：全不透明

Image.fromarray(img_r, 'RGBA').save(os.path.join(test_dir, 'red_gradient.png'))
print("   ✅ red_gradient.png - 点击R按钮应显示左到右的灰度渐变")

# 2. 创建绿色渐变图（G通道有数据，R和B为0）
print("\n2. 创建绿色渐变图...")
img_g = np.zeros((height, width, 4), dtype=np.uint8)
for y in range(height):
    value = int((y / height) * 255)
    img_g[y, :, 0] = 0      # R通道：全0
    img_g[y, :, 1] = value  # G通道：上到下渐变
    img_g[y, :, 2] = 0      # B通道：全0
    img_g[y, :, 3] = 255    # Alpha：全不透明

Image.fromarray(img_g, 'RGBA').save(os.path.join(test_dir, 'green_gradient.png'))
print("   ✅ green_gradient.png - 点击G按钮应显示上到下的灰度渐变")

# 3. 创建蓝色渐变图（B通道有数据，R和G为0）
print("\n3. 创建蓝色渐变图...")
img_b = np.zeros((height, width, 4), dtype=np.uint8)
for x in range(width):
    value = 255 - int((x / width) * 255)
    img_b[:, x, 0] = 0      # R通道：全0
    img_b[:, x, 1] = 0      # G通道：全0
    img_b[:, x, 2] = value  # B通道：右到左渐变
    img_b[:, x, 3] = 255    # Alpha：全不透明

Image.fromarray(img_b, 'RGBA').save(os.path.join(test_dir, 'blue_gradient.png'))
print("   ✅ blue_gradient.png - 点击B按钮应显示右到左的灰度渐变")

# 4. 创建混合通道图（所有通道都有数据）
print("\n4. 创建混合通道图...")
img_rgb = np.zeros((height, width, 4), dtype=np.uint8)
for y in range(height):
    for x in range(width):
        img_rgb[y, x, 0] = int((x / width) * 255)           # R: 左到右
        img_rgb[y, x, 1] = int((y / height) * 255)          # G: 上到下
        img_rgb[y, x, 2] = 255 - int((x / width) * 255)     # B: 右到左
        img_rgb[y, x, 3] = 255

Image.fromarray(img_rgb, 'RGBA').save(os.path.join(test_dir, 'rgb_mixed.png'))
print("   ✅ rgb_mixed.png - 测试混合通道的灰度显示")

# 5. 创建Alpha渐变测试图
print("\n5. 创建Alpha渐变图...")
img_a = np.zeros((height, width, 4), dtype=np.uint8)
for y in range(height):
    for x in range(width):
        # 径向渐变Alpha
        dist = np.sqrt((x - width/2)**2 + (y - height/2)**2)
        max_dist = np.sqrt((width/2)**2 + (height/2)**2)
        alpha_value = int((dist / max_dist) * 255)
        
        img_a[y, x, 0] = 255     # R: 白色背景
        img_a[y, x, 1] = 255     # G: 白色背景
        img_a[y, x, 2] = 255     # B: 白色背景
        img_a[y, x, 3] = alpha_value  # Alpha: 中心透明，边缘不透明

Image.fromarray(img_a, 'RGBA').save(os.path.join(test_dir, 'alpha_gradient.png'))
print("   ✅ alpha_gradient.png - 点击A按钮应显示径向灰度渐变")

print("\n" + "=" * 60)
print("测试图片创建完成！")
print("=" * 60)
print("\n使用方法：")
print("1. 运行应用: python main.py")
print("2. 打开图片批量预览器")
print("3. 加载 test_images 文件夹")
print("4. 点击各个测试图片")
print("5. 使用底部的通道按钮查看效果")
print("\n预期效果（灰度显示）：")
print("  - red_gradient.png + R按钮 → 黑到白的横向渐变")
print("  - green_gradient.png + G按钮 → 黑到白的纵向渐变")
print("  - blue_gradient.png + B按钮 → 白到黑的横向渐变")
print("  - alpha_gradient.png + A按钮 → 中心黑边缘白的径向渐变")
print("  - RGBA按钮 → 显示彩色原图")
