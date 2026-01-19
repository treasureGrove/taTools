# ✅ FModel 已安装完成！

## 📦 安装信息

```
✓ FModel 已下载并配置
✓ 版本: 最新稳定版
✓ 大小: ~50 MB
✓ 位置: taTools/tools/FModel/FModel.exe
```

---

## 🚀 如何使用

### 方法 1：从主工具启动（推荐）⭐

1. 运行主程序:
   ```bash
   python main.py
   ```

2. 点击 **"UE5 ASSET READER"** 工具

3. 点击 **"🚀 启动FModel"** 按钮

4. FModel 自动启动！

### 方法 2：直接运行

双击运行:
```
taTools/tools/FModel/FModel.exe
```

---

## 📖 FModel 使用流程

### 第一次使用需要配置：

1. **启动 FModel**

2. **添加游戏/项目**
   - 点击 **Directory** → **Add Undetected Game**
   - 选择你的 UE 项目文件夹
   - 例如: `E:\ProjectGithub\ShaderUE\Impromptu Fire Propagation`

3. **等待索引完成**
   - FModel 会自动扫描所有资产
   - 通常只需几秒钟

### 导出 .uasset 文件：

1. **浏览文件树** 找到你要查看的 `.uasset` 文件

2. **右键点击** 文件

3. **选择** "Export Raw Data (.json)"

4. **JSON 自动保存** 到 `Output/Exports/` 文件夹

### 在我们的工具中查看：

1. 回到主程序的 **UE5 ASSET READER**

2. 点击 **"📖 打开FModel JSON"** 按钮

3. 选择导出的 JSON 文件

4. 查看 100% 准确的完整属性！

---

## 🎯 快速操作流程

```
启动主程序
    ↓
点击 "UE5 ASSET READER"
    ↓
点击 "🚀 启动FModel"  ← FModel 启动
    ↓
[FModel 中]
Directory → Add Game → 选择项目 → 右键 .uasset → Export JSON
    ↓
[回到主工具]
点击 "📖 打开FModel JSON" → 选择 JSON
    ↓
✅ 查看完整准确的属性！
```

---

## 💡 提示

### FModel 的优势：
- ✅ 100% 准确的属性解析
- ✅ 支持 100+ 种属性类型
- ✅ 可视化预览贴图、模型
- ✅ 支持音频播放
- ✅ 可以导出多种格式

### 我们工具的优势：
- ✅ 集成在一个界面中
- ✅ 可以快速预览十六进制
- ✅ 无需切换工具
- ✅ 一键启动 FModel

### 最佳实践：
1. **快速查看** → 直接在工具中打开 .uasset
2. **需要完整数据** → 启动 FModel 导出 JSON
3. **批量处理** → FModel 批量导出 + Python 脚本

---

## 🔧 重新安装

如果需要重新安装或更新 FModel：

```bash
python download_fmodel.py
```

---

## 📞 帮助

- **FModel 官网**: https://fmodel.app
- **FModel 文档**: https://github.com/4sval/FModel/wiki
- **Discord 社区**: https://fmodel.app/discord

---

**现在就可以使用了！运行 `python main.py` 开始吧！** 🎉
