# 工具概览 - Tools Overview

## 📦 已实现的工具 (Implemented Tools)

### 1. 🤖 AI对话助手 (AI Chat Assistant)
**状态**: ✅ 已完成  
**功能特性**:
- 支持智谱GLM免费模型
- 流式对话输出
- 多轮对话上下文
- 多模型选择：glm-4-flash, glm-4-plus, glm-4-air, glm-4
- API Key配置管理
- 支持OpenAI（需配置）
- 实时响应显示
- 对话历史管理

**访问方式**:
- 主页 → AI工具 → AI对话助手
- 设置页面配置API Key

**依赖库**:
- zhipuai (智谱AI SDK)
- openai (可选)

---

### 2. 🖼️ 图片格式转换器 (Image Converter Tool)
**状态**: ✅ 已完成  
**功能特性**:
- 批量图片格式转换
- 支持格式: PNG, JPG, BMP, WEBP, TGA, DDS, TIFF
- **AI高清放大**: 集成7种Upscayl/Real-ESRGAN模型
  - RealESRGAN_x4plus (通用 4x)
  - realesr-general-x4v3 (通用v3 4x)
  - RealESRGAN_x4plus_anime_6B (动漫 4x)
  - RealESRGAN_x2plus (通用 2x)
  - Remacri (照片增强 4x)
  - UltraSharp (超锐化 4x)
  - DigitalArt (数字艺术 4x)
- 拖拽上传支持
- 实时进度显示
- 支持2x和4x放大倍率

**访问方式**:
- 主页 → 图片/视频处理 → 图片格式转换器
- 顶部快捷按钮 → "图片转换"

---

### 3. ✂️ 视频剪辑工具 (Video Cutter Tool)
**状态**: ✅ 已完成  
**功能特性**:
- 视频裁剪和剪切
- 实时视频预览
- 时间轴控制
- 支持格式: MP4, AVI, MOV, MKV, FLV, WMV, WEBM
- **AI补帧**: 使用FILM/RIFE算法智能插值
  - 支持24fps, 30fps, 60fps, 120fps目标帧率
  - 深度学习大幅度运动处理
- **AI超分辨率**: 智能放大视频分辨率
  - 支持720p, 1080p, 2K, 4K输出
  - AI增强画质
- 拖拽上传支持
- 可视化播放控制

**访问方式**:
- 主页 → 图片/视频处理 → 视频剪辑工具
- 顶部快捷按钮 → "视频剪辑"

**依赖库**:
- moviepy (视频处理)
- torch (AI模型)
- 内置RIFE插帧模型

---

## 🚧 待实现的工具 (Planned Tools)

### 音频处理 (Audio Processing)

#### 🎵 音频格式转换器 (Audio Converter)
- 多种音频格式互转
- 保持高音质
- 批量处理

#### 🎤 人声分离工具 (Vocal Separator)
- AI智能分离人声和伴奏
- 适用于卡拉OK制作
- 支持多种音频格式

#### 🎼 音调调整器 (Pitch Adjuster)
- 调整音频音高
- 支持变速不变调
- 实时预览

---

### 图片/视频处理 (Image/Video Processing)

#### 💬 字幕生成器 (Subtitle Generator)
- 自动生成字幕
- 多语言识别
- 时间轴同步

#### 🎬 视频合并器 (Video Merger)
- 无缝合并多个视频
- 保持质量
- 支持多种格式

---

### 数据分析 (Data Analysis)

#### 📊 CSV数据分析 (CSV Analyzer)
- 快速分析CSV文件
- 生成可视化报表
- 统计汇总

#### 📝 JSON格式化 (JSON Formatter)
- 美化JSON数据
- 验证格式
- 语法高亮

#### 🧹 数据清洗工具 (Data Cleaner)
- 批量清理数据
- 规范化处理
- 去重和过滤

---

## 🎯 使用方式

### 方式一: 主页工具卡片
1. 启动程序
2. 在主页浏览工具分类
3. 点击对应工具卡片打开

### 方式二: 顶部快捷按钮
1. 使用顶部工具栏快捷按钮
2. 一键打开常用工具

### 方式三: 工具管理页面
1. 点击侧边栏"工具"
2. 在工具管理页面查看所有工具
3. 配置和管理工具

---

## 📚 依赖说明

### 基础依赖
```
PySide6>=6.6.0          # Qt GUI框架
Pillow>=10.0.0          # 图片处理
opencv-python>=4.8.0    # 计算机视觉
numpy>=1.24.0           # 数值计算
zhipuai>=2.0.0          # 智谱AI（AI对话）
```

### AI功能依赖
```
torch>=2.0.0            # 深度学习框架
torchvision>=0.15.0     # 视觉模型
basicsr>=1.4.2          # 超分辨率基础库
realesrgan>=0.3.0       # Real-ESRGAN模型
facexlib>=0.3.0         # 人脸处理
gfpgan>=1.3.8           # 人脸修复
```

### 视频处理依赖
```
moviepy>=1.0.3          # 视频编辑
```

---

## 🚀 快速安装

### 安装所有依赖
```bash
pip install -r requirements.txt
```

### 单独安装视频工具依赖
```bash
pip install moviepy
```

### 下载AI模型
AI模型需要单独下载，请参考:
- `models/README_AI_MODELS.md` - 模型下载指南
- `models/UPSCAYL_MODELS_GUIDE.md` - Upscayl模型详细说明

---

## 🎨 UI特色

- **初音未来主题**: 赛博朋克青绿色配色
- **玻璃态设计**: 半透明磨砂效果
- **可停靠面板**: 灵活的工具窗口管理
- **标签化界面**: 多工具同时打开
- **拖拽支持**: 便捷的文件上传
- **实时预览**: 所见即所得

---

## 📝 更新日志

### v2.1.0 - 2024-12-22
- ✅ 添加AI对话助手（智谱GLM）
- ✅ 支持免费AI对话功能
- ✅ 流式响应体验
- ✅ API Key配置管理
- ✅ 多模型选择支持

### v2.0.0 - 2024
- ✅ 添加图片转换器（含AI放大）
- ✅ 添加视频剪辑工具（含AI补帧/超分）
- ✅ 集成7种Upscayl AI模型
- ✅ 实现工具工厂模式
- ✅ 完善UI样式系统
- ✅ 添加占位页面支持

### v1.0.0 - 2024
- ✅ 初版发布
- ✅ 基础UI框架
- ✅ 侧边栏导航
- ✅ 可停靠面板系统

---

## 🔮 未来计划

1. **音频工具套件**: 完成所有音频处理工具
2. **视频高级编辑**: 添加更多视频特效和滤镜
3. **AI模型扩展**: 集成更多AI模型
4. **插件系统**: 支持第三方插件
5. **云端同步**: 项目和设置云同步

---

## 💡 贡献指南

欢迎贡献新工具！请参考:
1. 在`ui/tools/`目录创建工具类
2. 在`tool_factory.py`注册工具
3. 在`home_page.py`添加工具卡片
4. 更新本文档

---

## 📞 技术支持

- 项目地址: PythonTAEngine/taTools
- 文档: `README.md`, `BUILD_GUIDE.md`
- AI功能: `AI_INTEGRATION_SUMMARY.md`
- 打包指南: `PACKAGE_WITH_MODELS.md`
