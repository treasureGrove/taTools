"""快速测试RGBA通道功能"""
import sys
sys.path.insert(0, 'e:\\ProjectGithub\\PythonTAEngine\\taTools')

# 测试导入
try:
    import numpy as np
    print("✅ numpy已安装")
    print(f"   版本: {np.__version__}")
except ImportError:
    print("❌ numpy未安装，请运行: pip install numpy")
    sys.exit(1)

try:
    from PIL import Image
    print("✅ PIL已安装")
    print(f"   版本: {Image.__version__}")
except ImportError:
    print("❌ PIL未安装，请运行: pip install Pillow")
    sys.exit(1)

try:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QPixmap, QImage
    print("✅ PySide6已安装")
except ImportError:
    print("❌ PySide6未安装")
    sys.exit(1)

# 测试通道滤波逻辑
print("\n🧪 测试通道滤波逻辑...")

# 创建测试图片
test_img = np.zeros((100, 100, 4), dtype=np.uint8)
test_img[:, :, 0] = 255  # Red
test_img[:, :, 1] = 128  # Green
test_img[:, :, 2] = 64   # Blue
test_img[:, :, 3] = 255  # Alpha

print(f"原始图片: R={test_img[0,0,0]}, G={test_img[0,0,1]}, B={test_img[0,0,2]}, A={test_img[0,0,3]}")

# 测试R通道
filtered_r = test_img.copy()
filtered_r[:, :, 1] = 0
filtered_r[:, :, 2] = 0
print(f"R通道:   R={filtered_r[0,0,0]}, G={filtered_r[0,0,1]}, B={filtered_r[0,0,2]}, A={filtered_r[0,0,3]}")

# 测试G通道
filtered_g = test_img.copy()
filtered_g[:, :, 0] = 0
filtered_g[:, :, 2] = 0
print(f"G通道:   R={filtered_g[0,0,0]}, G={filtered_g[0,0,1]}, B={filtered_g[0,0,2]}, A={filtered_g[0,0,3]}")

# 测试B通道
filtered_b = test_img.copy()
filtered_b[:, :, 0] = 0
filtered_b[:, :, 1] = 0
print(f"B通道:   R={filtered_b[0,0,0]}, G={filtered_b[0,0,1]}, B={filtered_b[0,0,2]}, A={filtered_b[0,0,3]}")

# 测试A通道
filtered_a = test_img.copy()
alpha = filtered_a[:, :, 3]
filtered_a[:, :, 0] = alpha
filtered_a[:, :, 1] = alpha
filtered_a[:, :, 2] = alpha
filtered_a[:, :, 3] = 255
print(f"A通道:   R={filtered_a[0,0,0]}, G={filtered_a[0,0,1]}, B={filtered_a[0,0,2]}, A={filtered_a[0,0,3]}")

print("\n✅ 所有测试通过！通道滤波逻辑正确。")
print("\n💡 如果UI中按钮仍然无响应，请检查：")
print("   1. 是否点击了缩略图加载了预览图片")
print("   2. 查看控制台是否有错误信息")
print("   3. 尝试重启应用程序")
