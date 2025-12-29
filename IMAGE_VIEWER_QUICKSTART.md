# 图片批量预览器快速开始

## 快速测试

### 方法1: 独立运行测试
```bash
cd taTools
python test_image_viewer.py
```

### 方法2: 在主程序中使用
```bash
python main.py
```
然后在主界面选择 "图片/视频工具" → "📷 图片批量预览器"

## 最简使用示例

### 1. 准备测试图片
创建一个测试文件夹，放入各种格式的图片：
```
test_images/
├── photo.jpg
├── texture.tga
├── render.hdr
└── output.exr
```

### 2. 加载文件夹
- 点击"📁 浏览"选择 `test_images` 文件夹
- 或直接输入路径：`E:\test_images`
- 点击"🔄 加载图片"

### 3. 浏览图片
- 等待缩略图加载完成（显示进度条）
- 点击任意缩略图查看大图
- 右侧显示详细信息

## 网络路径示例

### Windows 网络共享
```
\\192.168.1.100\photos
\\server\shared\textures
```

### Linux/Mac Samba 挂载
```
/mnt/network/images
/Volumes/share/photos
```

## 常见使用场景

### 场景1: 游戏开发预览 TGA 纹理
```python
# 1. 输入路径
E:\GameProject\Assets\Textures

# 2. 选择格式过滤
专业格式 (TGA/TIFF)

# 3. 勾选"包含子文件夹"

# 4. 加载并浏览
```

### 场景2: 影视预览 HDR/EXR 渲染
```python
# 1. 输入网络渲染服务器路径
\\render-server\output\scene01

# 2. 选择格式过滤
HDR格式 (HDR/EXR)

# 3. 设置较大的缩略图
300 px

# 4. 加载 (HDR图像会自动色调映射)
```

### 场景3: 摄影师预览照片
```python
# 1. 输入相机存储卡路径
D:\DCIM\100NIKON

# 2. 选择格式
常见格式 (PNG/JPG/BMP)

# 3. 不勾选子文件夹（按日期分组）

# 4. 快速浏览当天拍摄
```

## 性能提示

### 处理大量图片
- **少量图片** (< 100): 使用默认设置 200px
- **中等数量** (100-500): 缩小缩略图 150px
- **大量图片** (> 500): 使用 100px 缩略图

### 网络路径优化
- 确保良好的网络连接
- 先测试小批量 (10-20 张)
- 避免同时打开多个网络位置

### HDR/EXR 图片
- 这些文件通常很大 (10-100MB)
- 加载时间较长，请耐心等待
- 建议先过滤格式再加载

## 键盘快捷键 (未来支持)

当前版本使用鼠标操作，未来版本将支持：
- `←` `→`: 切换图片
- `Space`: 幻灯片播放
- `F11`: 全屏预览
- `Ctrl+C`: 复制路径

## 故障排除

### 问题1: 没有缩略图显示
**原因**: 未安装 Pillow
**解决**: 
```bash
pip install Pillow
```

### 问题2: HDR/EXR 加载失败
**原因**: 未安装 OpenCV
**解决**: 
```bash
pip install opencv-python
```

### 问题3: 网络路径无法访问
**原因**: 权限或网络连接问题
**解决**: 
- 检查网络连接
- 确认有访问权限
- Windows: 可能需要映射网络驱动器

### 问题4: 图片很模糊
**原因**: 缩略图太小
**解决**: 
- 增大缩略图尺寸 (200-300px)
- 点击查看完整大图

### 问题5: 加载很慢
**原因**: 图片数量太多或文件太大
**解决**: 
- 使用格式过滤减少加载数量
- 不勾选"包含子文件夹"
- 缩小缩略图尺寸加快生成

## 开发者快速集成

如果要在自己的项目中使用：

```python
from PySide6.QtWidgets import QApplication
from ui.tools.image_viewer import ImageViewerTool

app = QApplication([])

# 创建预览器
viewer = ImageViewerTool()
viewer.show()

# 可选：程序化加载文件夹
viewer.folder_input.setText("E:/my_images")
viewer.load_images()

app.exec()
```

## 下一步

查看完整文档了解高级功能：
- [IMAGE_VIEWER_GUIDE.md](IMAGE_VIEWER_GUIDE.md) - 完整使用指南
- [ui/tools/image_viewer.py](ui/tools/image_viewer.py) - 源代码
