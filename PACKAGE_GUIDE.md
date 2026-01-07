# TATool 程序打包指南

## 快速打包

### 一键打包（推荐）
```bash
build.bat
```

脚本会自动完成：
1. ✅ 激活虚拟环境
2. ✅ 检查安装 PyInstaller
3. ✅ 清理旧构建
4. ✅ 检查 AI 模型
5. ✅ 使用 PyInstaller 打包
6. ✅ 自动测试运行

## 打包前准备

### 1. 确保虚拟环境已创建并安装依赖

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
.venv\Scripts\activate

# 安装所有依赖
pip install -r requirements.txt
```

### 2. 安装 PyInstaller

```bash
pip install pyinstaller
```

### 3. （可选）下载 AI 模型

如果需要打包完整版（包含 AI 模型），请下载模型文件到 `models/` 目录：

#### 图片增强模型（RealESRGAN）
- RealESRGAN_x4plus.pth (通用4x，67MB) - 推荐
- RealESRGAN_x4plus_anime_6B.pth (动漫4x，18MB)
- RealESRGAN_x2plus.pth (通用2x，67MB)
- 等等...

#### 字幕生成模型（Whisper）
Whisper 模型会在首次使用时自动下载，无需手动准备。

## 打包版本选择

### 精简版（约 300-400MB）
- ❌ 不包含 AI 图片增强模型
- ✅ 包含所有基础功能
- ✅ 包含字幕生成（Whisper 首次使用时自动下载）
- ✅ 包含 AI 对话功能
- ✅ 包含图片转换、视频剪辑等工具

**适合**：
- 首次发布测试
- 网络良好的用户（可在线下载模型）
- 不需要 AI 图片增强功能

### 完整版（约 500-700MB）
- ✅ 包含 AI 图片增强模型
- ✅ 开箱即用，无需额外下载
- ✅ 所有功能完整可用

**适合**：
- 正式发布
- 离线使用场景
- 需要完整功能的用户

## 手动打包步骤

如果需要自定义打包，可以手动执行：

### 1. 清理旧构建
```bash
rd /s /q build
rd /s /q dist
```

### 2. 执行打包
```bash
pyinstaller build_exe.spec --clean
```

### 3. 查看结果
打包后的文件在：`dist\TATool_MikuUI\`

## 打包配置说明

### build_exe.spec 文件

主要配置项：

```python
# 应用信息
APP_NAME = 'TATool_MikuUI'
APP_VERSION = '1.0.0'

# 数据文件
datas = [
    ('resources', 'resources'),  # QSS样式、图标等
    ('models', 'models'),        # AI模型（可选）
    ('config', 'config'),        # 配置文件
]

# 隐藏导入
hiddenimports = [
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'whisper',      # 字幕生成
    'moviepy',      # 视频处理
    'realesrgan',   # AI图片增强
    # ... 更多
]

# EXE配置
exe = EXE(
    # ...
    console=False,  # 不显示控制台
    icon='resources/images/icon.ico',  # 应用图标
)
```

## 自定义打包

### 修改应用名称

编辑 `build_exe.spec`：
```python
APP_NAME = '你的应用名称'
APP_VERSION = '2.0.0'
```

### 添加应用图标

1. 准备 `.ico` 格式图标文件
2. 放到 `resources/images/icon.ico`
3. 重新打包

### 包含/排除模块

编辑 `hiddenimports` 列表：

```python
hiddenimports = [
    # 必需的模块
    'PySide6.QtCore',
    # ...
    
    # 如果不需要字幕生成，可注释掉：
    # 'whisper',
    # 'moviepy',
]
```

### 包含/排除文件

编辑 `datas` 列表：

```python
datas = [
    ('resources', 'resources'),
    # ('models', 'models'),  # 注释掉则不包含模型
    ('config', 'config'),
]
```

## 优化打包体积

### 1. 使用 UPX 压缩

UPX 已在配置中启用：
```python
exe = EXE(
    # ...
    upx=True,  # 启用 UPX 压缩
)
```

下载 UPX：https://upx.github.io/

### 2. 排除不必要的模块

在 `build_exe.spec` 中添加：
```python
excludes = [
    'matplotlib',  # 如果不用图表
    'scipy',       # 如果不用科学计算
    # ...
]
```

### 3. 单文件打包（不推荐）

如果需要打包成单个 exe 文件：

```python
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,  # 添加
    a.zipfiles,  # 添加
    a.datas,     # 添加
    # ...
    onefile=True,  # 单文件模式
)
```

**缺点**：
- 启动速度慢（需要解压）
- 文件更大
- 可能被杀毒软件误报

## 打包常见问题

### Q1: ModuleNotFoundError
**A:** 添加缺失的模块到 `hiddenimports`：
```python
hiddenimports = [
    # ...
    '缺失的模块名',
]
```

### Q2: 找不到资源文件
**A:** 检查 `datas` 配置，确保路径正确：
```python
datas = [
    ('resources', 'resources'),  # (源路径, 目标路径)
]
```

### Q3: DLL 错误
**A:** 
1. 确保虚拟环境中所有依赖都已正确安装
2. 检查是否缺少 Visual C++ 运行库
3. 添加缺失的 DLL 到 `binaries`

### Q4: 打包文件太大
**A:**
1. 不包含 AI 模型（精简版）
2. 使用 UPX 压缩
3. 排除不必要的依赖
4. 使用 `--exclude-module` 参数

### Q5: 程序无法启动
**A:**
1. 检查是否有 console 输出错误
2. 临时设置 `console=True` 查看错误信息
3. 检查所有资源文件是否正确打包
4. 在其他电脑上测试（不同环境）

### Q6: Whisper 模型无法加载
**A:** 
Whisper 模型会在首次使用时自动下载，无需打包。
如需离线使用，需要手动预下载模型到用户的缓存目录。

## 发布清单

打包完成后，发布前检查：

- [ ] 程序能正常启动
- [ ] 所有功能正常工作
- [ ] 资源文件加载正常（图标、样式等）
- [ ] AI 功能正常（如果包含模型）
- [ ] 字幕生成功能正常（Whisper 自动下载）
- [ ] 在不同电脑上测试
- [ ] 检查文件大小合理
- [ ] 准备好用户手册
- [ ] 准备好安装说明

## 分发建议

### 目录结构
```
TATool_MikuUI/
├── TATool_MikuUI.exe      # 主程序
├── _internal/              # 依赖文件（自动生成）
│   ├── PySide6/
│   ├── torch/
│   ├── ...
├── resources/              # 资源文件
│   ├── qss/
│   └── images/
├── models/                 # AI模型（可选）
│   └── *.pth
└── config/                 # 配置文件
    └── ai_config.json
```

### 压缩分发

**精简版**：
```bash
# 压缩为 ZIP
7z a TATool_MikuUI_Lite_v1.0.0.zip dist\TATool_MikuUI\*
```

**完整版**：
```bash
# 包含模型的完整版
7z a TATool_MikuUI_Full_v1.0.0.zip dist\TATool_MikuUI\*
```

### 版本命名建议
- `TATool_MikuUI_Lite_v1.0.0.zip` - 精简版
- `TATool_MikuUI_Full_v1.0.0.zip` - 完整版
- `TATool_MikuUI_Portable_v1.0.0.zip` - 便携版

## 持续集成（CI/CD）

可以使用 GitHub Actions 自动打包：

```yaml
# .github/workflows/build.yml
name: Build Executable

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: windows-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pyinstaller
    
    - name: Build executable
      run: pyinstaller build_exe.spec --clean
    
    - name: Upload artifact
      uses: actions/upload-artifact@v3
      with:
        name: TATool_MikuUI
        path: dist/TATool_MikuUI/
```

## 相关文档

- [BUILD_GUIDE.md](BUILD_GUIDE.md) - 项目构建指南
- [README.md](README.md) - 项目说明
- [requirements.txt](requirements.txt) - 依赖列表

## 技术支持

如有打包问题，请：
1. 查看 `build.bat` 输出的错误信息
2. 检查 `build/` 目录下的日志
3. 提交 Issue 并附上详细错误信息
