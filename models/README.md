# AI 模型说明

本项目使用的所有 AI 模型都统一存放在 `models/` 目录下。

## 目录结构

```
models/
├── whisper/              # 语音识别模型（Whisper）
│   ├── base.pt          # ✓ 已下载 (142 MB) - 推荐
│   ├── tiny.pt          # 最快模式
│   ├── small.pt         # 更准确
│   └── medium.pt        # 很准确
│
├── realesrgan/          # 图片超分辨率模型
│   ├── RealESRGAN_x4plus.pth              # ✓ 已下载 (64 MB) - 通用4x
│   ├── RealESRGAN_x4plus_anime_6B.pth     # ✓ 已下载 (17 MB) - 动漫4x
│   ├── RealESRGAN_x2plus.pth              # 通用2x
│   └── realesr-general-x4v3.pth           # 改进版v3
│
└── rife/                # 视频插帧模型
    └── rife-v4.6.pth    # RIFE 插帧模型
```

## 已下载模型

当前已下载的模型：
- ✅ **Whisper base** (142 MB) - 字幕生成，平衡速度和准确度
- ✅ **RealESRGAN_x4plus** (64 MB) - 图片4倍超分辨率
- ✅ **RealESRGAN_x4plus_anime_6B** (17 MB) - 动漫图片4倍超分

总大小：约 223 MB

## 模型用途

### 1. Whisper 模型（语音识别）
- **功能**：视频字幕自动生成
- **工具**：AI 字幕生成器
- **已下载**：base 模型
- **支持语言**：99+ 种语言，包括中文、英文、日语等

### 2. Real-ESRGAN 模型（图片超分辨率）
- **功能**：AI 图片放大增强
- **工具**：图片转换工具（待集成）
- **已下载**：通用模型 + 动漫模型
- **放大倍数**：2x, 4x

### 3. RIFE 模型（视频插帧）
- **功能**：视频帧率提升、补帧
- **工具**：视频处理工具（待集成）
- **状态**：待下载

## 下载更多模型

### 方法 1：使用下载脚本（推荐）
```bash
# Windows
download_ai_models.bat

# 选择：
#   1. 下载必需模型（约200MB）
#   2. 下载所有模型（约2GB+）
#   3. 列出所有可用模型
```

### 方法 2：使用 Python 命令
```bash
# 列出所有模型
python utils/ai_model_manager.py list

# 下载必需模型
python utils/ai_model_manager.py download-essential

# 下载指定模型
python utils/ai_model_manager.py download whisper small
python utils/ai_model_manager.py download realesrgan RealESRGAN_x2plus
```

## 模型选择建议

### Whisper 模型选择
- **tiny** (39 MB) - 速度最快，准确度较低，适合快速预览
- **base** (142 MB) - ✅ **推荐**，速度和准确度平衡
- **small** (466 MB) - 更准确，速度稍慢
- **medium** (1.5 GB) - 非常准确，速度较慢
- **large** (2.9 GB) - 最准确，速度很慢

### Real-ESRGAN 模型选择
- **RealESRGAN_x4plus** (64 MB) - ✅ **推荐**，适合大多数照片和图像
- **RealESRGAN_x4plus_anime_6B** (17 MB) - 专为动漫、漫画设计
- **RealESRGAN_x2plus** (64 MB) - 2倍放大，速度快
- **realesr-general-x4v3** (64 MB) - 改进版，细节更好

## 打包说明

在打包应用时，`models/` 目录会被完整包含：
- 开发环境：直接读取 `models/` 目录
- 打包后：模型文件打包到 `.exe` 中
- 用户体验：**无需下载，开箱即用**

## 磁盘空间

- **最小配置**（仅必需模型）：~223 MB
- **推荐配置**（常用模型）：~500 MB
- **完整配置**（所有模型）：~5 GB

## 更新模型

模型文件会持续更新，可以通过以下方式获取最新版本：
1. 运行 `download_ai_models.bat` 重新下载
2. 访问官方网站手动下载：
   - Whisper: https://github.com/openai/whisper
   - Real-ESRGAN: https://github.com/xinntao/Real-ESRGAN
   - RIFE: https://github.com/hzwer/Practical-RIFE

## 故障排除

### 模型加载失败
1. 检查模型文件是否存在
2. 检查文件大小是否正确
3. 重新下载模型

### 下载失败
1. 检查网络连接
2. 尝试使用代理
3. 手动从官网下载后放入对应目录

### 内存不足
- 使用更小的模型（如 Whisper tiny）
- 关闭其他占用内存的程序
- 升级硬件配置
