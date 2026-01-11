# 🚀 打包exe完整指南 - 包含所有AI模型

## 📋 目录
- [快速开始](#快速开始)
- [打包前准备](#打包前准备)
- [三种打包方式](#三种打包方式)
- [模型管理](#模型管理)
- [常见问题](#常见问题)

---

## ⚡ 快速开始

### 方式1：包含所有模型（推荐给用户）

```bash
# 一键打包，自动下载Whisper模型
build_with_models.bat
```

### 方式2：普通打包（包含现有模型）

```bash
# 打包现有的所有文件和模型
build.bat
```

### 方式3：轻量级打包（不含模型）

```bash
# 手动打包，用户自行下载模型
pyinstaller build_exe.spec --clean
```

---

## 🎯 打包前准备

### 1. 检查Python环境

```bash
python --version
# 需要 Python 3.8 或更高版本
```

### 2. 激活虚拟环境（如果有）

```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### 3. 安装必要依赖

```bash
pip install -r requirements.txt
pip install pyinstaller
```

### 4. 准备AI模型文件

根据需要下载不同的模型：

#### Whisper模型（语音识别）
```bash
# 自动下载base模型（推荐）
python download_whisper_model.py

# 或手动下载到 models/whisper/ 目录：
# - tiny.pt (39MB) - 最快
# - base.pt (74MB) - 推荐 ✅
# - small.pt (244MB) - 更准确
# - medium.pt (769MB) - 很准确
# - large.pt (1550MB) - 最准确
```

#### RealESRGAN模型（图像超分辨率）
```
models/realesrgan/
├── RealESRGAN_x4plus.pth              ✅ (67MB) 通用4x
└── RealESRGAN_x4plus_anime_6B.pth     ✅ (17MB) 动漫4x
```

#### 其他模型（可选）
```
models/
├── rife/                   # 视频插帧模型
├── film/                   # 视频帧插值模型
└── Practical-RIFE/        # RIFE实现
```

---

## 📦 三种打包方式详解

### 方式A：完整版打包（推荐给最终用户）

**特点**：包含所有AI模型，用户开箱即用

```bash
build_with_models.bat
```

**包含内容**：
- ✅ 应用程序本体
- ✅ Whisper base模型（74MB）
- ✅ RealESRGAN模型（84MB）
- ✅ 所有resources资源
- ✅ 所有配置文件

**打包大小**：约 500-800MB

**用户体验**：
- 双击即用，无需配置
- 所有功能立即可用
- 不需要网络下载模型

**命令详解**：
```batch
@echo off
# 1. 激活虚拟环境
call .venv\Scripts\activate.bat

# 2. 安装依赖
pip install -r requirements.txt
pip install pyinstaller

# 3. 下载Whisper模型（如果不存在）
python download_whisper_model.py

# 4. 打包
pyinstaller build_exe.spec --clean --noconfirm

# 5. 完成
echo 打包完成！位置：dist\TATool_MikuUI\
```

---

### 方式B：智能打包（自动检测模型）

**特点**：打包现有模型，灵活控制大小

```bash
build.bat
```

**工作流程**：
1. 自动检测 models/ 目录下的所有模型
2. 显示找到的模型数量
3. 如果没有模型，询问是否继续打包精简版
4. 如果有模型，自动打包完整版

**打包大小**：根据模型数量变化
- 无模型：约300MB（精简版）
- 2个RealESRGAN + base Whisper：约500MB
- 所有模型：约1GB+

**优点**：
- 灵活控制包大小
- 可选择性添加模型
- 适合测试和开发

---

### 方式C：精简版打包（最小体积）

**特点**：只打包代码和资源，不含AI模型

```bash
pyinstaller build_exe.spec --clean
```

**打包大小**：约300MB

**适用场景**：
- 快速测试
- 网络分发（用户自行下载模型）
- 热更新的基础包

**用户使用时**：
- 首次使用时需要联网下载模型
- 下载时间取决于网络速度
- 适合有稳定网络的用户

---

## 🎨 自定义打包配置

### 修改 build_exe.spec

```python
# -*- mode: python ; coding: utf-8 -*-

# ===== 1. 基本信息 =====
APP_NAME = 'TATool_MikuUI'
APP_VERSION = '1.0.0'  # 修改版本号

# ===== 2. 数据文件配置 =====
datas = [
    ('resources', 'resources'),      # UI资源（必须）
    ('config', 'config'),            # 配置文件（必须）
    ('models', 'models'),            # AI模型（可选）
]

# 如果只想打包特定模型：
# datas = [
#     ('resources', 'resources'),
#     ('config', 'config'),
#     ('models/whisper', 'models/whisper'),           # 只打包Whisper
#     ('models/realesrgan', 'models/realesrgan'),     # 只打包RealESRGAN
# ]

# ===== 3. 隐藏导入 =====
hiddenimports = [
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'PIL',
    'cv2',
    'numpy',
    'torch',              # PyTorch（AI模型需要）
    'torchvision',
    'basicsr',            # Real-ESRGAN需要
    'realesrgan',
    'whisper',            # Whisper需要
    'moviepy',            # 视频处理需要
    'zhipuai',           # AI对话需要
    'openai',
]

# ===== 4. EXE配置 =====
exe = EXE(
    # ...
    console=False,        # False=无控制台窗口（推荐）
                         # True=显示控制台（调试用）
    upx=True,            # 压缩exe（减小体积）
    icon='resources/images/icon.ico',  # 应用图标
)
```

### 选择性打包模型

**场景1：只打包Whisper（字幕生成）**
```python
datas = [
    ('resources', 'resources'),
    ('config', 'config'),
    ('models/whisper/base.pt', 'models/whisper'),  # 只要base模型
]
```

**场景2：只打包RealESRGAN（图像增强）**
```python
datas = [
    ('resources', 'resources'),
    ('config', 'config'),
    ('models/realesrgan', 'models/realesrgan'),
]
```

**场景3：打包所有模型**
```python
datas = [
    ('resources', 'resources'),
    ('config', 'config'),
    ('models', 'models'),  # 所有模型
]
```

---

## 📊 打包大小对比

| 打包方式 | 大小 | 包含内容 | 启动速度 | 推荐场景 |
|---------|------|----------|----------|----------|
| 精简版 | ~300MB | 只有代码和UI | ⚡⚡⚡ | 开发测试 |
| 标准版 | ~500MB | + Whisper base + RealESRGAN | ⚡⚡ | 推荐给用户 ✅ |
| 完整版 | ~1GB+ | + 所有AI模型 | ⚡ | 专业用户 |

---

## 🔧 打包流程详解

### 完整打包步骤

```bash
# ===== 步骤1：环境准备 =====
cd taTools
python -m venv .venv              # 创建虚拟环境（首次）
.venv\Scripts\activate            # 激活虚拟环境

# ===== 步骤2：安装依赖 =====
pip install -r requirements.txt   # 安装所有依赖
pip install pyinstaller          # 安装打包工具

# ===== 步骤3：下载模型 =====
# 下载Whisper模型
python download_whisper_model.py  # 下载base模型

# 下载RealESRGAN模型（如果没有）
# 从这里下载：https://github.com/xinntao/Real-ESRGAN/releases
# 放到 models/realesrgan/ 目录

# ===== 步骤4：清理旧文件 =====
rmdir /s /q build                # 删除旧的构建文件
rmdir /s /q dist                 # 删除旧的打包文件

# ===== 步骤5：开始打包 =====
pyinstaller build_exe.spec --clean --noconfirm

# ===== 步骤6：测试 =====
dist\TATool_MikuUI\TATool_MikuUI.exe
```

### 自动化脚本（一键完成）

已为你准备好：

**Windows用户**：
```bash
build_with_models.bat    # 完整版（推荐）
build.bat               # 智能检测版
```

**Linux/Mac用户**：
创建 `build.sh`：
```bash
#!/bin/bash
source .venv/bin/activate
pip install -r requirements.txt
pip install pyinstaller
python download_whisper_model.py
pyinstaller build_exe.spec --clean --noconfirm
```

---

## 📝 模型管理

### 下载AI模型

#### 1. Whisper模型（自动下载）
```bash
python download_whisper_model.py
```

这会下载 `base.pt` 到 `models/whisper/`

#### 2. RealESRGAN模型（手动下载）

**下载地址**：
```
https://github.com/xinntao/Real-ESRGAN/releases
```

**需要下载的文件**：
- `RealESRGAN_x4plus.pth` (67MB) - 通用4倍放大
- `RealESRGAN_x4plus_anime_6B.pth` (17MB) - 动漫优化

**放置位置**：
```
models/realesrgan/
├── RealESRGAN_x4plus.pth
└── RealESRGAN_x4plus_anime_6B.pth
```

#### 3. 其他模型（可选）

根据需要下载其他模型，参考：
- [models/README.md](models/README.md)
- [models/UPSCAYL_MODELS_GUIDE.md](models/UPSCAYL_MODELS_GUIDE.md)

### 验证模型完整性

```bash
# 运行测试脚本
python test_ai_models.py
```

这会检查：
- ✅ 模型文件是否存在
- ✅ 模型是否可以加载
- ✅ 模型是否能正常工作

---

## 🎁 打包后的处理

### 1. 测试打包的exe

```bash
# 运行exe测试
cd dist\TATool_MikuUI
TATool_MikuUI.exe
```

**测试检查清单**：
- [ ] 应用能正常启动
- [ ] UI界面显示正常
- [ ] 所有工具能打开
- [ ] AI功能可以使用
- [ ] 没有报错提示

### 2. 压缩打包

```bash
# 使用7-Zip或WinRAR压缩
# 压缩整个 dist\TATool_MikuUI 文件夹

# 推荐设置：
# - 压缩格式：ZIP或7z
# - 压缩级别：标准（不要最大，太慢）
# - 生成文件名：TATool_MikuUI_v1.0.0_with_models.zip
```

**压缩后大小**：
- 精简版：约150-200MB（压缩后）
- 标准版：约250-300MB（压缩后）
- 完整版：约500-600MB（压缩后）

### 3. 分发给用户

**方式A：网盘分发**
- 百度网盘
- 阿里云盘
- OneDrive
- Google Drive

**方式B：GitHub Release**
```bash
# 1. 在GitHub仓库创建Release
# 2. 上传压缩包
# 3. 填写更新日志
# 4. 发布Release
```

**方式C：自建下载站**
- 上传到自己的服务器
- 提供HTTP下载链接

---

## ⚠️ 常见问题

### Q1: 打包后体积很大（1GB+）？

**原因**：包含了所有依赖库和模型

**解决方案**：
```bash
# 1. 使用虚拟环境，只安装必要的包
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2. 选择性打包模型（修改build_exe.spec）
datas = [
    ('resources', 'resources'),
    ('config', 'config'),
    ('models/whisper/base.pt', 'models/whisper'),  # 只要最小的模型
]

# 3. 使用UPX压缩
exe = EXE(
    # ...
    upx=True,              # 启用UPX压缩
    upx_exclude=[],
)
```

### Q2: 打包后运行报错"找不到模型"？

**原因**：模型路径配置问题

**解决方案**：
```python
# 在代码中使用相对路径
import sys
import os

def get_models_dir():
    if getattr(sys, 'frozen', False):
        # 打包后的路径
        base_path = sys._MEIPASS
    else:
        # 开发环境路径
        base_path = os.path.dirname(__file__)
    
    return os.path.join(base_path, 'models')
```

### Q3: 打包报错"Module not found"？

**解决方案**：
```python
# 在 build_exe.spec 中添加缺失的模块
hiddenimports = [
    # ... 现有导入
    '缺失的模块名',  # 添加报错提示的模块
]
```

### Q4: 打包后启动很慢？

**原因**：
- 包含太多模型
- 杀毒软件扫描

**解决方案**：
1. 使用精简版（延迟加载模型）
2. 添加到杀毒软件白名单
3. 优化启动代码（延迟导入）

### Q5: 想要显示控制台调试？

**修改 build_exe.spec**：
```python
exe = EXE(
    # ...
    console=True,  # 改为True显示控制台
)
```

### Q6: 如何添加应用图标？

```python
# 1. 准备icon.ico文件（放在resources/images/）

# 2. 在build_exe.spec中配置
exe = EXE(
    # ...
    icon='resources/images/icon.ico',
)
```

### Q7: 打包后exe被杀毒软件删除？

**原因**：PyInstaller打包的exe容易被误报

**解决方案**：
1. 使用代码签名证书
2. 上传到杀毒软件厂商申请白名单
3. 告知用户添加信任

---

## 📋 打包检查清单

打包前确认：
- [ ] Python环境正确（3.8+）
- [ ] 所有依赖已安装
- [ ] AI模型文件已下载
- [ ] 虚拟环境已激活
- [ ] build_exe.spec配置正确
- [ ] 版本号已更新

打包后测试：
- [ ] exe能正常启动
- [ ] 界面显示正常
- [ ] 所有功能可用
- [ ] AI模型加载成功
- [ ] 没有报错信息
- [ ] 性能符合预期

分发前检查：
- [ ] 压缩包完整
- [ ] 文件名清晰（包含版本号）
- [ ] 准备好使用说明
- [ ] 测试下载和解压

---

## 🚀 快速命令参考

```bash
# ===== 环境准备 =====
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install pyinstaller

# ===== 下载模型 =====
python download_whisper_model.py

# ===== 一键打包 =====
build_with_models.bat          # Windows完整版
build.bat                     # Windows智能版
pyinstaller build_exe.spec --clean  # 手动打包

# ===== 测试 =====
dist\TATool_MikuUI\TATool_MikuUI.exe

# ===== 清理 =====
rmdir /s /q build dist
```

---

## 📚 相关文档

- [BUILD_GUIDE.md](BUILD_GUIDE.md) - 基础打包说明
- [BUILD_WITH_MODELS.md](BUILD_WITH_MODELS.md) - 带模型打包
- [models/README.md](models/README.md) - 模型说明
- [HOT_UPDATE_GUIDE.md](HOT_UPDATE_GUIDE.md) - 热更新功能

---

## 💡 高级技巧

### 1. 多版本打包

创建不同的spec文件：
```
build_exe.spec           # 完整版
build_exe_lite.spec      # 精简版
build_exe_portable.spec  # 便携版
```

### 2. 自动化CI/CD

使用GitHub Actions自动打包：
```yaml
name: Build Release
on: [push, release]
jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
      - run: pip install -r requirements.txt
      - run: pyinstaller build_exe.spec
      - uses: actions/upload-artifact@v2
        with:
          name: TATool_MikuUI
          path: dist/
```

### 3. 优化启动速度

```python
# 延迟导入重模块
def load_ai_model():
    import torch
    import whisper
    # ... 只在需要时导入
```

---

## ✨ 总结

**推荐打包方式**：

1. **开发测试** → `build.bat` （智能版）
2. **给用户** → `build_with_models.bat` （完整版）
3. **快速分享** → 精简版 + 热更新

现在你可以：
```bash
# 一行命令搞定！
build_with_models.bat
```

打包完成后：
1. 测试 `dist\TATool_MikuUI\TATool_MikuUI.exe`
2. 压缩整个文件夹
3. 分享给用户！

🎉 就这么简单！
