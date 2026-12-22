# 🎨 TATool - Miku Creative Toolbox

功能强大的多媒体处理工具箱 - AI增强 | 视频编辑 | 字幕生成

---

## 🚀 快速开始

### 运行程序
```bash
python main.py
```

### 打包exe
```bash
# 完整版（含AI模型，推荐）⭐
build_scripts\build_with_all_models.bat

# 快速版（测试用）
build_scripts\build_super_easy.bat
```

---

## 📁 项目结构

```
taTools/
├── main.py                 # 主程序
├── ui/                     # 界面
├── utils/                  # 工具
├── resources/              # 资源
├── models/                 # AI模型
├── config/                 # 配置
├── build_scripts/          # 打包脚本⭐
└── docs/                   # 文档
    ├── guides/            # 使用指南
    └── archived/          # 旧文档
```

---

## ✨ 功能

- 🖼️ **AI图像增强** - RealESRGAN超分辨率
- 🎬 **视频编辑** - 剪切/合并/转换
- 📝 **字幕生成** - Whisper语音识别
- 🎨 **图像浏览** - 高性能查看器
- 🔄 **热更新** - 在线自动更新
- 🔍 **uasset 信息查看器** - 使用 `taTools` 的小工具读取 `.uasset` 文件的基本信息（版本线索、文件大小、路径等）。
    使用示例：
    ```bash
    python -m taTools.scripts.uasset_info_cli path/to/file.uasset
    python -m taTools.scripts.uasset_info_cli path/to/folder_with_uassets
    ```

---

## 📦 打包分发

### 完整版（含所有AI模型）
```bash
build_scripts\build_with_all_models.bat
```
**大小**: 约500-800MB  
**用户体验**: 开箱即用

### 精简版（不含模型）
```bash
build_scripts\build_super_easy.bat
```
**大小**: 约300MB  
**用户体验**: 首次需下载模型

详细指南: [打包exe简明指南](docs/guides/打包exe简明指南.md)

---

## 📚 文档导航

### 新手入门
- [打包exe简明指南](docs/guides/打包exe简明指南.md) ⭐
- [热更新快速开始](docs/guides/HOT_UPDATE_QUICKSTART.md) ⭐
- [打包流程图](docs/guides/打包流程图.md)

### 完整指南
- [打包完整指南](docs/guides/PACKAGE_COMPLETE_GUIDE.md)
- [热更新完整指南](docs/guides/HOT_UPDATE_GUIDE.md)
- [带模型打包指南](docs/guides/带模型打包指南.md)

更多文档: [docs/guides/](docs/guides/)

---

## 🔧 常用命令

```bash
# 开发
python main.py                              # 运行
python build_scripts\check_package_env.py   # 检查环境

# 打包
build_scripts\build_with_all_models.bat     # 完整打包
build_scripts\build_super_easy.bat          # 快速打包

# 更新
python build_scripts\create_update_package.py 1.0.1  # 创建更新包
python test_hot_update.py                   # 测试更新

# 测试
python test_ai_models.py                    # 测试AI模型
```

---

## ⚙️ 配置

### AI模型位置
- Whisper: `models/whisper/base.pt`
- RealESRGAN: `models/realesrgan/*.pth`

### 修改版本号
编辑 `build_scripts/build_exe.spec`:
```python
APP_VERSION = '1.0.0'
```

---

## 💻 系统要求

**运行**: Windows 10/11, 4GB RAM, 2GB 磁盘  
**开发**: Python 3.8+, PySide6, PyTorch(可选)

---

## 📄 许可证

[MIT + NO CLAUDE (MITNC-1.0)](LICENSE)

---

**享受使用！** 🎉

