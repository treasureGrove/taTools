# 🎯 打包成exe - 超简单指南

## 🚀 三步搞定

### 第一步：检查环境（30秒）

```bash
python check_package_env.py
```

这会自动检查：
- ✅ Python版本
- ✅ 所有依赖包
- ✅ PyInstaller
- ✅ AI模型文件
- ✅ 资源文件
- ✅ 配置文件

### 第二步：一键打包（5-10分钟）

```bash
build_with_models.bat
```

**自动完成**：
- 激活虚拟环境
- 安装依赖
- 下载Whisper模型（如果没有）
- 打包成exe
- 包含所有AI模型

### 第三步：测试和分发

```bash
# 测试
dist\TATool_MikuUI\TATool_MikuUI.exe

# 压缩分发
# 右键 dist\TATool_MikuUI 文件夹 → 压缩
```

---

## 📦 三种打包方式

### ⭐ 方式1：完整版（推荐给用户）

```bash
build_with_models.bat
```

**包含**：
- ✅ 程序本体
- ✅ Whisper模型（语音识别）
- ✅ RealESRGAN模型（图像增强）
- ✅ 所有资源和配置

**大小**：约500-800MB
**用户体验**：开箱即用，所有功能立即可用

---

### ⚡ 方式2：智能版（自动检测）

```bash
build.bat
```

**特点**：
- 自动检测现有模型
- 如果有模型 → 打包完整版
- 如果没模型 → 打包精简版

**适合**：开发和测试

---

### 📉 方式3：精简版（最小体积）

```bash
pyinstaller build_exe.spec --clean
```

**包含**：只有代码和UI
**大小**：约300MB
**用户使用**：首次需要联网下载模型

---

## 🎨 打包大小对比

| 版本 | 大小 | 模型 | 推荐场景 |
|-----|------|------|---------|
| 精简版 | 300MB | ❌ 无 | 开发测试 |
| 标准版 | 500MB | ✅ 基础 | **推荐给用户** ⭐ |
| 完整版 | 1GB+ | ✅ 全部 | 专业用户 |

---

## 📋 完整流程

```bash
# 1. 检查环境
python check_package_env.py

# 2. 打包（三选一）
build_with_models.bat     # 完整版 ⭐推荐
build.bat                # 智能版
pyinstaller build_exe.spec --clean  # 精简版

# 3. 测试
dist\TATool_MikuUI\TATool_MikuUI.exe

# 4. 压缩分发
# 压缩 dist\TATool_MikuUI 文件夹
```

---

## ⚙️ 自定义打包

### 只打包特定模型

编辑 `build_exe.spec`：

```python
# 只打包Whisper（字幕生成）
datas = [
    ('resources', 'resources'),
    ('config', 'config'),
    ('models/whisper', 'models/whisper'),  # 只要Whisper
]

# 只打包RealESRGAN（图像增强）
datas = [
    ('resources', 'resources'),
    ('config', 'config'),
    ('models/realesrgan', 'models/realesrgan'),  # 只要RealESRGAN
]

# 打包所有模型
datas = [
    ('resources', 'resources'),
    ('config', 'config'),
    ('models', 'models'),  # 所有模型
]
```

### 修改版本号

编辑 `build_exe.spec`：

```python
APP_VERSION = '1.0.0'  # 改为你的版本号
```

### 显示/隐藏控制台

编辑 `build_exe.spec`：

```python
exe = EXE(
    # ...
    console=False,  # False=隐藏控制台，True=显示控制台（调试用）
)
```

---

## 🔧 准备AI模型

### Whisper模型（自动）

```bash
python download_whisper_model.py
```

自动下载 `base.pt` 到 `models/whisper/`

### RealESRGAN模型（手动）

1. 下载地址：https://github.com/xinntao/Real-ESRGAN/releases
2. 下载文件：
   - `RealESRGAN_x4plus.pth` (67MB)
   - `RealESRGAN_x4plus_anime_6B.pth` (17MB)
3. 放到 `models/realesrgan/` 目录

### 验证模型

```bash
python test_ai_models.py
```

---

## 📁 打包后的结构

```
dist/
└── TATool_MikuUI/           ← 整个文件夹就是应用
    ├── TATool_MikuUI.exe    ← 主程序
    ├── resources/           ← UI资源
    ├── config/              ← 配置
    ├── models/              ← AI模型
    │   ├── whisper/
    │   │   └── base.pt
    │   └── realesrgan/
    │       ├── RealESRGAN_x4plus.pth
    │       └── RealESRGAN_x4plus_anime_6B.pth
    └── ... (其他依赖文件)
```

**分发方式**：
- 压缩整个 `TATool_MikuUI` 文件夹
- 用户解压后运行 `TATool_MikuUI.exe`

---

## ⚠️ 常见问题

### Q: 打包后体积很大？
**A**: 正常，包含Python运行环境和所有依赖库
- 精简版：约300MB
- 完整版：约500-800MB

### Q: 打包失败？
**A**: 先运行检查工具
```bash
python check_package_env.py
```
根据提示解决问题

### Q: 打包后运行报错？
**A**: 
1. 检查是否有杀毒软件拦截
2. 尝试用管理员权限运行
3. 查看控制台输出（设置 console=True）

### Q: 想要更小的体积？
**A**: 使用精简版 + 热更新
```bash
# 打包精简版
pyinstaller build_exe.spec --clean

# 用户首次运行时自动下载模型
```

### Q: 如何添加图标？
**A**: 
1. 准备 `icon.ico` 文件
2. 放到 `resources/images/`
3. 已在 `build_exe.spec` 中配置

---

## 🎁 配合热更新

打包完成后，可以配合热更新系统：

```bash
# 1. 打包完整的exe（首次发布）
build_with_models.bat

# 2. 后续更新只需打包更新包
python create_update_package.py 1.0.1
```

**好处**：
- 首次下载：完整版（500MB）
- 后续更新：轻量包（50-100MB）
- 用户体验：自动更新，无需重新下载

参考：[HOT_UPDATE_GUIDE.md](HOT_UPDATE_GUIDE.md)

---

## 📚 详细文档

- **完整指南**：[PACKAGE_COMPLETE_GUIDE.md](PACKAGE_COMPLETE_GUIDE.md) - 600行详细说明
- **基础打包**：[BUILD_GUIDE.md](BUILD_GUIDE.md) - 基础步骤
- **带模型打包**：[BUILD_WITH_MODELS.md](BUILD_WITH_MODELS.md) - 包含模型
- **热更新**：[HOT_UPDATE_GUIDE.md](HOT_UPDATE_GUIDE.md) - 热更新系统

---

## ✅ 快速检查清单

**打包前**：
- [ ] Python 3.8+
- [ ] 依赖已安装（`pip install -r requirements.txt`）
- [ ] PyInstaller已安装（`pip install pyinstaller`）
- [ ] AI模型已下载（可选）

**打包后测试**：
- [ ] exe能启动
- [ ] UI显示正常
- [ ] 功能可用
- [ ] 无报错

**分发前**：
- [ ] 压缩完整
- [ ] 文件名清晰（含版本号）
- [ ] 准备使用说明

---

## 🚀 现在开始

```bash
# 第一次打包？运行这个
python check_package_env.py

# 然后一键打包
build_with_models.bat

# 完成！
```

就这么简单！🎉

---

## 💡 推荐工作流

### 开发阶段
```bash
build.bat  # 快速打包测试
```

### 发布给用户
```bash
build_with_models.bat  # 完整版
```

### 后续更新
```bash
python create_update_package.py 1.0.1  # 热更新包
```

---

**有问题？**
- 查看 [PACKAGE_COMPLETE_GUIDE.md](PACKAGE_COMPLETE_GUIDE.md) 完整指南
- 运行 `python check_package_env.py` 检查环境
- 查看打包脚本中的注释

祝打包顺利！🎊
