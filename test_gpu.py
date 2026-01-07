from utils.ai_upscaler import AIUpscaler
from PIL import Image

print('初始化 AI 放大器...')
u = AIUpscaler()
u.initialize()
print(f'设备: {u.device}')
print(f'使用GPU: {u.device == "cuda"}')

if u.model:
    print('\n测试放大...')
    test_img = Image.new('RGB', (64, 64), color='red')
    result = u.upscale(test_img)
    print(f'✓ AI放大成功: {test_img.size} -> {result.size}')
else:
    print('⚠ 模型未加载，使用传统方法')
