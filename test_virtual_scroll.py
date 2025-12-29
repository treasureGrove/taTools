"""
测试虚拟滚动性能 - 创建大量测试图片

模拟Windows文件资源管理器的加载方式：
1. 快速扫描文件列表（不加载图片）
2. 创建占位符
3. 只加载可见区域的缩略图
4. 滚动时动态加载新的缩略图
"""

from PIL import Image
import numpy as np
import os
import time

test_dir = "test_images_large"
os.makedirs(test_dir, exist_ok=True)

print("=" * 60)
print("创建大量测试图片 - 测试虚拟滚动性能")
print("=" * 60)

# 创建100张测试图片
num_images = 100
width, height = 256, 256

print(f"\n正在创建 {num_images} 张测试图片...")
start_time = time.time()

for i in range(num_images):
    # 创建渐变图案
    img_array = np.zeros((height, width, 4), dtype=np.uint8)
    
    # 不同的渐变模式
    pattern = i % 5
    
    if pattern == 0:
        # 横向渐变
        for x in range(width):
            value = int((x / width) * 255)
            img_array[:, x, :3] = value
    elif pattern == 1:
        # 纵向渐变
        for y in range(height):
            value = int((y / height) * 255)
            img_array[y, :, :3] = value
    elif pattern == 2:
        # 对角渐变
        for y in range(height):
            for x in range(width):
                value = int(((x + y) / (width + height)) * 255)
                img_array[y, x, :3] = value
    elif pattern == 3:
        # 径向渐变
        for y in range(height):
            for x in range(width):
                dist = np.sqrt((x - width/2)**2 + (y - height/2)**2)
                max_dist = np.sqrt((width/2)**2 + (height/2)**2)
                value = int((dist / max_dist) * 255)
                img_array[y, x, :3] = value
    else:
        # 棋盘格
        size = 32
        for y in range(height):
            for x in range(width):
                if ((x // size) + (y // size)) % 2 == 0:
                    img_array[y, x, :3] = 255
                else:
                    img_array[y, x, :3] = 0
    
    # Alpha通道
    img_array[:, :, 3] = 255
    
    # 保存
    img = Image.fromarray(img_array, 'RGBA')
    filename = f"test_image_{i:03d}_{['horizontal', 'vertical', 'diagonal', 'radial', 'checkerboard'][pattern]}.png"
    img.save(os.path.join(test_dir, filename))
    
    if (i + 1) % 20 == 0:
        print(f"  已创建 {i + 1}/{num_images} 张图片...")

elapsed = time.time() - start_time
print(f"\n✅ 完成！创建了 {num_images} 张图片，耗时 {elapsed:.2f} 秒")

print("\n" + "=" * 60)
print("虚拟滚动测试说明")
print("=" * 60)
print("\n对比传统方式和虚拟滚动：")
print("\n传统方式（旧代码）：")
print("  - 一次性加载所有缩略图")
print(f"  - 100张图片需要 5-10 秒")
print("  - 内存占用高")
print("  - 卡顿明显")
print("\n虚拟滚动（新代码）：")
print("  - 瞬间扫描完成（<0.1秒）")
print("  - 只加载可见的20-30张")
print("  - 滚动时才加载新的")
print("  - 流畅不卡顿")
print("\n测试步骤：")
print(f"1. 运行应用: python main.py")
print("2. 打开图片批量预览器")
print(f"3. 加载 {test_dir} 文件夹")
print("4. 观察：")
print("   - 应该瞬间显示所有占位符（灰色方块）")
print(f"   - 状态栏显示：找到 {num_images} 张图片")
print("   - 可见区域的图片自动加载")
print("   - 滚动时新出现的图片才加载")
print("\n5. 测试搜索：")
print("   - 在搜索框输入 'horizontal' 查看横向渐变")
print("   - 输入 'radial' 查看径向渐变")
print("   - 输入 'checkerboard' 查看棋盘格")
print("   - 搜索是瞬时的（只过滤文件名，不重新加载）")
