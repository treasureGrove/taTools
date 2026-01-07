# -*- coding: utf-8 -*-
"""
AI图像放大模块
基于Real-ESRGAN实现AI超分辨率放大
"""
import os
import sys
import cv2
import numpy as np
from pathlib import Path

def get_resource_path(relative_path):
    """
    获取资源文件的绝对路径，支持PyInstaller打包
    
    参数:
        relative_path: 相对路径
    
    返回:
        绝对路径
    """
    try:
        # PyInstaller创建的临时文件夹，存放在_MEIPASS中
        base_path = sys._MEIPASS
    except AttributeError:
        # 开发环境下，使用当前文件的父父目录
        base_path = Path(__file__).parent.parent
    
    return os.path.join(base_path, relative_path)

class AIUpscaler:
    """AI图像放大器 - 基于Real-ESRGAN"""
    
    # 模型配置
    MODELS = {
        'RealESRGAN_x4plus': {'scale': 4},
        'RealESRGAN_x4plus_anime_6B': {'scale': 4},
        'RealESRGAN_x2plus': {'scale': 2},
        'realesr-general-x4v3': {'scale': 4},
        'Remacri': {'scale': 4},
        'UltraSharp': {'scale': 4},
        'DigitalArt': {'scale': 4},
    }
    
    def __init__(self, model_name='RealESRGAN_x4plus'):
        """
        初始化AI放大器
        
        参数:
            model_name: 模型名称
                - RealESRGAN_x4plus: 通用4倍放大 (推荐)
                - RealESRGAN_x4plus_anime_6B: 动漫风格4倍放大
                - RealESRGAN_x2plus: 2倍放大
        """
        self.model_name = model_name
        self.scale = self.MODELS.get(model_name, {}).get('scale', 4)
        self.model = None
        self.device = None
    
    def __del__(self):
        """析构函数：清理资源"""
        self.cleanup()
    
    def cleanup(self):
        """清理GPU资源"""
        try:
            # 检查Python是否正在关闭
            import sys
            if sys.meta_path is None:
                return
            
            if self.model:
                self.model = None
            
            # 清理GPU缓存
            if self.device == 'cuda':
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                    torch.cuda.synchronize()
        except Exception:
            # 静默失败，避免在关闭时报错
            pass
        
    def initialize(self):
        """初始化模型"""
        try:
            # 尝试导入必要的库
            try:
                # 修复 torchvision.transforms.functional_tensor 问题
                import sys
                import torchvision
                if not hasattr(torchvision.transforms, 'functional_tensor'):
                    # 为旧版本创建别名
                    if hasattr(torchvision.transforms, '_functional_tensor'):
                        sys.modules['torchvision.transforms.functional_tensor'] = torchvision.transforms._functional_tensor
                    else:
                        # 创建一个空模块作为占位
                        import types
                        functional_tensor = types.ModuleType('functional_tensor')
                        sys.modules['torchvision.transforms.functional_tensor'] = functional_tensor
                
                from basicsr.archs.rrdbnet_arch import RRDBNet
                from realesrgan import RealESRGANer
                import torch
            except ImportError as ie:
                print(f"⚠ AI库未安装: {ie}")
                print("  将使用传统插值方法（质量较低）")
                self.model = None
                return True  # 允许继续，使用传统方法
            
            # 检测设备
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            
            # 模型配置 - Upscayl支持的所有模型
            model_configs = {
                # 通用模型
                'RealESRGAN_x4plus': {
                    'scale': 4,
                    'model_path': 'models/realesrgan/RealESRGAN_x4plus.pth',
                    'num_block': 23,
                    'num_channel': 64,
                    'desc': '通用4x - 适合大多数照片和图像'
                },
                'realesr-general-x4v3': {
                    'scale': 4,
                    'model_path': 'models/realesrgan/realesr-general-x4v3.pth',
                    'num_block': 23,
                    'num_channel': 64,
                    'desc': '通用v3 - 改进的通用模型，细节更好'
                },
                
                # 动漫/插画模型
                'RealESRGAN_x4plus_anime_6B': {
                    'scale': 4,
                    'model_path': 'models/realesrgan/RealESRGAN_x4plus_anime_6B.pth',
                    'num_block': 6,
                    'num_channel': 64,
                    'desc': '动漫4x - 专为动漫、漫画设计'
                },
                
                # 照片增强模型
                'Remacri': {
                    'scale': 4,
                    'model_path': 'models/realesrgan/Remacri.pth',
                    'num_block': 23,
                    'num_channel': 64,
                    'desc': '照片增强 - 针对照片优化，色彩自然'
                },
                
                # 锐化模型
                'UltraSharp': {
                    'scale': 4,
                    'model_path': 'models/realesrgan/UltraSharp.pth',
                    'num_block': 23,
                    'num_channel': 64,
                    'desc': '超锐化 - 强化边缘和细节'
                },
                
                # 数字艺术
                'DigitalArt': {
                    'scale': 4,
                    'model_path': 'models/realesrgan/DigitalArt.pth',
                    'num_block': 23,
                    'num_channel': 64,
                    'desc': '数字艺术 - 适合CG、插画作品'
                },
                
                # 2倍放大
                'RealESRGAN_x2plus': {
                    'scale': 2,
                    'model_path': 'models/realesrgan/RealESRGAN_x2plus.pth',
                    'num_block': 23,
                    'num_channel': 64,
                    'desc': '通用2x - 轻度放大，速度快'
                },
            }
            
            config = model_configs.get(self.model_name)
            if not config:
                raise ValueError(f"不支持的模型: {self.model_name}")
            
            # 创建模型
            model = RRDBNet(
                num_in_ch=3,
                num_out_ch=3,
                num_feat=config['num_channel'],
                num_block=config['num_block'],
                num_grow_ch=32,
                scale=config['scale']
            )
            
            # 查找模型文件（支持多种路径）
            model_path = self._find_model_file(config['model_path'])
            
            if not model_path or not os.path.exists(model_path):
                raise FileNotFoundError(
                    f"模型文件不存在: {config['model_path']}\n\n"
                    f"解决方法：\n"
                    f"1. 下载模型: https://github.com/xinntao/Real-ESRGAN/releases\n"
                    f"2. 放到 models 目录下\n"
                    f"3. 或使用包含模型的版本"
                )
            
            # 显示模型信息
            model_desc = config.get('desc', self.model_name)
            print(f"✓ 加载AI模型: {model_desc}")
            print(f"  路径: {model_path}")
            print(f"  设备: {self.device.upper()}")
            print(f"  倍数: {config['scale']}x")
            
            # 创建Real-ESRGAN实例
            # tile: 分块处理大小，避免显存不足
            # - 0: 不分块（小图片，显存充足时）
            # - 400-800: RTX 3070/3080 推荐值
            # - 200-400: 显存较小的GPU
            tile_size = 0  # 默认不分块
            if self.device == 'cuda':
                # GPU模式：根据图片大小自适应
                # 建议：大图片使用分块避免OOM
                tile_size = 512  # RTX 3070 推荐值
            
            self.model = RealESRGANer(
                scale=config['scale'],
                model_path=model_path,
                model=model,
                tile=tile_size,
                tile_pad=10,
                pre_pad=0,
                half=True if self.device == 'cuda' else False,
                device=self.device
            )
            
            return True
            
        except ImportError as e:
            raise ImportError(
                f"缺少必要的库: {str(e)}\n"
                "请安装: pip install realesrgan basicsr"
            )
        except Exception as e:
            raise Exception(f"模型初始化失败: {str(e)}")
    
    def _find_model_file(self, relative_path):
        """
        查找模型文件，支持多种路径
        
        参数:
            relative_path: 相对路径
        
        返回:
            模型文件的绝对路径，或None
        """
        # 尝试多种路径
        paths_to_try = [
            # 1. 使用get_resource_path（支持打包）
            get_resource_path(relative_path),
            # 2. 当前工作目录
            os.path.join(os.getcwd(), relative_path),
            # 3. 脚本所在目录
            os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', relative_path),
            # 4. 用户主目录下的模型目录
            os.path.join(os.path.expanduser('~'), '.tatools', relative_path),
            # 5. exe所在目录
            os.path.join(os.path.dirname(sys.executable), relative_path) if getattr(sys, 'frozen', False) else None,
        ]
        
        for path in paths_to_try:
            if path and os.path.exists(path):
                return path
        
        return None
    
    def upscale(self, image):
        """
        AI放大图像
        
        参数:
            image: PIL Image对象或numpy数组
        
        返回:
            放大后的PIL Image对象
        """
        if self.model is None:
            print("正在初始化 AI 模型...")
            self.initialize()
        
        # 如果模型仍然为 None，使用传统方法
        if self.model is None:
            return self._traditional_upscale(image)
        
        try:
            # 转换为numpy数组
            if hasattr(image, 'convert'):  # PIL Image
                img = cv2.cvtColor(np.array(image.convert('RGB')), cv2.COLOR_RGB2BGR)
            else:  # numpy array
                img = image
            
            # 显示处理信息
            h, w = img.shape[:2]
            print(f"正在处理图片 ({w}x{h}) ...")
            
            # AI放大
            output, _ = self.model.enhance(img, outscale=None)
            
            # 清理临时GPU内存
            if self.device == 'cuda':
                try:
                    import torch
                    torch.cuda.empty_cache()
                except Exception:
                    pass
            
            print("✓ 处理完成")
            
            # 转回PIL Image
            from PIL import Image
            output_rgb = cv2.cvtColor(output, cv2.COLOR_BGR2RGB)
            return Image.fromarray(output_rgb)
            
        except Exception as e:
            print(f"⚠ AI放大失败，使用传统方法: {e}")
            return self._traditional_upscale(image)
    
    def _traditional_upscale(self, image):
        """传统插值放大（降级方案）"""
        from PIL import Image
        
        # 转换为 PIL Image
        if not hasattr(image, 'convert'):
            if isinstance(image, np.ndarray):
                if image.dtype == np.uint8:
                    if len(image.shape) == 3 and image.shape[2] == 3:
                        # BGR to RGB
                        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                    image = Image.fromarray(image)
                else:
                    raise ValueError("不支持的图像格式")
            else:
                raise ValueError("不支持的图像类型")
        
        # 获取放大倍数
        scale = self.MODELS.get(self.model_name, {}).get('scale', 4)
        if hasattr(self, 'scale'):
            scale = self.scale
        
        # 使用 Lanczos 插值
        width, height = image.size
        new_size = (width * scale, height * scale)
        return image.resize(new_size, Image.Resampling.LANCZOS)
    
    @staticmethod
    def get_available_models():
        """获取可用的模型列表及说明"""
        models = {
            # 通用模型
            'RealESRGAN_x4plus': {
                'name': '通用 4x',
                'desc': '适合大多数照片和图像',
                'scale': 4,
                'size': '67MB',
                'best_for': '日常使用、风景、人物照片'
            },
            'realesr-general-x4v3': {
                'name': '通用 v3 4x',
                'desc': '改进版通用模型，细节更丰富',
                'scale': 4,
                'size': '67MB',
                'best_for': '需要更多细节的场景'
            },
            
            # 动漫/插画
            'RealESRGAN_x4plus_anime_6B': {
                'name': '动漫 4x',
                'desc': '专为动漫、漫画设计',
                'scale': 4,
                'size': '17MB',
                'best_for': '动漫、漫画、二次元插画'
            },
            
            # 照片增强
            'Remacri': {
                'name': '照片增强 4x',
                'desc': '针对照片优化，色彩自然',
                'scale': 4,
                'size': '67MB',
                'best_for': '人像、风景、老照片修复'
            },
            
            # 锐化
            'UltraSharp': {
                'name': '超锐化 4x',
                'desc': '强化边缘和细节',
                'scale': 4,
                'size': '67MB',
                'best_for': '需要清晰边缘的图像'
            },
            
            # 数字艺术
            'DigitalArt': {
                'name': '数字艺术 4x',
                'desc': '适合CG和插画作品',
                'scale': 4,
                'size': '67MB',
                'best_for': 'CG作品、数字插画'
            },
            
            # 2倍放大
            'RealESRGAN_x2plus': {
                'name': '通用 2x',
                'desc': '轻度放大，处理速度快',
                'scale': 2,
                'size': '67MB',
                'best_for': '只需轻微放大的场景'
            },
        }
        return models
    
    @staticmethod
    def download_models_info():
        """获取模型下载信息"""
        return """
Upscayl AI模型下载指南
======================

官方下载地址:
-------------

1. Real-ESRGAN官方:
   https://github.com/xinntao/Real-ESRGAN/releases
   
2. Upscayl模型库:
   https://github.com/upscayl/upscayl/wiki/Models

模型说明:
---------

【通用模型】
✓ RealESRGAN_x4plus.pth (67MB)
  - 最常用，适合大多���照片
  - 下载: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth

✓ realesr-general-x4v3.pth (67MB)
  - v3改进版，细节更好
  - 下载: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth

【动漫专用】
✓ RealESRGAN_x4plus_anime_6B.pth (17MB)
  - 动漫、漫画、插画专用
  - 下载: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth

【照片增强】
✓ Remacri.pth (67MB)
  - 照片优化，色彩自然
  - 适合人像和风景

✓ UltraSharp.pth (67MB)
  - 超锐化，边缘清晰
  - 适合需要锐利细节的图像

【数字艺术】
✓ DigitalArt.pth (67MB)
  - CG和数字插画优化

【轻度放大】
✓ RealESRGAN_x2plus.pth (67MB)
  - 2倍放大，速度快
  - 下载: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth

安装步骤:
---------
1. 从上述链接下载 .pth 文件
2. 放置到项目的 models 目录:
   taTools/models/RealESRGAN_x4plus.pth
   taTools/models/realesr-general-x4v3.pth
   ...

3. 重启程序即可使用

推荐组合:
---------
✓ 新手: RealESRGAN_x4plus (通用万能)
✓ 动漫: RealESRGAN_x4plus_anime_6B
✓ 照片: Remacri
✓ 全功能: 全部下载 (约400MB)

注意:
-----
- 首次使用会加载模型，需要等待几秒
- 有NVIDIA显卡会自动GPU加速
- 没有GPU也能用，只是速度慢一些
"""


class LightweightAIUpscaler:
    """
    轻量级AI放大器 (不依赖GPU)
    使用OpenCV的DNN超分辨率模块
    """
    
    def __init__(self, model='ESPCN', scale=4):
        """
        初始化轻量级放大器
        
        参数:
            model: 模型类型 'ESPCN', 'EDSR', 'FSRCNN', 'LapSRN'
            scale: 放大倍数 2, 3, 4
        """
        self.model_name = model
        self.scale = scale
        self.sr = None
        
    def initialize(self):
        """初始化模型"""
        try:
            self.sr = cv2.dnn_superres.DnnSuperResImpl_create()
            
            # 模型文件路径
            relative_path = f"models/opencv_sr/{self.model_name}_x{self.scale}.pb"
            model_file = None
            
            # 尝试多种路径
            paths_to_try = [
                get_resource_path(relative_path),
                os.path.join(os.getcwd(), relative_path),
                os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', relative_path),
            ]
            
            for path in paths_to_try:
                if path and os.path.exists(path):
                    model_file = path
                    break
            
            if not model_file:
                print(f"轻量级AI模型不存在，将使用传统算法")
                return False
            
            self.sr.readModel(model_file)
            self.sr.setModel(self.model_name.lower(), self.scale)
            return True
            
        except Exception as e:
            print(f"轻量级AI模型加载失败，将使用传统方法: {str(e)}")
            return False
    
    def upscale(self, image):
        """
        放大图像
        
        参数:
            image: PIL Image对象或numpy数组
        
        返回:
            放大后的PIL Image对象
        """
        try:
            from PIL import Image
            
            # 转换为numpy数组
            if hasattr(image, 'convert'):  # PIL Image
                img = cv2.cvtColor(np.array(image.convert('RGB')), cv2.COLOR_RGB2BGR)
            else:
                img = image
            
            # 尝试使用DNN超分辨率
            if self.sr is not None:
                try:
                    result = self.sr.upsample(img)
                    result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
                    return Image.fromarray(result_rgb)
                except:
                    pass
            
            # 回退到传统插值
            new_width = int(img.shape[1] * self.scale)
            new_height = int(img.shape[0] * self.scale)
            result = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
            result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
            return Image.fromarray(result_rgb)
            
        except Exception as e:
            raise Exception(f"图像放大失败: {str(e)}")
