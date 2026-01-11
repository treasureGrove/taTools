"""
创建更新包工具
用于生成热更新所需的zip包和update.json文件
"""
import os
import zipfile
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path


class UpdatePackageCreator:
    """更新包创建器"""
    
    def __init__(self, version: str):
        self.version = version
        self.root_dir = Path(__file__).parent
        self.output_dir = self.root_dir / "releases"
        self.output_dir.mkdir(exist_ok=True)
    
    def create_package(self, package_type="full"):
        """
        创建更新包
        
        Args:
            package_type: 打包类型
                - "full": 完整包（包含所有文件）
                - "lite": 轻量包（不含AI模型）
                - "resources": 仅资源包（只更新资源文件）
        """
        print(f"📦 开始创建更新包 - 版本: {self.version}")
        print(f"📦 类型: {package_type}")
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d")
        filename = f"TATool-{self.version}-{package_type}-{timestamp}.zip"
        output_path = self.output_dir / filename
        
        # 获取需要打包的文件
        items = self._get_items_to_package(package_type)
        
        # 创建zip文件
        total_size = 0
        file_count = 0
        
        print(f"\n正在打包文件...")
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for item_path, archive_name in items:
                if not item_path.exists():
                    print(f"⚠️  跳过不存在的文件: {item_path}")
                    continue
                
                if item_path.is_file():
                    zipf.write(item_path, archive_name)
                    size = item_path.stat().st_size
                    total_size += size
                    file_count += 1
                    print(f"  ✓ {archive_name} ({self._format_size(size)})")
                elif item_path.is_dir():
                    for file_path in item_path.rglob('*'):
                        if file_path.is_file():
                            # 跳过不需要的文件
                            if self._should_skip_file(file_path):
                                continue
                            
                            rel_path = file_path.relative_to(self.root_dir)
                            zipf.write(file_path, str(rel_path))
                            size = file_path.stat().st_size
                            total_size += size
                            file_count += 1
        
        # 计算文件hash
        print(f"\n正在计算文件哈希...")
        file_hash = self._calculate_hash(output_path)
        
        # 生成update.json
        update_info = self._create_update_info(filename, file_hash, package_type)
        update_json_path = self.output_dir / f"update-{package_type}.json"
        
        with open(update_json_path, 'w', encoding='utf-8') as f:
            json.dump(update_info, f, indent=2, ensure_ascii=False)
        
        # 显示统计信息
        print(f"\n" + "="*60)
        print(f"✅ 更新包创建成功！")
        print(f"="*60)
        print(f"📦 文件名: {filename}")
        print(f"📊 文件数: {file_count}")
        print(f"💾 大小: {self._format_size(total_size)}")
        print(f"🔒 SHA256: {file_hash[:16]}...{file_hash[-16:]}")
        print(f"📄 配置: {update_json_path.name}")
        print(f"📍 位置: {self.output_dir}")
        print(f"="*60)
        
        return str(output_path), file_hash
    
    def _get_items_to_package(self, package_type):
        """获取需要打包的文件列表"""
        items = []
        
        if package_type == "full":
            # 完整包：包含所有文件
            items = [
                (self.root_dir / "resources", "resources"),
                (self.root_dir / "config", "config"),
                (self.root_dir / "ui", "ui"),
                (self.root_dir / "utils", "utils"),
                (self.root_dir / "models", "models"),
                (self.root_dir / "requirements.txt", "requirements.txt"),
                (self.root_dir / "version.json", "version.json"),
            ]
        
        elif package_type == "lite":
            # 轻量包：不含AI模型
            items = [
                (self.root_dir / "resources", "resources"),
                (self.root_dir / "config", "config"),
                (self.root_dir / "ui", "ui"),
                (self.root_dir / "utils", "utils"),
                (self.root_dir / "requirements.txt", "requirements.txt"),
                (self.root_dir / "version.json", "version.json"),
            ]
        
        elif package_type == "resources":
            # 仅资源：只更新UI和配置
            items = [
                (self.root_dir / "resources", "resources"),
                (self.root_dir / "config", "config"),
                (self.root_dir / "version.json", "version.json"),
            ]
        
        return items
    
    def _should_skip_file(self, file_path: Path) -> bool:
        """判断是否应该跳过该文件"""
        # 跳过的文件类型
        skip_extensions = {'.pyc', '.pyo', '.pyd', '.so', '.exe', '.dll'}
        skip_names = {'__pycache__', '.git', '.vscode', '.idea', 'dist', 'build'}
        
        # 检查扩展名
        if file_path.suffix.lower() in skip_extensions:
            return True
        
        # 检查目录名
        for part in file_path.parts:
            if part in skip_names:
                return True
        
        return False
    
    def _calculate_hash(self, file_path: Path) -> str:
        """计算文件的SHA256哈希"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def _format_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def _create_update_info(self, filename: str, file_hash: str, package_type: str) -> dict:
        """创建更新信息"""
        # 读取现有的changelog（如果存在）
        changelog = self._get_changelog()
        
        update_info = {
            "version": self.version,
            "package_type": package_type,
            "download_url": f"https://your-server.com/releases/{filename}",
            "file_hash": file_hash,
            "file_size": os.path.getsize(self.output_dir / filename),
            "release_date": datetime.now().isoformat(),
            "changelog": changelog,
            "force_update": False,
            "min_version": "1.0.0",  # 最低兼容版本
        }
        
        return update_info
    
    def _get_changelog(self) -> str:
        """获取更新日志"""
        changelog_file = self.root_dir / f"CHANGELOG_{self.version}.md"
        
        if changelog_file.exists():
            with open(changelog_file, 'r', encoding='utf-8') as f:
                return f.read()
        
        # 默认模板
        return f"""# 版本 {self.version} 更新内容

## ✨ 新功能
- [请填写新功能]

## 🐛 Bug修复
- [请填写修复的问题]

## 🔧 优化改进
- [请填写优化内容]

## 📝 其他
- [请填写其他说明]
"""
    
    def create_version_file(self):
        """创建版本信息文件"""
        version_info = {
            "version": self.version,
            "build_date": datetime.now().isoformat(),
            "build_number": self._get_build_number(),
        }
        
        version_file = self.root_dir / "version.json"
        with open(version_file, 'w', encoding='utf-8') as f:
            json.dump(version_info, f, indent=2)
        
        print(f"✅ 版本文件已创建: {version_file}")
    
    def _get_build_number(self) -> int:
        """获取构建编号"""
        build_file = self.root_dir / ".build_number"
        
        if build_file.exists():
            with open(build_file, 'r') as f:
                build_number = int(f.read().strip()) + 1
        else:
            build_number = 1
        
        with open(build_file, 'w') as f:
            f.write(str(build_number))
        
        return build_number


def main():
    """主函数"""
    print("="*60)
    print("🚀 TATool 更新包创建工具")
    print("="*60)
    
    # 获取版本号
    if len(sys.argv) > 1:
        version = sys.argv[1]
    else:
        version = input("请输入版本号 (例如: 1.0.1): ").strip()
    
    if not version:
        print("❌ 版本号不能为空")
        return
    
    # 选择打包类型
    print("\n请选择打包类型:")
    print("1. 完整包 (包含所有文件和AI模型)")
    print("2. 轻量包 (不包含AI模型)")
    print("3. 资源包 (仅UI和配置文件)")
    print("4. 全部打包")
    
    choice = input("请选择 (1-4): ").strip()
    
    creator = UpdatePackageCreator(version)
    
    # 先创建版本文件
    creator.create_version_file()
    
    # 创建更新包
    if choice == "1":
        creator.create_package("full")
    elif choice == "2":
        creator.create_package("lite")
    elif choice == "3":
        creator.create_package("resources")
    elif choice == "4":
        print("\n正在创建所有类型的更新包...\n")
        creator.create_package("full")
        print("\n" + "-"*60 + "\n")
        creator.create_package("lite")
        print("\n" + "-"*60 + "\n")
        creator.create_package("resources")
    else:
        print("❌ 无效的选择")
        return
    
    print("\n✅ 所有任务完成！")
    print("\n📌 下一步:")
    print("1. 查看 releases/ 目录中的更新包和配置文件")
    print("2. 编辑 update-*.json 文件，填写正确的下载URL")
    print("3. 上传更新包到服务器或GitHub Release")
    print("4. 将 update.json 部署到更新服务器")


if __name__ == "__main__":
    main()
