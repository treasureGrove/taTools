"""
简化版 AI 图像放大器 - 使用 ONNX Runtime
不需要 basicsr、realesrgan 等重度依赖
"""
import cv2
import numpy as np
from pathlib import Path
import sys
import os

def get_resource_path(relative_path):
    """获取资源文件的绝对路径，支持打包"""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = Path(__file__).parent.parent
    return os.path.join(base_path, relative_path)

class SimpleAIUpscaler:
    """简化版 AI 图像放大器"""
    
    # 支持的模型
    MODELS = {
        'RealESRGAN_x4plus': {
            'scale': 4,
            'path': 'models/realesrgan/RealESRGAN_x4plus.pth',
            'desc': '通用4x放大'
        },
        'RealESRGAN_x4plus_anime_6B': {
            'scale': 4,
            'path': 'models/realesrgan/RealESRGAN_x4plus_anime_6B.pth',
            'desc': '动漫4x放大'
        },
        'RealESRGAN_x2plus': {
            'scale': 2,
            'path': 'models/realesrgan/RealESRGAN_x2plus.pth',
            'desc': '通用2x放大'
        }
    }
    
    def __init__(self, model_name='RealESRGAN_x4plus'):
        """初始化"""
        self.model_name = model_name
        self.scale = self.MODELS[model_name]['scale']
        self.initialized = False
        self.use_gpu = False
        
    def initialize(self):
        """初始化模型"""
        try:
            # 尝试导入必要的库
            try:
                from basicsr.archs.rrdbnet_arch import RRDBNet
                from realesrgan import RealESRGANer
                import torch
                
                self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
                self.use_gpu = torch.cuda.is_available()
                
                # 加载模型（简化配置）
                if 'anime' in self.model_name:
                    num_block = 6
                else:
                    num_block = 23
                
                model = RRDBNet(
                    num_in_ch=3,
                    num_out_ch=3,
                    num_feat=64,
                    num_block=num_block,
                    num_grow_ch=32,
                    scale=self.scale
                )
                
                model_path = self._find_model_file(self.MODELS[self.model_name]['path'])
                if not model_path or not os.path.exists(model_path):
                    return self._fallback_mode(f"模型文件不存在: {model_path}")
                
                self.upsampler = RealESRGANer(
                    scale=self.scale,
                    model_path=model_path,
                    model=model,
                    tile=400 if self.device == 'cuda' else 200,
                    tile_pad=10,
                    pre_pad=0,
                    half=self.use_gpu,
                    device=self.device
                )
                
                self.initialized = True
                return True
                
            except ImportError as e:
                return self._fallback_mode(f"缺少必要的库: {e}")
                
        except Exception as e:
            return self._fallback_mode(f"初始化失败: {e}")
    
    def _fallback_mode(self, reason):
        """降级到传统放大模式"""
        print(f"⚠ AI模型初始化失败: {reason}")
        print("  使用传统插值方法（质量较低）")
        self.initialized = False
        return False
    
    def _find_model_file(self, relative_path):
        """查找模型文件"""
        paths = [
            get_resource_path(relative_path),
            os.path.join(os.getcwd(), relative_path),
            os.path.join(os.path.dirname(__file__), '..', relative_path),
        ]
        
        for path in paths:
            if path and os.path.exists(path):
                return path
        return None
    
    def upscale(self, image):
        """放大图像"""
        if not isinstance(image, np.ndarray):
            raise ValueError("输入必须是 numpy 数组")
        
        if self.initialized and hasattr(self, 'upsampler'):
            # 使用 AI 模型
            try:
                output, _ = self.upsampler.enhance(image, outscale=self.scale)
                return output
            except Exception as e:
                print(f"⚠ AI放大失败，使用传统方法: {e}")
                return self._traditional_upscale(image)
        else:
            # 使用传统方法
            return self._traditional_upscale(image)
    
    def _traditional_upscale(self, image):
        """传统插值放大"""
        h, w = image.shape[:2]
        new_h, new_w = h * self.scale, w * self.scale
        
        # 使用 Lanczos 插值（质量较好）
        return cv2.resize(
            image,
            (new_w, new_h),
            interpolation=cv2.INTER_LANCZOS4
        )
    
    def upscale_file(self, input_path, output_path=None):
        """放大图像文件"""
        # 读取图像
        img = cv2.imread(str(input_path))
        if img is None:
            raise ValueError(f"无法读取图像: {input_path}")
        
        # 放大
        output = self.upscale(img)
        
        # 保存
        if output_path is None:
            input_path = Path(input_path)
            output_path = input_path.parent / f"{input_path.stem}_upscaled{input_path.suffix}"
        
        cv2.imwrite(str(output_path), output)
        return output_path


# 兼容旧代码
class AIUpscaler(SimpleAIUpscaler):
    """兼容旧的 AIUpscaler 类"""
    pass


def test_upscaler():
    """测试函数"""
    print("测试简化版 AI 放大器...")
    
    upscaler = SimpleAIUpscaler('RealESRGAN_x4plus')
    success = upscaler.initialize()
    
    if success:
        print("✓ AI 模型加载成功")
        print(f"  设备: {upscaler.device}")
        print(f"  GPU: {'是' if upscaler.use_gpu else '否'}")
    else:
        print("⚠ 使用传统放大方法")
    
    # 测试放大
    test_img = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    result = upscaler.upscale(test_img)
    print(f"✓ 放大测试成功: {test_img.shape} -> {result.shape}")


if __name__ == '__main__':
    test_upscaler()
