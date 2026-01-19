# 🎯 快速开始指南

## ✅ 已完成的准备工作

1. **pythonnet 已安装** - 用于调用 C# 库
2. **测试脚本已创建** - `test_uasset_api.py`
3. **使用文档已准备** - `docs/UAsset工具下载使用指南.md`

---

## 📥 现在需要下载（二选一）

### 方案 A：FModel（推荐，最简单）⭐⭐⭐⭐⭐

**网址**: https://fmodel.app/download

1. 点击 "Download" 下载 FModel.exe
2. 双击运行（无需安装）
3. 使用步骤：
   - Directory → Add Undetected Game
   - 选择 UE 项目 Content 文件夹
   - 浏览 .uasset 文件
   - 右键 → Export Raw Data (.json)
   - 完成！

**优势**: 图形界面、100% 准确、支持预览贴图

---

### 方案 B：UAssetAPI.dll（Python 集成）

**网址**: https://github.com/atenfyr/UAssetAPI/releases

1. 进入 Releases 页面
2. 下载最新的 `UAssetAPI.dll`
3. 保存到: `E:\ProjectGithub\PythonTAEngine\taTools\libs\UAssetAPI.dll`
4. 运行测试:
   ```
   cd E:\ProjectGithub\PythonTAEngine\taTools
   .\.venv\Scripts\python.exe test_uasset_api.py
   ```

**优势**: Python 直接集成、可编程控制

---

## 🚀 下载后的使用

### 使用 FModel
```
1. 打开 FModel.exe
2. 添加游戏目录
3. 浏览并导出文件
```

### 使用 UAssetAPI + Python
```powershell
# 测试
.\.venv\Scripts\python.exe test_uasset_api.py

# 集成到主工具
python main.py
→ 点击 "UAsset读取器"
→ 点击 "🔧 使用C#库解析"
```

---

## 📖 完整文档

- **使用指南**: [docs/UAsset工具下载使用指南.md](docs/UAsset工具下载使用指南.md)
- **问题分析**: [docs/UAsset问题分析与解决方案.md](docs/UAsset问题分析与解决方案.md)

---

**总结**: 
- 简单方式 → 下载 FModel.exe，双击使用
- 集成方式 → 下载 UAssetAPI.dll，放到 libs/ 目录
