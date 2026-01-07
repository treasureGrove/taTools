"""
统一的 AI 模型管理器
下载并管理所有项目需要的 AI 模型
"""
import os
import sys
from pathlib import Path
import urllib.request
import hashlib


class AIModelManager:
    """AI 模型统一管理器"""
    
    def __init__(self, models_dir=None):
        """初始化模型管理器"""
        if models_dir is None:
            # 获取项目根目录
            if getattr(sys, 'frozen', False):
                # 打包后
                base_path = Path(sys._MEIPASS)
            else:
                # 开发环境
                base_path = Path(__file__).parent.parent
            models_dir = base_path / 'models'
        
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        # 定义所有模型
        self.model_list = {
            # ========== Whisper 语音识别模型 ==========
            'whisper': {
                'dir': self.models_dir / 'whisper',
                'models': {
                    'tiny': {
                        'size': '39 MB',
                        'url': 'https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9/tiny.pt',
                        'sha256': '65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9',
                        'file': 'tiny.pt',
                        'desc': '最快，准确度较低'
                    },
                    'base': {
                        'size': '142 MB',
                        'url': 'https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt',
                        'sha256': 'ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e',
                        'file': 'base.pt',
                        'desc': '推荐，平衡速度和准确度'
                    },
                    'small': {
                        'size': '466 MB',
                        'url': 'https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt',
                        'sha256': '9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794',
                        'file': 'small.pt',
                        'desc': '更准确'
                    },
                    'medium': {
                        'size': '1.5 GB',
                        'url': 'https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt',
                        'sha256': '345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1',
                        'file': 'medium.pt',
                        'desc': '很准确'
                    },
                }
            },
            
            # ========== Real-ESRGAN 图片超分辨率模型 ==========
            'realesrgan': {
                'dir': self.models_dir / 'realesrgan',
                'models': {
                    'RealESRGAN_x4plus': {
                        'size': '64 MB',
                        'url': 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth',
                        'file': 'RealESRGAN_x4plus.pth',
                        'desc': '通用4x - 适合大多数照片和图像'
                    },
                    'RealESRGAN_x4plus_anime_6B': {
                        'size': '17 MB',
                        'url': 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth',
                        'file': 'RealESRGAN_x4plus_anime_6B.pth',
                        'desc': '动漫4x - 专为动漫、漫画设计'
                    },
                    'RealESRGAN_x2plus': {
                        'size': '64 MB',
                        'url': 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth',
                        'file': 'RealESRGAN_x2plus.pth',
                        'desc': '通用2x - 轻度放大，速度快'
                    },
                    'realesr-general-x4v3': {
                        'size': '64 MB',
                        'url': 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth',
                        'file': 'realesr-general-x4v3.pth',
                        'desc': '通用v3 - 改进的通用模型，细节更好'
                    },
                }
            },
            
            # ========== RIFE 视频插帧模型 ==========
            'rife': {
                'dir': self.models_dir / 'rife',
                'models': {
                    'rife-v4.6': {
                        'size': '40 MB',
                        'url': 'https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-v4.6.zip',
                        'file': 'rife-v4.6.pth',
                        'desc': 'RIFE v4.6 - 最新视频插帧模型'
                    },
                }
            },
        }
    
    def download_file(self, url, save_path, desc="下载中"):
        """下载文件并显示进度"""
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"\n正在下载: {desc}")
        print(f"URL: {url}")
        print(f"保存到: {save_path}")
        
        def progress_hook(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                percent = min(downloaded * 100 / total_size, 100)
                bar_length = 40
                filled = int(bar_length * percent / 100)
                bar = '█' * filled + '-' * (bar_length - filled)
                print(f'\r[{bar}] {percent:.1f}% ({downloaded/1024/1024:.1f}/{total_size/1024/1024:.1f} MB)', end='', flush=True)
        
        try:
            urllib.request.urlretrieve(url, save_path, progress_hook)
            print('\n✓ 下载完成')
            return True
        except Exception as e:
            print(f'\n✗ 下载失败: {e}')
            if save_path.exists():
                save_path.unlink()
            return False
    
    def check_model_exists(self, category, model_name):
        """检查模型是否已存在"""
        model_info = self.model_list[category]['models'][model_name]
        model_dir = self.model_list[category]['dir']
        model_path = model_dir / model_info['file']
        return model_path.exists()
    
    def download_model(self, category, model_name):
        """下载指定模型"""
        if category not in self.model_list:
            print(f"✗ 未知的模型类别: {category}")
            return False
        
        if model_name not in self.model_list[category]['models']:
            print(f"✗ 未知的模型: {model_name}")
            return False
        
        model_info = self.model_list[category]['models'][model_name]
        model_dir = self.model_list[category]['dir']
        model_path = model_dir / model_info['file']
        
        # 检查是否已存在
        if model_path.exists():
            print(f"✓ 模型已存在: {model_path}")
            return True
        
        # 下载
        desc = f"{model_name} ({model_info['size']}) - {model_info['desc']}"
        return self.download_file(model_info['url'], model_path, desc)
    
    def download_essential_models(self):
        """下载所有必需的模型（推荐配置）"""
        print("=" * 60)
        print("  下载必需的 AI 模型")
        print("=" * 60)
        
        essential = [
            ('whisper', 'base'),  # 字幕生成
            ('realesrgan', 'RealESRGAN_x4plus'),  # 图片超分
        ]
        
        success_count = 0
        total_count = len(essential)
        
        for category, model_name in essential:
            print(f"\n[{success_count + 1}/{total_count}] {category} / {model_name}")
            if self.download_model(category, model_name):
                success_count += 1
        
        print("\n" + "=" * 60)
        print(f"  完成: {success_count}/{total_count} 个模型下载成功")
        print("=" * 60)
        
        return success_count == total_count
    
    def download_all_models(self):
        """下载所有模型"""
        print("=" * 60)
        print("  下载所有 AI 模型")
        print("=" * 60)
        
        success_count = 0
        total_count = 0
        
        for category, cat_info in self.model_list.items():
            for model_name in cat_info['models'].keys():
                total_count += 1
        
        for category, cat_info in self.model_list.items():
            print(f"\n{'=' * 60}")
            print(f"  {category.upper()} 模型")
            print(f"{'=' * 60}")
            
            for model_name in cat_info['models'].keys():
                print(f"\n[{success_count + 1}/{total_count}] {model_name}")
                if self.download_model(category, model_name):
                    success_count += 1
        
        print("\n" + "=" * 60)
        print(f"  完成: {success_count}/{total_count} 个模型下载成功")
        print("=" * 60)
        
        return success_count == total_count
    
    def list_models(self):
        """列出所有可用模型"""
        print("\n可用的 AI 模型:")
        print("=" * 80)
        
        for category, cat_info in self.model_list.items():
            print(f"\n【{category.upper()}】")
            print(f"  目录: {cat_info['dir']}")
            print(f"  模型:")
            
            for model_name, model_info in cat_info['models'].items():
                exists = self.check_model_exists(category, model_name)
                status = "✓ 已下载" if exists else "✗ 未下载"
                print(f"    - {model_name:<30} {model_info['size']:>10}  {status}")
                print(f"      {model_info['desc']}")


def main():
    """主函数"""
    import sys
    
    manager = AIModelManager()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'list':
            manager.list_models()
        elif command == 'download-essential':
            manager.download_essential_models()
        elif command == 'download-all':
            manager.download_all_models()
        elif command == 'download':
            if len(sys.argv) == 4:
                category = sys.argv[2]
                model_name = sys.argv[3]
                manager.download_model(category, model_name)
            else:
                print("用法: python ai_model_manager.py download <category> <model_name>")
        else:
            print(f"未知命令: {command}")
            print_usage()
    else:
        print_usage()


def print_usage():
    """打印使用说明"""
    print("""
AI 模型管理器 - 使用说明

命令:
    list                    列出所有可用模型
    download-essential      下载必需模型（推荐，约200MB）
    download-all           下载所有模型（约2GB+）
    download <cat> <name>  下载指定模型

示例:
    python ai_model_manager.py list
    python ai_model_manager.py download-essential
    python ai_model_manager.py download whisper base
    python ai_model_manager.py download realesrgan RealESRGAN_x4plus
""")


if __name__ == '__main__':
    main()
