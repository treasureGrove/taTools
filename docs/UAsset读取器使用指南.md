# UAsset 读取器 - 完整解决方案

## 🎯 功能概述

本工具提供多层次的 UAsset 文件解析能力：

### 1. **内置 Python 解析器** (当前实现)
- ✅ 文件头部信息
- ✅ 名称表 (Name Table)
- ✅ 导出表 (Export Table)  
- ✅ 导入表 (Import Table)
- ✅ 基础 UProperty 解析（部分支持）
- ✅ 十六进制预览
- ⚠️ **限制**: 属性解析准确率约 60-70%，部分复杂类型可能无法正确解析

### 2. **C# 库集成方案** (推荐用于生产环境)
使用业界最成熟的解析库获得 100% 准确的属性解析。

---

## 📦 主流 UE 资产解析库对比

| 库名 | 语言 | 属性支持 | UE版本 | 推荐度 | 使用场景 |
|------|------|----------|--------|--------|----------|
| **FModel** | C# | 100+ 类型 | 4.0-5.5 | ⭐⭐⭐⭐⭐ | GUI查看、批量导出 |
| **CUE4Parse** | C# | 100+ 类型 | 4.0-5.5 | ⭐⭐⭐⭐⭐ | 编程集成、自动化 |
| **UAssetAPI** | C# | 100+ 类型 | 4.13-5.3 | ⭐⭐⭐⭐ | 读写修改资产 |
| **JohnWickParse** | Kotlin | 80+ 类型 | 4.0-5.0 | ⭐⭐⭐ | Java/Kotlin项目 |
| **本工具(Python)** | Python | 20+ 类型 | 4.0-5.5 | ⭐⭐⭐ | 快速预览、学习 |

---

## 🚀 推荐使用方式

### 方案 A: FModel (最简单 - 推荐新手)

**优点:**
- 功能最完整的 GUI 工具
- 无需编程即可使用
- 支持贴图、模型、音频预览
- 可导出为 JSON

**步骤:**
1. 下载 FModel: https://fmodel.app/download
2. 打开软件，设置游戏目录
3. 浏览和查看资产
4. 右键导出为 JSON 格式

```bash
# FModel 可以导出 JSON，然后在 Python 中读取
import json

with open('exported.json', 'r', encoding='utf-8') as f:
    asset_data = json.load(f)
```

### 方案 B: pythonnet + UAssetAPI (最灵活 - 推荐开发者)

**优点:**
- 完整的属性系统访问
- 可以修改资产
- 在 Python 中直接调用

**步骤:**

```bash
# 1. 安装 pythonnet
pip install pythonnet

# 2. 下载或编译 UAssetAPI.dll
# 从 https://github.com/atenfyr/UAssetAPI/releases 下载
# 或者自己编译:
git clone https://github.com/atenfyr/UAssetAPI
cd UAssetAPI
dotnet build -c Release
```

```python
# 3. 在 Python 中使用
from utils.uasset_csharp_bridge import UAssetCSharpBridge

bridge = UAssetCSharpBridge()
result = bridge.parse_with_pythonnet(
    file_path='path/to/your/asset.uasset',
    dll_path='path/to/UAssetAPI.dll'
)

# 访问完整的属性数据
for export in result['exports']:
    print(f"对象: {export['name']}")
    for prop in export['properties']:
        print(f"  {prop['name']}: {prop['value']}")
```

### 方案 C: 本工具的 Python 解析器 (快速预览)

**优点:**
- 无需外部依赖
- 启动快速
- 适合快速查看基本信息

**限制:**
- 复杂属性可能解析不准确
- 不支持写入
- 某些UE版本可能不兼容

**使用:**
直接在工具中点击 "📁 选择 UAsset 文件" 即可。

---

## 🔧 安装 C# 库的详细步骤

### Windows 系统

#### 安装 .NET Runtime (必需)
```powershell
# 下载并安装 .NET 8.0 Runtime
# https://dotnet.microsoft.com/download/dotnet/8.0

# 验证安装
dotnet --version
```

#### 安装 pythonnet
```bash
pip install pythonnet
```

#### 获取 UAssetAPI.dll

**选项 1: 直接下载 (简单)**
```bash
# 从 GitHub Releases 下载预编译版本
# https://github.com/atenfyr/UAssetAPI/releases
```

**选项 2: 自己编译 (最新)**
```bash
# 克隆仓库
git clone https://github.com/atenfyr/UAssetAPI
cd UAssetAPI

# 编译
dotnet restore
dotnet build -c Release

# DLL 位置: UAssetAPI/bin/Release/net8.0/UAssetAPI.dll
```

---

## 💡 示例代码

### 完整示例：读取 Blueprint 属性

```python
import json
from utils.uasset_csharp_bridge import UAssetCSharpBridge

def analyze_blueprint(uasset_path, dll_path):
    """分析 Blueprint 文件"""
    bridge = UAssetCSharpBridge()
    
    # 使用 C# 库解析
    result = bridge.parse_with_pythonnet(uasset_path, dll_path)
    
    if 'error' in result:
        print(f"错误: {result['error']}")
        return
    
    # 打印基本信息
    print(f"引擎版本: {result['engine_version']}")
    print(f"导出数量: {len(result['exports'])}")
    print(f"名称映射: {len(result['name_map'])}")
    
    # 分析每个导出对象
    for export in result['exports']:
        print(f"\n对象: {export['name']}")
        print(f"  类: {export['class']}")
        
        # 打印所有属性
        for prop in export['properties']:
            print(f"  属性 {prop['name']} ({prop['type']}): {prop['value']}")
    
    # 保存为 JSON
    with open('analysis.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print("\n✓ 分析完成，已保存到 analysis.json")

# 使用示例
analyze_blueprint(
    'E:/ProjectGithub/ShaderUE/Path/To/Blueprint.uasset',
    'E:/Tools/UAssetAPI/bin/Release/net8.0/UAssetAPI.dll'
)
```

---

## ❓ 常见问题

### Q: 为什么本工具读不到完整属性？

A: Python 原生解析 UE 资产是非常复杂的工作：
- UE 有 100+ 种属性类型，每种有不同的序列化格式
- 不同 UE 版本格式有差异
- 某些属性是二进制压缩的
- C# 库经过多年开发和测试，更可靠

### Q: 必须用 C# 库吗？

A: 不必须，取决于你的需求：
- **快速查看** → 使用本工具
- **精确分析** → 使用 FModel 或 C# 库
- **批量处理** → pythonnet + UAssetAPI
- **学习研究** → 本工具的源代码

### Q: 十六进制预览看不到内容？

A: 已修复！新版本显示前 4KB 内容。如果还有问题，检查：
1. 文件是否正确加载
2. 切换到 "🔢 十六进制预览" 标签页
3. 查看控制台是否有错误信息

### Q: 如何贡献代码？

A: 欢迎 PR！特别需要：
- 更多属性类型支持
- 不同 UE 版本的兼容性
- 性能优化
- 文档改进

---

## 📚 参考资源

### 官方文档
- [UAssetAPI 文档](https://atenfyr.github.io/UAssetAPI/)
- [CUE4Parse Wiki](https://github.com/FabianFG/CUE4Parse/wiki)
- [FModel Wiki](https://github.com/4sval/FModel/wiki)

### 社区
- [UE Modding Discord](https://discord.gg/zVvsE9mEEa)
- [FModel Discord](https://fmodel.app/discord)

### 学习资源
- [UE Asset 文件格式分析](https://github.com/gildor2/UEViewer)
- [Kismet 字节码文档](https://github.com/trumank/kismet-analyzer)

---

## 📝 更新日志

### v2.0 - 2026-01-15
- ✨ 添加 C# 库集成支持
- ✨ 增强十六进制预览 (4KB)
- 🐛 修复属性解析的部分问题
- 📝 添加完整文档

### v1.0 - 2026-01-14  
- 🎉 初始版本
- ✅ 基础文件头解析
- ✅ 名称表、导出表、导入表
- ✅ 简单属性解析

---

## 🤝 贡献者

感谢所有参考的开源项目：
- FModel by [@4sval](https://github.com/4sval)
- CUE4Parse by [@FabianFG](https://github.com/FabianFG)
- UAssetAPI by [@atenfyr](https://github.com/atenfyr)

---

## 📄 许可证

MIT License - 自由使用、修改和分发
