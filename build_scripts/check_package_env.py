"""
打包环境检查工具
检查打包前的所有环境和依赖是否就绪
"""
import os
import sys
from pathlib import Path
import importlib.util


class PackageChecker:
    """打包环境检查器"""
    
    def __init__(self):
        self.root_dir = Path(__file__).parent
        self.errors = []
        self.warnings = []
        self.success = []
    
    def check_all(self):
        """执行所有检查"""
        print("="*60)
        print("🔍 打包环境检查工具")
        print("="*60)
        print()
        
        self.check_python_version()
        self.check_dependencies()
        self.check_pyinstaller()
        self.check_models()
        self.check_resources()
        self.check_config()
        self.check_spec_file()
        
        self.print_summary()
    
    def check_python_version(self):
        """检查Python版本"""
        print("📋 检查Python版本...")
        version = sys.version_info
        
        if version >= (3, 8):
            self.success.append(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")
        else:
            self.errors.append(f"❌ Python版本过低: {version.major}.{version.minor}.{version.micro} (需要 >= 3.8)")
    
    def check_dependencies(self):
        """检查依赖包"""
        print("📦 检查依赖包...")
        
        required_packages = {
            'PySide6': 'PySide6',
            'PIL': 'Pillow',
            'cv2': 'opencv-python',
            'numpy': 'numpy',
            'torch': 'torch',
            'torchvision': 'torchvision',
            'basicsr': 'basicsr',
            'realesrgan': 'realesrgan',
            'whisper': 'openai-whisper',
            'moviepy': 'moviepy',
        }
        
        for module_name, package_name in required_packages.items():
            if self._check_module(module_name):
                self.success.append(f"✅ {package_name}")
            else:
                self.warnings.append(f"⚠️  {package_name} 未安装")
    
    def check_pyinstaller(self):
        """检查PyInstaller"""
        print("🔨 检查PyInstaller...")
        
        if self._check_module('PyInstaller'):
            import PyInstaller
            version = PyInstaller.__version__
            self.success.append(f"✅ PyInstaller {version}")
        else:
            self.errors.append("❌ PyInstaller 未安装")
    
    def check_models(self):
        """检查AI模型文件"""
        print("🤖 检查AI模型...")
        
        models_dir = self.root_dir / "models"
        
        # 检查Whisper模型
        whisper_dir = models_dir / "whisper"
        whisper_models = list(whisper_dir.glob("*.pt")) if whisper_dir.exists() else []
        
        if whisper_models:
            for model in whisper_models:
                size_mb = model.stat().st_size / (1024 * 1024)
                self.success.append(f"✅ Whisper模型: {model.name} ({size_mb:.1f}MB)")
        else:
            self.warnings.append("⚠️  未找到Whisper模型 (运行 download_whisper_model.py 下载)")
        
        # 检查RealESRGAN模型
        realesrgan_dir = models_dir / "realesrgan"
        realesrgan_models = list(realesrgan_dir.glob("*.pth")) if realesrgan_dir.exists() else []
        
        if realesrgan_models:
            for model in realesrgan_models:
                size_mb = model.stat().st_size / (1024 * 1024)
                self.success.append(f"✅ RealESRGAN模型: {model.name} ({size_mb:.1f}MB)")
        else:
            self.warnings.append("⚠️  未找到RealESRGAN模型")
        
        # 总结
        total_models = len(whisper_models) + len(realesrgan_models)
        if total_models == 0:
            self.warnings.append("⚠️  将打包精简版（无AI模型）")
        else:
            self.success.append(f"✅ 共找到 {total_models} 个AI模型")
    
    def check_resources(self):
        """检查资源文件"""
        print("🎨 检查资源文件...")
        
        resources_dir = self.root_dir / "resources"
        
        if not resources_dir.exists():
            self.errors.append("❌ resources 目录不存在")
            return
        
        # 检查关键资源
        required_resources = {
            'QSS样式': resources_dir / "qss",
            '图标': resources_dir / "icons",
            '图片': resources_dir / "images",
        }
        
        for name, path in required_resources.items():
            if path.exists():
                file_count = len(list(path.rglob("*"))) if path.is_dir() else 1
                self.success.append(f"✅ {name}: {file_count} 个文件")
            else:
                self.warnings.append(f"⚠️  {name} 目录不存在: {path}")
    
    def check_config(self):
        """检查配置文件"""
        print("⚙️  检查配置文件...")
        
        config_dir = self.root_dir / "config"
        
        if config_dir.exists():
            config_files = list(config_dir.glob("*.json"))
            if config_files:
                for config in config_files:
                    self.success.append(f"✅ 配置: {config.name}")
            else:
                self.warnings.append("⚠️  config 目录为空")
        else:
            self.warnings.append("⚠️  config 目录不存在")
    
    def check_spec_file(self):
        """检查spec文件"""
        print("📄 检查spec文件...")
        
        spec_file = self.root_dir / "build_exe.spec"
        
        if spec_file.exists():
            self.success.append(f"✅ build_exe.spec 存在")
            
            # 读取并检查关键配置
            with open(spec_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
                if 'APP_VERSION' in content:
                    # 尝试提取版本号
                    for line in content.split('\n'):
                        if 'APP_VERSION' in line and '=' in line:
                            version = line.split('=')[1].strip().strip("'\"")
                            self.success.append(f"✅ 应用版本: {version}")
                            break
                
                if "icon='resources/images/icon.ico'" in content:
                    icon_path = self.root_dir / "resources/images/icon.ico"
                    if icon_path.exists():
                        self.success.append("✅ 应用图标已配置")
                    else:
                        self.warnings.append("⚠️  图标文件不存在但已在spec中配置")
        else:
            self.errors.append("❌ build_exe.spec 不存在")
    
    def _check_module(self, module_name):
        """检查模块是否可导入"""
        try:
            importlib.import_module(module_name)
            return True
        except ImportError:
            return False
    
    def print_summary(self):
        """打印检查总结"""
        print("\n" + "="*60)
        print("📊 检查结果总结")
        print("="*60)
        
        if self.success:
            print(f"\n✅ 成功 ({len(self.success)} 项):")
            for msg in self.success:
                print(f"   {msg}")
        
        if self.warnings:
            print(f"\n⚠️  警告 ({len(self.warnings)} 项):")
            for msg in self.warnings:
                print(f"   {msg}")
        
        if self.errors:
            print(f"\n❌ 错误 ({len(self.errors)} 项):")
            for msg in self.errors:
                print(f"   {msg}")
        
        print("\n" + "="*60)
        
        # 给出建议
        if self.errors:
            print("❌ 发现严重问题，请先修复错误再打包")
            print("\n建议操作:")
            if any("PyInstaller" in e for e in self.errors):
                print("  pip install pyinstaller")
            if any("Python版本" in e for e in self.errors):
                print("  请升级Python到3.8或更高版本")
            return False
        
        elif self.warnings:
            print("⚠️  可以打包，但建议先解决警告")
            print("\n建议操作:")
            if any("Whisper模型" in w for w in self.warnings):
                print("  python download_whisper_model.py")
            if any("RealESRGAN模型" in w for w in self.warnings):
                print("  从GitHub下载RealESRGAN模型")
            if any("未安装" in w for w in self.warnings):
                print("  pip install -r requirements.txt")
            print("\n或直接打包精简版:")
            print("  pyinstaller build_exe.spec --clean")
            return True
        
        else:
            print("✅ 所有检查通过！可以开始打包")
            print("\n推荐打包命令:")
            print("  build_with_models.bat  (Windows一键打包)")
            print("  或")
            print("  pyinstaller build_exe.spec --clean")
            return True
    
    def estimate_package_size(self):
        """估算打包后的大小"""
        print("\n📊 打包大小估算:")
        
        base_size = 300  # 基础程序约300MB
        model_size = 0
        
        # 计算模型大小
        models_dir = self.root_dir / "models"
        if models_dir.exists():
            for model_file in models_dir.rglob("*.pt"):
                model_size += model_file.stat().st_size / (1024 * 1024)
            for model_file in models_dir.rglob("*.pth"):
                model_size += model_file.stat().st_size / (1024 * 1024)
        
        total_size = base_size + model_size
        
        print(f"  基础程序: ~{base_size}MB")
        print(f"  AI模型: ~{model_size:.1f}MB")
        print(f"  预计总计: ~{total_size:.1f}MB")
        print(f"  压缩后约: ~{total_size * 0.6:.1f}MB")


def main():
    """主函数"""
    checker = PackageChecker()
    checker.check_all()
    checker.estimate_package_size()
    
    print("\n" + "="*60)
    print("💡 提示:")
    print("  - 完整打包指南: PACKAGE_COMPLETE_GUIDE.md")
    print("  - 快速打包: build_with_models.bat")
    print("  - 测试程序: test_hot_update.py")
    print("="*60)


if __name__ == "__main__":
    main()
