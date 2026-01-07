"""测试转换完成后是否还会卡死"""
from utils.ai_upscaler import AIUpscaler
from PIL import Image
import time

print("="*60)
print("  测试 GPU 资源管理")
print("="*60)

# 测试1: 初始化和清理
print("\n[测试 1] 初始化 AI 模型...")
upscaler = AIUpscaler('RealESRGAN_x4plus')
upscaler.initialize()
print(f"✓ 设备: {upscaler.device}")

# 测试2: 处理图片
print("\n[测试 2] 处理图片...")
test_img = Image.new('RGB', (128, 128), color='blue')
result = upscaler.upscale(test_img)
print(f"✓ 放大完成: {test_img.size} -> {result.size}")

# 测试3: 清理资源
print("\n[测试 3] 清理资源...")
upscaler.cleanup()
print("✓ 资源已清理")

# 测试4: 再次处理（验证是否可以重新初始化）
print("\n[测试 4] 重新初始化...")
upscaler2 = AIUpscaler('RealESRGAN_x4plus')
upscaler2.initialize()
test_img2 = Image.new('RGB', (64, 64), color='red')
result2 = upscaler2.upscale(test_img2)
print(f"✓ 再次放大完成: {test_img2.size} -> {result2.size}")

# 测试5: GPU内存状态
print("\n[测试 5] GPU 内存状态...")
try:
    import torch
    if torch.cuda.is_available():
        print(f"✓ GPU 已分配: {torch.cuda.memory_allocated(0) / 1024**2:.2f} MB")
        print(f"✓ GPU 已缓存: {torch.cuda.memory_reserved(0) / 1024**2:.2f} MB")
        
        # 强制清理
        upscaler2.cleanup()
        torch.cuda.empty_cache()
        
        print(f"✓ 清理后已分配: {torch.cuda.memory_allocated(0) / 1024**2:.2f} MB")
        print(f"✓ 清理后已缓存: {torch.cuda.memory_reserved(0) / 1024**2:.2f} MB")
except Exception as e:
    print(f"⚠ 无法获取GPU信息: {e}")

print("\n" + "="*60)
print("  ✓ 所有测试完成！")
print("="*60)
print("\n等待5秒确认无卡死...")
time.sleep(5)
print("✓ 正常结束，无卡死现象")
