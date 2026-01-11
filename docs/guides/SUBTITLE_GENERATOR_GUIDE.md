# 自动字幕生成器使用指南

## 功能介绍

自动字幕生成器使用 OpenAI 的 Whisper 模型，可以为视频自动生成高质量字幕。支持多种语言识别和多种字幕格式导出。

## 主要特性

### 🎯 核心功能
- **自动语音识别**：使用先进的 Whisper AI 模型
- **多语言支持**：支持中文、英文、日语、韩语等100+种语言
- **多格式导出**：SRT、VTT、ASS、TXT、JSON
- **实时预览**：字幕生成后立即预览
- **自动翻译**：可将任何语言翻译为英文

### 📋 支持的字幕格式

| 格式 | 说明 | 用途 |
|------|------|------|
| **SRT** | SubRip格式 | 最通用，几乎所有播放器都支持 |
| **VTT** | WebVTT格式 | 网页视频专用格式 |
| **ASS** | Advanced SSA | 支持高级样式和特效 |
| **TXT** | 纯文本 | 简单的时间戳文本 |
| **JSON** | JSON数据 | 包含完整识别数据，可用于二次开发 |

## 安装依赖

### 1. 安装 Whisper

```bash
pip install openai-whisper
```

或者安装最新版本：

```bash
pip install git+https://github.com/openai/whisper.git
```

### 2. 安装 FFmpeg

Whisper 需要 FFmpeg 来处理音频。

#### Windows:
```bash
# 使用 Chocolatey
choco install ffmpeg

# 或者下载：https://ffmpeg.org/download.html
```

#### macOS:
```bash
brew install ffmpeg
```

#### Linux:
```bash
sudo apt install ffmpeg  # Ubuntu/Debian
sudo yum install ffmpeg  # CentOS/RHEL
```

### 3. 验证安装

```bash
whisper --help
ffmpeg -version
```

## 使用方法

### 步骤 1：选择视频文件
- 拖拽视频文件到界面
- 或点击"浏览文件"按钮选择

支持格式：MP4、AVI、MKV、MOV、FLV、WMV、WEBM

### 步骤 2：配置识别设置

#### 模型大小选择
| 模型 | 大小 | 速度 | 准确度 | 推荐场景 |
|------|------|------|--------|----------|
| **tiny** | 39 MB | ⚡⚡⚡⚡⚡ | ⭐⭐ | 快速测试 |
| **base** | 74 MB | ⚡⚡⚡⚡ | ⭐⭐⭐ | **日常使用（推荐）** |
| **small** | 244 MB | ⚡⚡⚡ | ⭐⭐⭐⭐ | 较高质量需求 |
| **medium** | 769 MB | ⚡⚡ | ⭐⭐⭐⭐⭐ | 专业用途 |
| **large** | 1550 MB | ⚡ | ⭐⭐⭐⭐⭐ | 最高质量需求 |

**建议**：
- 首次使用选择 `base`，平衡速度和准确度
- 对准确度要求高的场合使用 `medium` 或 `large`
- 快速预览使用 `tiny`

#### 语言选择
- **auto（自动检测）**：推荐，让模型自动识别语言
- **指定语言**：如果确定语言，可以提高准确度和速度

#### 高级选项
- **翻译为英文**：将任何语言的字幕翻译成英文
- **单词级时间戳**：更精确的时间戳，但处理速度较慢
- **每行最大字符数**：控制字幕每行的长度（推荐 42）

### 步骤 3：生成字幕
1. 点击"🚀 开始生成字幕"按钮
2. 等待处理完成（进度条显示实时进度）
3. 字幕文件自动保存在视频同目录
4. 字幕内容在预览区域显示

## 处理时间参考

| 视频时长 | 模型 | 预计时间 |
|---------|------|---------|
| 5分钟 | tiny | ~30秒 |
| 5分钟 | base | ~1分钟 |
| 5分钟 | small | ~2分钟 |
| 5分钟 | medium | ~5分钟 |
| 5分钟 | large | ~10分钟 |

*以上时间基于 CPU 处理。如有 NVIDIA GPU，速度可提升 3-5 倍。*

## GPU 加速（可选）

如果有 NVIDIA 显卡，可以安装 CUDA 版本的 PyTorch 来大幅提升速度：

```bash
# 卸载 CPU 版本
pip uninstall torch

# 安装 CUDA 版本（根据你的 CUDA 版本选择）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## 常见问题

### Q1: 提示"缺少依赖"？
**A:** 运行以下命令安装：
```bash
pip install openai-whisper moviepy
```

### Q2: 识别准确度不高？
**A:** 尝试以下方法：
- 使用更大的模型（small/medium/large）
- 指定具体语言而不是自动检测
- 确保视频音频清晰，无过多背景噪音

### Q3: 处理速度很慢？
**A:** 
- 使用较小的模型（tiny/base）
- 安装 GPU 版本的 PyTorch
- 关闭"单词级时间戳"选项

### Q4: FFmpeg 错误？
**A:** 确保已正确安装 FFmpeg 并添加到系统 PATH：
```bash
ffmpeg -version
```

### Q5: 字幕时间戳不准？
**A:**
- 启用"单词级时间戳"选项
- 使用更大的模型
- 确保视频音频同步正常

### Q6: 支持哪些语言？
**A:** Whisper 支持 99 种语言，包括：
- 中文（普通话、粤语）
- 英语、日语、韩语
- 法语、德语、西班牙语
- 俄语、阿拉伯语、印地语
- 等等...

完整列表：https://github.com/openai/whisper#available-models-and-languages

## 使用技巧

### 💡 提高准确度
1. **选择合适的模型**：准确度要求高时使用 medium/large
2. **指定语言**：如果确定语言，不要用 auto
3. **清晰音频**：使用音质好的视频源
4. **适当分段**：超长视频可先剪辑分段处理

### 💡 提高速度
1. **使用 GPU**：安装 CUDA 版本 PyTorch
2. **选择小模型**：base 模型通常足够
3. **关闭词级时间戳**：除非需要极高精度

### 💡 字幕格式选择
- **通用播放器**：选择 SRT
- **网页播放**：选择 VTT
- **需要样式**：选择 ASS
- **二次编辑**：选择 JSON

## 输出示例

### SRT 格式
```
1
00:00:00,000 --> 00:00:03,500
欢迎来到自动字幕生成器

2
00:00:03,500 --> 00:00:07,200
我们使用OpenAI的Whisper模型
```

### VTT 格式
```
WEBVTT

00:00:00.000 --> 00:00:03.500
欢迎来到自动字幕生成器

00:00:03.500 --> 00:00:07.200
我们使用OpenAI的Whisper模型
```

## 更新日志

### v1.0.0 (2026-01-05)
- ✨ 首次发布
- ✅ 支持 Whisper 所有模型
- ✅ 多语言识别
- ✅ 5种字幕格式导出
- ✅ 实时预览
- ✅ 翻译功能

## 相关链接

- [OpenAI Whisper GitHub](https://github.com/openai/whisper)
- [Whisper 论文](https://arxiv.org/abs/2212.04356)
- [FFmpeg 官网](https://ffmpeg.org/)
- [SRT 格式说明](https://en.wikipedia.org/wiki/SubRip)

## 技术支持

如有问题或建议，请提交 Issue 或联系开发团队。
