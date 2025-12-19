# 💎 初音未来工具库 - Hatsune Miku Tool Library

<div align="center">
  
  ![Version](https://img.shields.io/badge/version-1.0.0-00D9D9?style=for-the-badge)
  ![Python](https://img.shields.io/badge/Python-3.8+-00F0FF?style=for-the-badge&logo=python)
  ![PySide6](https://img.shields.io/badge/PySide6-6.6+-39C5BB?style=for-the-badge)
  ![License](https://img.shields.io/badge/License-MIT-00CED1?style=for-the-badge)

  **🎵 一个基于 PySide6 的可扩展工具库框架 🎵**
  
  *采用初音未来主题 · 玻璃态赛博朋克风格*

</div>

---

## ✨ 特性

- 🎨 **初音未来主题** - 赛博朋克青绿色配色方案
- 💎 **玻璃态设计** - 现代化的UI设计语言
- 🔧 **可扩展架构** - 轻松添加新工具
- 📦 **模块化组织** - 清晰的代码结构
- ⚡ **高性能** - 基于Qt框架，流畅运行

## 📁 项目结构

```
PythonTAEngine/
├── main.py                 # 应用入口
├── requirements.txt        # 依赖列表
├── README.md              # 项目说明
├── resources/             # 资源文件
│   ├── images/           # 图片资源
│   │   ├── miku_banner.svg
│   │   └── miku_avatar.svg
│   └── qss/              # 样式表
│       ├── main.qss      # 主样式
│       ├── buttons.qss   # 按钮样式
│       └── sliders.qss   # 滑块样式
├── ui/                    # UI组件
│   ├── main_window.py    # 主窗口
│   ├── pages/            # 页面
│   │   ├── home_page.py        # 工具库主页
│   │   ├── tools_page.py       # 工具管理
│   │   ├── project_page.py     # 项目管理
│   │   └── settings_page.py    # 设置
│   └── widgets/          # 自定义组件
│       ├── sidebar.py          # 侧边栏
│       ├── tool_card.py        # 工具卡片
│       ├── custom_button.py    # 自定义按钮
│       └── custom_slider.py    # 自定义滑块
└── utils/                 # 工具模块
    └── style_loader.py   # 样式加载器
```

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

```bash
python main.py
```

## 🔧 内置工具

### 音频处理
- 🎵 **音频格式转换器** - 支持多种音频格式互转
- 🎤 **人声分离工具** - AI智能分离人声和伴奏
- 🎼 **音调调整器** - 调整音频音高和速度

### 视频处理
- ✂️ **视频剪辑工具** - 快速裁剪视频片段
- 💬 **字幕生成器** - 自动生成多语言字幕
- 🎬 **视频合并器** - 无缝合并多个视频

### 数据分析
- 📊 **CSV数据分析** - 快速分析并可视化数据
- 📝 **JSON格式化** - 美化和验证JSON数据
- 🧹 **数据清洗工具** - 批量清理和规范化数据

## 📝 添加新工具

### 1. 在 home_page.py 中定义工具数据

```python
tools = [
    {
        'id': 'my_tool',
        'icon': '🔥',
        'name': '我的工具',
        'description': '这是一个新工具的描述'
    }
]
```

### 2. 创建工具实现

在 `ui/pages/` 或单独的模块中实现工具逻辑

### 3. 连接工具点击事件

在 `tool_card.py` 的 `on_tool_clicked` 方法中处理工具启动

## 🎨 自定义主题

编辑 `resources/qss/main.qss` 文件来自定义颜色和样式：

```css
/* 主色调 */
#00D9D9  /* 青色 */
#00F0FF  /* 亮青色 */
#39C5BB  /* 翠绿色 */
```

## 🛠️ 技术栈

- **Python 3.8+**
- **PySide6** - Qt for Python
- **QSS** - Qt样式表

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 💖 致谢

- 灵感来源于初音未来 (Hatsune Miku)
- UI设计参考赛博朋克风格
- 基于 PySide6 框架

---

<div align="center">
  
  **💎 Made with ❤️ for Miku fans 💎**
  
  *让创作变得更简单，让工具变得更美观*

</div>
