# FModel 快速使用指南

## 🚀 3 步快速开始

### 第 1 步：下载 FModel
👉 **直接下载**: https://fmodel.app/download
- 点击 "Download" 按钮
- 下载 `FModel.exe` (约 50MB)
- 无需安装，双击即用！

### 第 2 步：配置 FModel
1. **双击** `FModel.exe` 运行
2. 点击 **Directory** → **Add Undetected Game**
3. 选择你的 UE 项目文件夹（例如：`E:\ProjectGithub\ShaderUE\Impromptu Fire Propagation`）
4. 等待索引完成

### 第 3 步：导出文件
1. 在 FModel 中**浏览**找到 `.uasset` 文件
2. **右键**点击文件
3. 选择 **"Export Raw Data (.json)"**
4. JSON 文件会保存到 `Output/Exports/` 文件夹

---

## 💡 在我们的工具中使用

### 方式 1：主工具中查看
```
1. 运行主工具: python main.py
2. 点击 "📖 UAsset查看器(FModel)" 按钮
3. 点击 "📂 打开 JSON 文件"
4. 选择 FModel 导出的 JSON
5. 查看所有属性！
```

### 方式 2：直接用 Python 读取
```python
import json

# 读取 FModel 导出的 JSON
with open('exported_asset.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 查看属性
for prop in data['Properties']:
    print(f"{prop['Name']}: {prop['Value']}")
```

---

## 🎯 为什么推荐 FModel？

✅ **简单** - 下载即用，无需配置  
✅ **准确** - 100% 支持所有 UE 版本和属性类型  
✅ **可视化** - 可以预览贴图、模型、音频  
✅ **导出** - 可以导出为 JSON 供 Python 使用  
✅ **免费** - 完全开源免费  

---

## 📸 使用截图示意

```
FModel 界面
├── 左侧：文件树（Content/...）
├── 中间：文件内容预览
└── 右侧：属性详情

右键菜单
├── Save Texture (.png)
├── Save Model (.psk/.pskx)
├── Export Raw Data (.json)  ← 选这个！
└── Copy Path
```

---

## 🆘 常见问题

**Q: FModel 打不开？**  
A: 确保安装了 .NET Runtime (FModel 会提示下载链接)

**Q: 找不到我的文件？**  
A: 检查是否正确设置了游戏目录，目录应包含 `Content` 文件夹

**Q: 导出的 JSON 在哪？**  
A: 默认在 `FModel安装目录/Output/Exports/` 下

**Q: 可以批量导出吗？**  
A: 可以！选中多个文件后右键 → Export Raw Data

---

## 🔗 相关链接

- **官网**: https://fmodel.app
- **GitHub**: https://github.com/4sval/FModel
- **Discord**: https://fmodel.app/discord
- **文档**: https://github.com/4sval/FModel/wiki

---

**现在就去下载 FModel，3 分钟搞定 UAsset 解析！**
