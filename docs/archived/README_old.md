# TATool Miku UI - 初音未来工具库

<div align="center">

🎵 **功能强大的多媒体处理工具集** 🎵

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-6.6+-green.svg)](https://doc.qt.io/qtforpython/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[功能特性](#功能特性) • [快速开始](#快速开始) • [打包发布](#打包发布) • [使用文档](#使用文档)

</div>

## 功能特性

### 🎨 图片处理
- **图片格式转换** - 支持 PNG、JPG、WEBP、BMP 等多种格式互转
  - ✨ 优化的 WebP 压缩算法
  - 🎯 智能颜色模式转换（RGBA、CMYK、P模式等）
  - 📏 批量转换和文件夹递归处理
  - 🔄 三种处理模式：独立输出、直接覆盖、增量更新
  
- **图片批量预览** - 高性能的图片浏览器
  - 📷 虚拟滚动技术，支持海量图片
  - 🎨 实时通道查看（RGB、RGBA、灰度）
  - ⚡ 快速加载和流畅缩放

### 🎬 视频处理
- **视频剪辑工具** - 精准的视频编辑
  - ✂️ 时间轴精确剪辑
  - 🎯 实时预览和播放
  - 📊 支持多种编码格式
  
- **自动字幕生成** - AI 驱动的语音识别
  - 🤖 基于 OpenAI Whisper 模型
  - 🌍 支持 100+ 种语言识别
  - 📝 5种字幕格式导出（SRT、VTT、ASS、TXT、JSON）
  - 🔄 自动翻译功能
  - ⚙️ 5种精度模型可选（tiny ~ large）

### 💬 AI 功能
- **AI 对话助手** - 智能对话系统
  - 💡 支持多个 AI 平台（OpenAI、智谱AI等）
  - 💾 对话历史保存和管理
  - ⚙️ 灵活的模型配置

### 🎯 其他功能
- **现代化 UI** - 美观的用户界面
  - 🎨 初音未来主题设计
  - 🌓 支持深色模式
  - 📱 响应式布局

## 快速开始

### 开发环境设置

```bash
# 1. 克隆仓库
git clone <repository-url>
cd taTools

# 2. 创建虚拟环境
python -m venv .venv

# 3. 激活虚拟环境
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

# 4. 安装依赖
pip install -r requirements.txt

# 5. 运行程序
python main.py
```

### 字幕生成器额外依赖

```bash
# 安装 Whisper
pip install openai-whisper

# 安装 FFmpeg (Windows)
choco install ffmpeg

# 或运行一键安装脚本
install_subtitle_deps.bat
```

详细指南：[SUBTITLE_GENERATOR_GUIDE.md](SUBTITLE_GENERATOR_GUIDE.md)

## 打包发布

### 一键打包（推荐）

```bash
# 交互式打包工具
package.bat
```

功能：
- ✅ 自动设置环境
- ✅ 选择打包版本（精简版/完整版）
- ✅ 自动清理和构建
- ✅ 测试运行
- ✅ 压缩发布包

### 传统打包

```bash
# 使用完整功能的打包脚本
build.bat
```

### 手动打包

```bash
# 清理旧构建
rd /s /q build dist

# 执行打包
pyinstaller build_exe.spec --clean
```

打包详细指南：[PACKAGE_GUIDE.md](PACKAGE_GUIDE.md)

### 打包版本对比

| 版本 | 大小 | 包含内容 | 适用场景 |
|------|------|----------|----------|
| **精简版** | 300-400MB | 所有功能（不含AI图片增强模型） | 首次发布、测试 |
| **完整版** | 500-700MB | 所有功能 + AI模型 | 正式发布、离线使用 |

## 使用文档

### 📚 完整文档

- [功能总览](TOOLS_OVERVIEW.md) - 所有工具功能介绍
- [快速入门](QUICK_START_GUIDE.md) - 新手入门指南
- [打包指南](PACKAGE_GUIDE.md) - 详细打包说明
- [构建指南](BUILD_GUIDE.md) - 开发构建指南

### 🎯 功能专项文档

- [图片转换器](IMAGE_VIEWER_GUIDE.md) - 图片转换详细说明
- [图片查看器](IMAGE_VIEWER_README.md) - 图片预览器使用
- [自动字幕](SUBTITLE_GENERATOR_GUIDE.md) - 字幕生成完整教程
- [AI对话](AI_CHAT_GUIDE.md) - AI对话配置说明
- [通道过滤](CHANNEL_FILTER_GUIDE.py) - 图片通道处理

### 🔧 技术文档

- [虚拟滚动](VIRTUAL_SCROLL_EXPLAINED.py) - 虚拟滚动技术说明
- [AI集成](AI_INTEGRATION_COMPLETE.md) - AI功能集成说明

## 项目结构

```
taTools/
├── main.py                 # 程序入口
├── requirements.txt        # 项目依赖
├── build_exe.spec         # PyInstaller 配置
├── package.bat            # 一键打包脚本
├── build.bat              # 完整打包脚本
│
├── ui/                    # UI 组件
│   ├── main_window.py    # 主窗口
│   ├── pages/            # 页面
│   │   ├── home_page.py
│   │   ├── tools_page.py
│   │   └── settings_page.py
│   ├── tools/            # 工具实现
│   │   ├── image_converter.py
│   │   ├── image_viewer.py
│   │   ├── video_cutter.py
│   │   ├── subtitle_generator.py
│   │   └── ai_chat.py
│   └── widgets/          # 自定义组件
│
├── utils/                # 工具库
│   ├── image_convert_lib.py
│   ├── ai_upscaler.py
│   └── style_loader.py
│
├── resources/            # 资源文件
│   ├── qss/             # 样式表
│   └── images/          # 图片资源
│
├── models/              # AI 模型
│   └── README_AI_MODELS.md
│
├── config/              # 配置文件
│   └── ai_config.json
│
└── test_*.py           # 测试脚本
```

## 依赖项

### 核心依赖
- PySide6 >= 6.6.0 - Qt 图形界面
- Pillow >= 10.0.0 - 图片处理
- opencv-python >= 4.8.0 - 计算机视觉

### AI 功能
- torch >= 2.0.0 - 深度学习框架
- openai-whisper - 语音识别
- realesrgan - 图片超分辨率

### 视频处理
- moviepy >= 1.0.3 - 视频编辑

### AI 对话
- zhipuai >= 2.0.0 - 智谱AI
- openai >= 1.0.0 - OpenAI

完整依赖列表见 [requirements.txt](requirements.txt)

## 常见问题

### Q: 打包后程序无法启动？
**A:** 
1. 检查是否缺少 Visual C++ 运行库
2. 临时设置 `console=True` 查看错误信息
3. 查看 [PACKAGE_GUIDE.md](PACKAGE_GUIDE.md) 的常见问题章节

### Q: 字幕生成功能无法使用？
**A:** 
1. 安装 openai-whisper: `pip install openai-whisper`
2. 安装 FFmpeg 并添加到系统 PATH
3. 查看 [SUBTITLE_GENERATOR_GUIDE.md](SUBTITLE_GENERATOR_GUIDE.md)

### Q: 图片转换失败？
**A:** 
1. 运行 `test_conversion_issues.py` 诊断问题
2. 查看详细错误信息
3. 确保图片文件未损坏

### Q: AI 功能无法使用？
**A:** 
1. 检查 API 密钥配置
2. 查看 config/ai_config.json
3. 参考 [AI_CHAT_GUIDE.md](AI_CHAT_GUIDE.md)

## 开发路线图

### ✅ 已完成
- [x] 图片格式转换器
- [x] 图片批量预览器
- [x] 视频剪辑工具
- [x] 自动字幕生成器
- [x] AI 对话助手
- [x] 优化的 WebP 压缩
- [x] 智能颜色模式转换

### 🚧 进行中
- [ ] 音频格式转换器
- [ ] 人声分离工具
- [ ] 视频合并器

### 📋 计划中
- [ ] 数据分析工具
- [ ] 更多 AI 功能
- [ ] 批量处理优化

## 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 致谢

- [OpenAI Whisper](https://github.com/openai/whisper) - 语音识别
- [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) - 图片超分辨率
- [PySide6](https://doc.qt.io/qtforpython/) - Qt 绑定
- [MoviePy](https://github.com/Zulko/moviepy) - 视频处理

---

<div align="center">

**Made with ❤️ by TATool Team**

⭐ 如果这个项目对你有帮助，请给个 Star！

</div>

