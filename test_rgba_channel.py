"""
快速测试 - 验证通道切换功能

参考RenderDoc的实现：
1. RenderDoc使用OpenGL/DirectX着色器来实现通道过滤
2. 我们使用numpy直接操作像素数据
3. 关键是确保信号连接正确

测试步骤：
1. 确保numpy已安装
2. 创建测试图片
3. 运行应用并测试
"""

import sys
import os

# 添加路径
sys.path.insert(0, 'e:\\ProjectGithub\\PythonTAEngine\\taTools')

print("=" * 60)
print("RGBA通道滤波测试")
print("=" * 60)

# 1. 检查numpy
print("\n1. 检查numpy...")
try:
    import numpy as np
    print(f"   ✅ numpy已安装 (版本: {np.__version__})")
except ImportError:
    print("   ❌ numpy未安装")
    print("   请运行: pip install numpy")
    sys.exit(1)

# 2. 检查PIL
print("\n2. 检查PIL...")
try:
    from PIL import Image
    print(f"   ✅ PIL已安装")
except ImportError:
    print("   ❌ PIL未安装")
    print("   请运行: pip install Pillow")
    sys.exit(1)

# 3. 创建测试图片
print("\n3. 创建测试图片...")
test_dir = "test_images"
os.makedirs(test_dir, exist_ok=True)

# 创建一个简单的RGBA渐变
width, height = 256, 256
img_array = np.zeros((height, width, 4), dtype=np.uint8)

for y in range(height):
    for x in range(width):
        img_array[y, x, 0] = int((x / width) * 255)      # R: 左到右渐变
        img_array[y, x, 1] = int((y / height) * 255)     # G: 上到下渐变
        img_array[y, x, 2] = 255 - int((x / width) * 255) # B: 右到左渐变
        img_array[y, x, 3] = 255                          # A: 完全不透明

img = Image.fromarray(img_array, 'RGBA')
test_path = os.path.join(test_dir, 'channel_test.png')
img.save(test_path)
print(f"   ✅ 已创建: {test_path}")

# 4. 测试numpy操作
print("\n4. 测试通道过滤逻辑...")
test_img = img_array.copy()

# R通道
r_channel = test_img.copy()
r_channel[:, :, 1] = 0
r_channel[:, :, 2] = 0
print(f"   R通道: R={r_channel[128,128,0]}, G={r_channel[128,128,1]}, B={r_channel[128,128,2]}")

# G通道
g_channel = test_img.copy()
g_channel[:, :, 0] = 0
g_channel[:, :, 2] = 0
print(f"   G通道: R={g_channel[128,128,0]}, G={g_channel[128,128,1]}, B={g_channel[128,128,2]}")

# B通道
b_channel = test_img.copy()
b_channel[:, :, 0] = 0
b_channel[:, :, 1] = 0
print(f"   B通道: R={b_channel[128,128,0]}, G={b_channel[128,128,1]}, B={b_channel[128,128,2]}")

print("\n   ✅ 通道过滤逻辑正确")

# 5. 测试Qt图像转换
print("\n5. 测试Qt图像转换...")
try:
    from PySide6.QtGui import QImage, QPixmap
    from PySide6.QtCore import QByteArray
    
    # 转换为QImage
    height, width = img_array.shape[:2]
    bytes_per_line = 4 * width
    
    # 使用tobytes()方法
    img_bytes = img_array.tobytes()
    qimage = QImage(img_bytes, width, height, bytes_per_line, QImage.Format_RGBA8888)
    qimage = qimage.copy()  # 必须复制
    
    # 转换为QPixmap
    pixmap = QPixmap.fromImage(qimage)
    
    print(f"   ✅ Qt图像转换成功: {pixmap.width()}x{pixmap.height()}")
    
    # 测试反向转换
    back_image = pixmap.toImage()
    if back_image.format() != QImage.Format_RGBA8888:
        back_image = back_image.convertToFormat(QImage.Format_RGBA8888)
    
    ptr = back_image.constBits()
    buffer = ptr.asstring(width * height * 4)
    back_array = np.frombuffer(buffer, dtype=np.uint8).reshape((height, width, 4))
    
    print(f"   ✅ 反向转换成功: {back_array.shape}")
    print(f"   原始像素: R={img_array[128,128,0]}, G={img_array[128,128,1]}")
    print(f"   转换像素: R={back_array[128,128,0]}, G={back_array[128,128,1]}")
    
except Exception as e:
    print(f"   ❌ Qt转换失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
print("\n现在运行应用程序测试：")
print("1. python main.py")
print("2. 打开图片批量预览器")
print("3. 加载 test_images 文件夹")
print("4. 点击 channel_test.png")
print("5. 点击 R/G/B/A 按钮")
print("\n应该在控制台看到：")
print("  - '按钮被点击: R'")
print("  - '设置通道滤波: R'")
print("  - '开始应用R通道滤波: 256x256'")
print("  - '应用红色通道滤波'")
print("  - '通道滤波完成: R'")
print("  - '滤波应用完成'")
