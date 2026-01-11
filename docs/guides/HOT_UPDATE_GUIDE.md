# 热更新功能实现指南

## 概述

本项目实现了完整的热更新系统，支持：
- ✅ 自动检查更新
- ✅ 后台下载更新包
- ✅ 文件校验（SHA256）
- ✅ 自动备份和恢复
- ✅ 不中断运行的更新
- ✅ 强制更新支持

## 架构设计

### 1. 核心模块

```
utils/updater.py         - 热更新核心逻辑
ui/widgets/update_dialog.py  - 更新UI对话框
version.json            - 本地版本信息
```

### 2. 工作流程

```
启动检查 → 发现新版本 → 显示更新对话框 → 下载更新包 → 
验证文件 → 备份当前版本 → 应用更新 → 重启应用
```

## 快速开始

### 步骤1: 在主窗口集成更新功能

在你的主窗口（如 `MikuMainWindow`）中添加：

```python
from PySide6.QtCore import QTimer
from utils.updater import HotUpdater
from ui.widgets.update_dialog import UpdateDialog

class MikuMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # 配置更新器
        self.current_version = "1.0.0"  # 当前版本
        self.update_url = "https://your-server.com/update.json"  # 更新信息URL
        self.updater = HotUpdater(self.current_version, self.update_url)
        
        # 启动时检查更新（延迟3秒避免影响启动速度）
        QTimer.singleShot(3000, self.check_for_updates)
    
    def check_for_updates(self):
        """检查更新"""
        checker = self.updater.check_update()
        checker.update_available.connect(self.on_update_available)
        checker.no_update.connect(self.on_no_update)
        checker.error_occurred.connect(self.on_update_error)
        checker.start()
    
    def on_update_available(self, update_info):
        """发现新版本"""
        dialog = UpdateDialog(update_info, self)
        dialog.update_confirmed.connect(lambda: self.download_update(update_info))
        dialog.exec()
    
    def download_update(self, update_info):
        """下载更新"""
        downloader = self.updater.download_update(update_info)
        downloader.download_progress.connect(self.on_download_progress)
        downloader.download_finished.connect(self.on_download_finished)
        downloader.download_failed.connect(self.on_download_failed)
        downloader.start()
    
    def on_download_progress(self, downloaded, total):
        """下载进度"""
        # 更新进度条
        pass
    
    def on_download_finished(self, file_path):
        """下载完成"""
        if self.updater.apply_update(file_path):
            # 更新成功，重启应用
            self.updater.restart_app()
        else:
            # 更新失败
            QMessageBox.warning(self, "更新失败", "应用更新失败，已恢复到原版本")
    
    def on_download_failed(self, error_msg):
        """下载失败"""
        QMessageBox.warning(self, "下载失败", error_msg)
    
    def on_no_update(self):
        """没有更新"""
        print("当前已是最新版本")
    
    def on_update_error(self, error_msg):
        """检查更新出错"""
        print(f"检查更新失败: {error_msg}")
```

### 步骤2: 准备更新服务器

#### 方案A: 使用GitHub Release（推荐）

1. 在GitHub仓库创建Release
2. 上传更新包zip文件
3. 创建`update.json`文件：

```json
{
  "version": "1.0.1",
  "download_url": "https://github.com/用户名/仓库名/releases/download/v1.0.1/TATool-1.0.1.zip",
  "file_hash": "abc123def456...",
  "changelog": "✨ 新功能\n- 添加了XXX功能\n- 优化了YYY性能\n\n🐛 Bug修复\n- 修复了ZZZ问题",
  "force_update": false
}
```

#### 方案B: 使用自己的服务器

1. 部署一个简单的HTTP服务器
2. 上传更新包和update.json
3. 确保服务器支持Range请求（断点续传）

### 步骤3: 打包更新包

创建更新脚本 `create_update_package.py`:

```python
import os
import zipfile
import hashlib
import json

def create_update_package(version, output_file="update.zip"):
    """创建更新包"""
    
    # 需要打包的文件和目录
    items_to_package = [
        'resources',  # 资源文件
        'config',     # 配置文件
        'ui',         # UI模块
        'utils',      # 工具模块
        'models',     # AI模型（可选）
    ]
    
    # 创建zip文件
    with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for item in items_to_package:
            if os.path.exists(item):
                if os.path.isfile(item):
                    zipf.write(item)
                else:
                    for root, dirs, files in os.walk(item):
                        for file in files:
                            file_path = os.path.join(root, file)
                            zipf.write(file_path)
    
    # 计算文件hash
    sha256_hash = hashlib.sha256()
    with open(output_file, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    file_hash = sha256_hash.hexdigest()
    
    print(f"✅ 更新包创建成功: {output_file}")
    print(f"📦 文件大小: {os.path.getsize(output_file) / (1024*1024):.2f} MB")
    print(f"🔒 SHA256: {file_hash}")
    
    # 生成update.json模板
    update_info = {
        "version": version,
        "download_url": f"https://your-server.com/releases/{output_file}",
        "file_hash": file_hash,
        "changelog": "请在这里填写更新日志",
        "force_update": False
    }
    
    with open("update.json", "w", encoding="utf-8") as f:
        json.dump(update_info, f, indent=2, ensure_ascii=False)
    
    print(f"✅ 更新信息已生成: update.json")
    return file_hash

if __name__ == "__main__":
    create_update_package("1.0.1", "TATool-1.0.1.zip")
```

## 使用方式

### 开发阶段

1. 修改代码和资源文件
2. 运行 `python create_update_package.py` 生成更新包
3. 上传到服务器/GitHub Release
4. 更新服务器上的 `update.json`

### 用户端

1. 用户启动应用
2. 应用自动检查更新
3. 如有更新，显示更新对话框
4. 用户确认后自动下载、安装、重启

## 高级配置

### 1. 增量更新

对于大型应用，可以实现增量更新：

```python
# 在UpdateInfo中添加
class UpdateInfo:
    def __init__(self, ...):
        self.update_type = "full"  # full/incremental
        self.base_version = ""     # 增量更新的基础版本
        self.patch_files = []      # 需要更新的文件列表
```

### 2. 多通道更新

支持稳定版、测试版等多个更新通道：

```python
self.updater = HotUpdater(
    current_version="1.0.0",
    update_url="https://your-server.com/update-stable.json"  # 或 update-beta.json
)
```

### 3. 静默更新

在后台自动下载，用户关闭时应用更新：

```python
def closeEvent(self, event):
    if self.has_pending_update:
        self.updater.apply_update(self.pending_update_file)
        self.updater.restart_app()
    event.accept()
```

## 打包注意事项

### 1. 修改build_exe.spec

在spec文件中添加版本信息：

```python
# 在顶部添加
APP_VERSION = '1.0.0'

# 在exe配置中添加
exe = EXE(
    pyz,
    a.scripts,
    # ... 其他配置
    name=f'{APP_NAME}-{APP_VERSION}',
    version='version_info.txt',  # Windows版本信息
)
```

### 2. 创建version_info.txt

```python
# version_info.txt
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    # ... 其他版本信息
  ),
  # ...
)
```

### 3. 更新时跳过exe文件

热更新会自动跳过正在运行的exe文件，只更新：
- resources/ (资源文件)
- config/ (配置文件)
- ui/ (UI模块 - 如果打包成.pyd)
- utils/ (工具模块)
- models/ (AI模型)

## 测试更新功能

### 1. 本地测试

```python
# 创建本地测试服务器
python -m http.server 8000

# 将update.json和更新包放在当前目录
# 更新URL设置为: http://localhost:8000/update.json
```

### 2. 模拟更新

```python
# test_update.py
from utils.updater import HotUpdater, UpdateInfo

updater = HotUpdater("1.0.0", "http://localhost:8000/update.json")
checker = updater.check_update()
checker.update_available.connect(lambda info: print(f"发现新版本: {info.version}"))
checker.start()
```

## 常见问题

### Q1: 更新后exe无法启动？
A: 确保更新包中不包含exe文件，只包含可更新的资源和模块

### Q2: 下载速度慢？
A: 使用CDN加速，或者支持断点续传

### Q3: 更新失败如何回滚？
A: 系统会自动备份，失败时自动恢复

### Q4: 如何实现强制更新？
A: 在update.json中设置 `"force_update": true`

### Q5: 能否更新exe本身？
A: 可以，但需要使用启动器（launcher）方式：
- 主程序是一个小的launcher.exe
- 实际程序是app.exe
- launcher负责更新app.exe后启动

## 安全建议

1. ✅ 使用HTTPS传输更新包
2. ✅ 验证文件SHA256哈希
3. ✅ 数字签名（可选）
4. ✅ 加密更新包（敏感应用）
5. ✅ 限制更新服务器访问

## 下一步

1. 在主窗口集成更新功能
2. 配置更新服务器
3. 测试完整更新流程
4. 发布第一个更新版本

## 参考代码

完整示例代码见：
- `utils/updater.py` - 核心更新逻辑
- `ui/widgets/update_dialog.py` - 更新UI
- `create_update_package.py` - 打包脚本（需创建）
