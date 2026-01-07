"""
测试所有 AI 模型是否能正常加载
"""
import sys
from pathlib import Path

def test_whisper():
    """测试 Whisper 模型"""
    print("\n" + "="*60)
    print("  测试 Whisper 模型")
    print("="*60)
    
    try:
        from utils.whisper_model_manager import get_model_manager
        manager = get_model_manager()
        
        # 检查 base 模型
        if manager.is_model_downloaded('base'):
            print("✓ Whisper base 模型已下载")
            model_path = manager.get_model_path('base')
            print(f"  路径: {model_path}")
            print(f"  大小: {model_path.stat().st_size / 1024 / 1024:.1f} MB")
            
            # 尝试加载
            print("\n  正在加载模型...")
            try:
                model = manager.load_model('base')
                print("✓ 模型加载成功")
                return True
            except Exception as e:
                print(f"✗ 模型加载失败: {e}")
                return False
        else:
            print("✗ Whisper base 模型未下载")
            return False
            
    except Exception as e:
        print(f"✗ Whisper 测试失败: {e}")
        return False

def test_realesrgan():
    """测试 Real-ESRGAN 模型"""
    print("\n" + "="*60)
    print("  测试 Real-ESRGAN 模型")
    print("="*60)
    
    try:
        model_dir = Path(__file__).parent / 'models' / 'realesrgan'
        model_file = model_dir / 'RealESRGAN_x4plus.pth'
        
        if model_file.exists():
            print("✓ Real-ESRGAN x4plus 模型已下载")
            print(f"  路径: {model_file}")
            print(f"  大小: {model_file.stat().st_size / 1024 / 1024:.1f} MB")
            
            # 检查动漫模型
            anime_model = model_dir / 'RealESRGAN_x4plus_anime_6B.pth'
            if anime_model.exists():
                print("✓ Real-ESRGAN 动漫模型已下载")
                print(f"  大小: {anime_model.stat().st_size / 1024 / 1024:.1f} MB")
            
            return True
        else:
            print("✗ Real-ESRGAN 模型未下载")
            return False
            
    except Exception as e:
        print(f"✗ Real-ESRGAN 测试失败: {e}")
        return False

def test_all_dependencies():
    """测试所有依赖库"""
    print("\n" + "="*60)
    print("  测试依赖库")
    print("="*60)
    
    libs = {
        'whisper': 'OpenAI Whisper',
        'moviepy': 'MoviePy',
        'cv2': 'OpenCV',
        'torch': 'PyTorch',
        'PIL': 'Pillow',
        'numpy': 'NumPy',
    }
    
    success = True
    for module_name, display_name in libs.items():
        try:
            __import__(module_name)
            print(f"✓ {display_name}")
        except ImportError:
            print(f"✗ {display_name} - 未安装")
            success = False
    
    return success

def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("  AI 模型测试")
    print("="*60)
    
    results = {
        'dependencies': test_all_dependencies(),
        'whisper': test_whisper(),
        'realesrgan': test_realesrgan(),
    }
    
    print("\n" + "="*60)
    print("  测试结果")
    print("="*60)
    
    for name, result in results.items():
        status = "✓ 通过" if result else "✗ 失败"
        print(f"  {name:<20} {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*60)
    if all_passed:
        print("  ✓ 所有测试通过！")
        print("  可以开始使用 AI 功能了")
    else:
        print("  ✗ 部分测试失败")
        print("  请检查模型文件和依赖安装")
    print("="*60)
    
    return all_passed

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
