# 热更新快速开始指南

## 🚀 5分钟快速上手

### 第一步：测试热更新功能

运行测试程序：
```bash
python test_hot_update.py
```

在测试窗口中：
1. 点击"模拟发现新版本"查看更新对话框
2. 点击"测试版本比较"验证版本比较逻辑
3. 点击"启动本地测试服务器"测试完整流程

### 第二步：创建更新包

```bash
# 方式1: 使用bat脚本（Windows）
create_update.bat

# 方式2: 直接运行Python脚本
python create_update_package.py 1.0.1

# 方式3: 命令行指定版本
python create_update_package.py 1.0.1
```

按提示选择打包类型：
- **完整包**：包含所有文件（包括AI模型，较大）
- **轻量包**：不含AI模型（推荐用于常规更新）
- **资源包**：仅UI和配置（最小）

### 第三步：部署更新

#### 方案A：使用GitHub Release（免费推荐）

1. 在GitHub创建新Release
2. 上传生成的zip文件
3. 将 `releases/update-lite.json` 中的 `download_url` 改为GitHub下载链接：
   ```json
   {
     "download_url": "https://github.com/用户名/仓库名/releases/download/v1.0.1/TATool-1.0.1-lite-20260111.zip"
   }
   ```
4. 将 `update-lite.json` 上传到某个公开访问的地方（GitHub Pages、Gist等）

#### 方案B：使用自己的服务器

1. 上传zip文件到服务器
2. 上传 `update-lite.json` 到服务器
3. 确保文件可以通过HTTP访问

### 第四步：在应用中集成

参考 [ui/update_integration_example.py](ui/update_integration_example.py)，在主窗口添加代码：

```python
from utils.updater import HotUpdater
from ui.widgets.update_dialog import UpdateDialog

# 在 __init__ 中
self.updater = HotUpdater("1.0.0", "https://your-server.com/update-lite.json")
QTimer.singleShot(3000, self.check_for_updates)

# 添加检查更新方法
def check_for_updates(self):
    checker = self.updater.check_update()
    checker.update_available.connect(self.on_update_available)
    checker.start()

def on_update_available(self, update_info):
    dialog = UpdateDialog(update_info, self)
    dialog.update_confirmed.connect(lambda: self.download_update(update_info, dialog))
    dialog.exec()
```

完整集成代码请查看：[ui/update_integration_example.py](ui/update_integration_example.py)

### 第五步：打包exe

使用现有的打包脚本：
```bash
build.bat
```

确保 `build_exe.spec` 中的版本号是正确的。

## 📋 完整工作流程

### 开发新版本

1. **修改代码**
   - 更新 `build_exe.spec` 中的 `APP_VERSION`
   - 修改功能、修复bug

2. **创建更新包**
   ```bash
   create_update.bat
   # 输入版本号: 1.0.1
   # 选择: 2 (轻量包)
   ```

3. **测试更新包**
   ```bash
   python test_hot_update.py
   # 点击"启动本地测试服务器"
   # 点击"检查更新"测试
   ```

4. **部署更新**
   - 上传 `releases/TATool-1.0.1-lite-*.zip` 到GitHub Release
   - 编辑 `releases/update-lite.json`，填入正确的下载URL
   - 上传 `update-lite.json` 到公开位置

5. **发布新exe（可选）**
   ```bash
   build.bat
   ```

## 🎯 不同场景的使用方式

### 场景1：只更新UI和配置

```bash
python create_update_package.py 1.0.1
# 选择: 3 (资源包)
```

适合：
- 修改了QSS样式
- 更新了图标资源
- 调整了配置文件

### 场景2：更新代码逻辑

```bash
python create_update_package.py 1.0.1
# 选择: 2 (轻量包)
```

适合：
- 修复bug
- 添加新功能
- 优化性能

### 场景3：完整更新

```bash
python create_update_package.py 1.0.1
# 选择: 1 (完整包)
```

适合：
- 更新AI模型
- 大版本升级
- 首次安装

## 📁 文件说明

### 核心文件
```
utils/updater.py              - 热更新核心逻辑
ui/widgets/update_dialog.py  - 更新UI对话框
create_update_package.py      - 创建更新包工具
test_hot_update.py           - 测试程序
```

### 配置文件
```
version.json                  - 本地版本信息
update-lite.json             - 轻量包更新配置（需上传到服务器）
update-full.json             - 完整包更新配置
update-resources.json        - 资源包更新配置
```

### 生成目录
```
releases/                     - 更新包输出目录
  ├── TATool-1.0.1-lite-*.zip
  ├── update-lite.json
  └── ...

updates/                      - 下载的更新临时目录（自动创建）
backup/                       - 更新前的备份（自动创建）
```

## 🔧 常见问题

### Q1: 更新后exe文件没变？
**A**: 热更新不会更新exe本身，只更新资源和模块文件。如需更新exe，请重新打包。

### Q2: 如何更新exe本身？
**A**: 有两种方式：
- 方式1：使用启动器（launcher.exe）来更新主程序
- 方式2：提示用户下载完整安装包

### Q3: 更新失败怎么办？
**A**: 系统会自动恢复备份，用户数据不会丢失。

### Q4: 能否强制用户更新？
**A**: 可以，在 `update.json` 中设置 `"force_update": true`

### Q5: 更新包太大怎么办？
**A**: 
- 使用轻量包（不含AI模型）
- 使用资源包（仅UI和配置）
- 实现增量更新（需自定义）

## 🎨 自定义

### 修改更新URL
编辑主窗口中的：
```python
self.update_url = "https://your-server.com/update-lite.json"
```

### 修改检查更新时机
```python
# 启动时检查（延迟3秒）
QTimer.singleShot(3000, self.check_for_updates)

# 或每小时检查一次
self.update_timer = QTimer()
self.update_timer.timeout.connect(self.check_for_updates)
self.update_timer.start(3600000)  # 1小时
```

### 修改更新包内容
编辑 `create_update_package.py` 中的 `_get_items_to_package` 方法。

## 📚 更多文档

- [完整实现指南](HOT_UPDATE_GUIDE.md) - 详细的架构设计和实现说明
- [集成示例](ui/update_integration_example.py) - 主窗口集成代码示例

## ⚡ 下一步

1. ✅ 运行 `test_hot_update.py` 测试功能
2. ✅ 创建第一个更新包
3. ✅ 在主窗口集成更新功能
4. ✅ 配置更新服务器
5. ✅ 发布第一个更新版本

有问题？查看 [HOT_UPDATE_GUIDE.md](HOT_UPDATE_GUIDE.md) 获取详细说明。
