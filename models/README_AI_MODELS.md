# AI模型下载指南

## Real-ESRGAN 模型

本工具使用 Real-ESRGAN 进行AI图像放大，类似于 Upscayl 的效果。

### 模型下载

访问 Real-ESRGAN 官方发布页面：
**https://github.com/xinntao/Real-ESRGAN/releases**

### 推荐模型

#### 1. RealESRGAN_x4plus.pth (推荐)
- **用途**: 通用图像4倍放大
- **大小**: 约67MB
- **适用**: 照片、截图、普通图像
- **下载**: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth

#### 2. RealESRGAN_x4plus_anime_6B.pth
- **用途**: 动漫插画4倍放大
- **大小**: 约17MB  
- **适用**: 动漫、漫画、插画
- **下载**: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth

#### 3. RealESRGAN_x2plus.pth
- **用途**: 通用图像2倍放大
- **大小**: 约67MB
- **适用**: 轻度放大需求
- **下载**: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth

### 安装步骤

1. **下载模型文件**
   - 点击上方链接下载所需的 `.pth` 文件
   - 或访问 Releases 页面手动下载

2. **放置模型文件**
   ```
   taTools/
   └── models/
       ├── RealESRGAN_x4plus.pth
       ├── RealESRGAN_x4plus_anime_6B.pth
       └── RealESRGAN_x2plus.pth
   ```

3. **验证安装**
   - 启动程序
   - 在图片转换工具中启用"高清放大"
   - 选择对应的AI模型
   - 如果模型正确放置，即可正常使用

### 依赖安装

```bash
# 进入项目目录
cd taTools

# 激活虚拟环境
.venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 使用说明

1. **打开图片转换工具**
2. **添加要处理的图片**
3. **启用高清放大选项**
4. **选择AI模型**:
   - 普通照片 → RealESRGAN_x4plus
   - 动漫插画 → RealESRGAN_x4plus_anime_6B  
   - 轻度放大 → RealESRGAN_x2plus
   - 无GPU/快速 → Lightweight
5. **开始转换**

### 性能建议

- **有NVIDIA显卡**: 自动使用GPU加速，速度快
- **无GPU**: 使用CPU处理，速度较慢但效果相同
- **显存不足**: 选择Lightweight轻量级模型
- **首次使用**: 模型加载需要时间，请耐心等待

### 常见问题

**Q: 提示找不到模型文件？**
A: 检查模型文件是否放在 `taTools/models/` 目录下，文件名是否正确

**Q: 处理速度很慢？**
A: AI放大需要大量计算，如果没有GPU会较慢。可以选择轻量级模型或传统算法

**Q: 显存不足报错？**
A: 尝试以下方案：
   - 使用更小的图片
   - 选择 x2 而非 x4 模型
   - 使用轻量级模型
   - 关闭其他占用显存的程序

**Q: 和 Upscayl 效果一样吗？**
A: 是的！本工具使用相同的 Real-ESRGAN 模型，效果完全一致

### 模型对比

| 模型 | 放大倍数 | 大小 | 速度 | 质量 | 适用场景 |
|------|---------|------|------|------|---------|
| RealESRGAN_x4plus | 4x | 67MB | 中 | 高 | 通用图像 |
| RealESRGAN_x4plus_anime_6B | 4x | 17MB | 快 | 高 | 动漫插画 |
| RealESRGAN_x2plus | 2x | 67MB | 快 | 高 | 轻度放大 |
| Lightweight | 2-4x | 小 | 很快 | 中 | 快速处理 |
| 传统算法 (Lanczos) | 任意 | 无 | 极快 | 低 | 简单放大 |

### 技术支持

- Real-ESRGAN 官方: https://github.com/xinntao/Real-ESRGAN
- 问题反馈: 在项目 Issues 中提交

---

**提示**: 首次使用 AI 模型时，程序会自动加载模型到内存，可能需要等待几秒钟。后续使用会更快。
