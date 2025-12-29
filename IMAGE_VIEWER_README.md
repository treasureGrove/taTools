# 📷 图片批量预览器 - 新增工具说明

## 🎉 新功能亮点

已成功添加**图片批量预览器**到 PythonTAEngine 工具集！

### 主要特性

✨ **多格式支持**: 支持 20+ 种图片格式
- 常见: PNG, JPG, BMP, GIF, WebP
- 专业: TGA, TIFF
- HDR: HDR, EXR, PIC, PFM
- 其他: ICO, DDS, PPM 等

🌐 **网络路径**: 支持本地和网络文件夹 (\\\\server\\share)

⚡ **异步加载**: 多线程加载，界面永不卡顿

🖼️ **智能预览**: 缩略图网格 + 大图预览

## 快速开始

### 1. 生成测试图片
```bash
python create_test_images.py
```

### 2. 运行测试
```bash
# 独立测试
python test_image_viewer.py

# 或在主程序中
python main.py
```

### 3. 使用预览器
1. 在主界面选择 "图片/视频工具" → "📷 图片批量预览器"
2. 浏览或输入文件夹路径
3. 点击"加载图片"
4. 点击缩略图查看大图

## 文档

- **快速开始**: [IMAGE_VIEWER_QUICKSTART.md](IMAGE_VIEWER_QUICKSTART.md)
- **完整指南**: [IMAGE_VIEWER_GUIDE.md](IMAGE_VIEWER_GUIDE.md)
- **项目总结**: [IMAGE_VIEWER_SUMMARY.md](IMAGE_VIEWER_SUMMARY.md)

## 依赖安装

```bash
# 基础 (必需)
pip install PySide6

# 推荐 (增强格式支持)
pip install Pillow opencv-python

# 可选 (更多格式)
pip install imageio
```

## 文件清单

新增文件:
```
taTools/
├── ui/tools/
│   └── image_viewer.py              # ⭐ 主实现 (950+ 行)
├── IMAGE_VIEWER_GUIDE.md            # 📖 完整指南
├── IMAGE_VIEWER_QUICKSTART.md       # 🚀 快速开始
├── IMAGE_VIEWER_SUMMARY.md          # 📋 项目总结
├── test_image_viewer.py             # 🧪 测试脚本
└── create_test_images.py            # 🎨 测试图片生成

修改文件:
├── ui/tools/tool_factory.py         # 注册新工具
└── ui/pages/home_page.py            # 添加到工具列表
```

## 使用场景

### 游戏开发
批量预览 TGA 纹理贴图

### 影视后期  
预览 HDR/EXR 渲染序列

### 摄影工作流
快速浏览相机照片

## 下一步

1. 运行 `python create_test_images.py` 创建测试图片
2. 运行 `python test_image_viewer.py` 测试功能
3. 查看 [IMAGE_VIEWER_QUICKSTART.md](IMAGE_VIEWER_QUICKSTART.md) 了解详细用法
4. 在实际项目中使用并提供反馈

---

**开发状态**: ✅ 完成
**版本**: v1.0.0
**日期**: 2024-12-22
