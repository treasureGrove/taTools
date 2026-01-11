# 🎨 全新现代化UI - 使用指南

## ✨ 新特性

### 1. **全新现代化界面**
- 清爽简洁的Sakura粉色主题
- 无边框窗口设计
- 流畅的动画效果

### 2. **智能侧边栏**
- ☰ 点击折叠按钮可展开/收起
- 展开时显示完整工具名称
- 收起时仅显示图标
- 悬浮效果和选中高亮

### 3. **标签页工具管理**
- 多工具同时打开
- 标签页可拖拽排序
- 点击 × 关闭工具
- 类似浏览器的使用体验

### 4. **动画效果**
- 按钮悬浮放大
- 侧边栏展开/收起动画
- 平滑的颜色过渡
- 页面切换动画（开发中）

### 5. **AI图标支持** 🤖
现在支持使用AI生成的图标！

## 🎯 使用方法

### 基本操作
1. **打开工具**：点击左侧边栏的工具按钮
2. **切换工具**：点击顶部标签页
3. **关闭工具**：点击标签页的 × 按钮
4. **折叠侧边栏**：点击 ☰ 按钮节省空间

### 自定义AI图标

#### 方法一：直接替换图标文件
```python
# 1. 生成你的图标（推荐使用AI工具）
# 建议尺寸：64x64 或 128x128 PNG格式

# 2. 将图标文件放到这个目录：
# taTools/resources/icons/

# 3. 文件命名规则：
image_convert.png     # 图片转换器
image_view.png        # 图片查看器
video_cut.png         # 视频剪辑
subtitle.png          # 字幕生成
ai_chat.png          # AI对话
frame_interpolation.png  # 帧插值
settings.png         # 设置
```

#### 方法二：使用Python代码设置
```python
from utils.icon_manager import icon_manager

# 设置自定义图标
icon_manager.set_custom_icon(
    tool_id="image_converter",
    icon_path="path/to/your/ai_generated_icon.png"
)

# 重新加载UI即可看到新图标
```

#### 方法三：批量导入AI图标
```python
from pathlib import Path
from utils.icon_manager import icon_manager

# 假设你用AI生成了一批图标
ai_icons_folder = Path("path/to/ai/generated/icons")

icon_mapping = {
    "tool_image_convert.png": "image_converter",
    "tool_video_cut.png": "video_cutter",
    # ... 更多映射
}

for filename, tool_id in icon_mapping.items():
    icon_path = ai_icons_folder / filename
    if icon_path.exists():
        icon_manager.set_custom_icon(tool_id, str(icon_path))
        print(f"✅ 已设置 {tool_id} 的图标")
```

## 🎨 推荐的AI图标生成工具

### 在线工具
- **Midjourney** - 高质量插画风格
- **DALL-E 3** - 精准的图标设计
- **Stable Diffusion** - 开源可控
- **IconifyAI** - 专门生成图标

### 提示词参考
```
设计一个现代化的图标，Sakura樱花粉色主题，
简洁扁平风格，64x64像素，PNG透明背景，
用于[工具功能描述]
```

例如：
```
# 图片转换器图标
"Modern icon, sakura pink theme, flat design, 
image conversion tool, arrows and image symbols, 
64x64px, transparent background, clean minimalist style"

# 视频剪辑图标  
"Modern icon, sakura pink theme, flat design,
video editing scissors and film strip, 
64x64px, transparent background, professional look"
```

## 🎨 主题切换

目前支持3种主题：

```python
from utils.style_loader import StyleLoader

# 现代化Sakura主题（默认）
StyleLoader.switch_theme(window, "modern")

# 经典Sakura主题
StyleLoader.switch_theme(window, "sakura")

# 初音未来赛博朋克主题
StyleLoader.switch_theme(window, "miku")
```

## 📐 UI布局说明

```
┌────────────────────────────────────┐
│  [顶部栏] Tool Library   □ □ ×    │  50px
├────┬───────────────────────────────┤
│ ☰  │                               │
│ □  │   [标签页1] [标签页2] [×]    │
│ ▣  │   ┌─────────────────────┐    │
│ ▶  │   │                     │    │
│ ◆  │   │   工具内容区域      │    │
│ ●  │   │                     │    │
│ ◇  │   │                     │    │
│    │   │                     │    │
│ ⚙  │   └─────────────────────┘    │
└────┴───────────────────────────────┘
 60px          工作区
(可展开至200px)
```

## 🚀 启动新UI

```bash
# 直接运行即可使用新UI
python main.py
```

新UI会自动加载 `modern` 主题。

## 🔧 开发者信息

### 核心文件
- `ui/modern_main_window.py` - 主窗口类
- `resources/qss/modern_sakura.qss` - 样式表
- `utils/icon_manager.py` - 图标管理
- `utils/style_loader.py` - 主题加载

### 自定义扩展
你可以轻松添加新的动画效果：

```python
# 在 AnimatedButton 中添加更多动画
class AnimatedButton(QPushButton):
    def add_glow_effect(self):
        # 添加发光效果动画
        self.glow_animation = QPropertyAnimation(self, b"glow_intensity")
        self.glow_animation.setDuration(300)
        # ... 更多代码
```

## 🐛 已知问题
无

## 📝 更新日志

### v2.0.0 - 现代化UI (2026-01-08)
- ✅ 全新现代化界面设计
- ✅ 可折叠侧边栏带动画
- ✅ 标签页工具管理系统
- ✅ 动画按钮效果
- ✅ AI图标支持
- ✅ 无边框窗口
- ✅ 优化的Sakura主题配色

---

**享受全新的UI体验！** 🎉
