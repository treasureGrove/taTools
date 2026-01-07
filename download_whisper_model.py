"""下载Whisper模型到本地

用于在打包前将模型下载到项目目录中，这样打包后用户无需等待下载
"""
import whisper
from pathlib import Path
import shutil

def download_model_to_local():
    """下载base模型到本地models目录"""
    print("开始下载Whisper base模型...")
    
    # 创建模型目录
    models_dir = Path(__file__).parent / "models" / "whisper"
    models_dir.mkdir(parents=True, exist_ok=True)
    
    # 下载模型
    model_name = "base"
    print(f"正在下载 {model_name} 模型（约74MB）...")
    model = whisper.load_model(model_name)
    
    # 获取模型文件路径
    cache_dir = Path.home() / ".cache" / "whisper"
    model_file = cache_dir / f"{model_name}.pt"
    
    if model_file.exists():
        # 复制到项目目录
        target_file = models_dir / f"{model_name}.pt"
        print(f"复制模型文件到: {target_file}")
        shutil.copy2(model_file, target_file)
        print(f"✓ 模型下载完成: {target_file}")
        print(f"  文件大小: {target_file.stat().st_size / 1024 / 1024:.1f} MB")
        return True
    else:
        print("✗ 模型文件未找到")
        return False

if __name__ == "__main__":
    download_model_to_local()
