"""
修复并安装所有依赖
智能处理版本冲突和安装问题
"""
import subprocess
import sys


def run_command(cmd, description="", ignore_error=False):
    """运行命令"""
    if description:
        print(f"\n{'='*60}")
        print(f"{description}")
        print('='*60)
    
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        
        if result.returncode != 0 and not ignore_error:
            print(f"❌ 命令失败: {cmd}")
            print(f"错误: {result.stderr}")
            return False
        
        if result.stdout:
            print(result.stdout)
        
        return True
    except Exception as e:
        print(f"❌ 执行出错: {e}")
        return False


def install_packages():
    """安装所有依赖"""
    print("="*60)
    print("  依赖安装工具 - 自动修复版本冲突")
    print("="*60)
    
    # 1. 升级pip
    run_command(
        f"{sys.executable} -m pip install --upgrade pip",
        "1. 升级pip..."
    )
    
    # 2. 安装PyInstaller
    run_command(
        f"{sys.executable} -m pip install pyinstaller",
        "2. 安装PyInstaller..."
    )
    
    # 3. 核心依赖（必须安装）
    core_packages = [
        "PySide6>=6.6.0",
        "Pillow>=10.0.0",
        "opencv-python>=4.8.0",
        "numpy>=1.24.0,<2.0.0",
    ]
    
    print("\n" + "="*60)
    print("3. 安装核心依赖（必需）...")
    print("="*60)
    
    for package in core_packages:
        print(f"\n安装: {package}")
        run_command(
            f"{sys.executable} -m pip install \"{package}\"",
            ignore_error=True
        )
    
    # 4. AI依赖（尝试安装，失败不影响）
    ai_packages = [
        ("torch>=2.0.0", "PyTorch (AI模型支持)"),
        ("torchvision>=0.15.0", "TorchVision"),
        ("basicsr>=1.4.2", "BasicSR (图像增强)"),
        ("realesrgan>=0.3.0", "RealESRGAN (超分辨率)"),
        ("openai-whisper>=20231117", "Whisper (语音识别)"),
    ]
    
    print("\n" + "="*60)
    print("4. 安装AI依赖（可选）...")
    print("="*60)
    
    for package, description in ai_packages:
        print(f"\n安装: {description}")
        success = run_command(
            f"{sys.executable} -m pip install \"{package}\" --no-deps",
            ignore_error=True
        )
        if not success:
            print(f"⚠️  {description} 安装失败（可选依赖，不影响基本功能）")
    
    # 5. 其他工具依赖
    tool_packages = [
        ("moviepy>=1.0.3", "视频处理"),
        ("ffmpeg-python>=0.2.0", "FFmpeg支持"),
        ("opencv-contrib-python>=4.8.0", "OpenCV扩展"),
    ]
    
    print("\n" + "="*60)
    print("5. 安装工具依赖（可选）...")
    print("="*60)
    
    for package, description in tool_packages:
        print(f"\n安装: {description}")
        run_command(
            f"{sys.executable} -m pip install \"{package}\"",
            ignore_error=True
        )
    
    # 6. 总结
    print("\n" + "="*60)
    print("✅ 依赖安装完成！")
    print("="*60)
    print("\n已安装的包列表：")
    run_command(f"{sys.executable} -m pip list", ignore_error=True)
    
    print("\n" + "="*60)
    print("下一步：")
    print("  运行: build_simple.bat")
    print("  或: python -m PyInstaller build_exe.spec --clean")
    print("="*60)


if __name__ == "__main__":
    install_packages()
    input("\n按回车键退出...")
