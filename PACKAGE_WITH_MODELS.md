# 完整版打包指南 - 包含所有AI模型

## 📋 打包前准备

### 1. 下载所有AI模型

在打包前，需要将所有AI模型文件下载到 `models` 目录：

```
taTools/models/
├── RealESRGAN_x4plus.pth          (67MB) ✅ 必需
├── RealESRGAN_x4plus_anime_6B.pth (17MB) ✅ 必需
├── RealESRGAN_x2plus.pth          (67MB) ✅ 必需
├── realesr-general-x4v3.pth       (67MB) ✅ 推荐
├── Remacri.pth                    (67MB) ✅ 推荐
├── UltraSharp.pth                 (67MB) 可选
└── DigitalArt.pth                 (67MB) 可选
```

### 2. 模型下载地址

#### 必备模型（3个）

**通用 4x**
```
https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth
```
保存为：`models/RealESRGAN_x4plus.pth`

**动漫 4x**
```
https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth
```
保存为：`models/RealESRGAN_x4plus_anime_6B.pth`

**通用 2x**
```
https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth
```
保存为：`models/RealESRGAN_x2plus.pth`

#### 推荐模型（2个）

**通用 v3 4x**
```
https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth
```
保存为：`models/realesr-general-x4v3.pth`

**照片增强 4x (Remacri)**
```
需要从 Upscayl 资源库获取
https://github.com/upscayl/upscayl
```
保存为：`models/Remacri.pth`

#### 可选模型（2个）

**UltraSharp** 和 **DigitalArt**
```
从 Upscayl 或其他渠道获取
```

---

## 🚀 打包步骤

### 方法1：使用自动脚本（推荐）

1. **打开终端**
   ```bash
   cd taTools
   ```

2. **运行打包脚本**
   ```bash
   build.bat
   ```

3. **脚本会自动：**
   - ✅ 检测所有模型文件
   - ✅ 显示找到的模型列表
   - ✅ 确认是否继续打包
   - ✅ 执行打包流程
   - ✅ 输出到 `dist/TATool_MikuUI/`

### 方法2：手动打包

1. **确认虚拟环境已激活**
   ```bash
   .venv\Scripts\activate
   ```

2. **安装PyInstaller**
   ```bash
   pip install pyinstaller
   ```

3. **执行打包命令**
   ```bash
   pyinstaller build_exe.spec --clean
   ```

---

## ✅ 验证模型已打包

### 检查清单

打包完成后，检查以下内容：

```bash
dist/TATool_MikuUI/
├── TATool_MikuUI.exe
├── resources/          # 样式文件
├── models/             # ✅ 检查这个文件夹
│   ├── RealESRGAN_x4plus.pth
│   ├── RealESRGAN_x4plus_anime_6B.pth
│   ├── RealESRGAN_x2plus.pth
│   ├── realesr-general-x4v3.pth
│   ├── Remacri.pth
│   ├── UltraSharp.pth (如果下载了)
│   ├── DigitalArt.pth (如果下载了)
│   └── 如何获取模型.txt
└── _internal/          # 依赖文件
```

### 验证步骤

1. **检查models目录**
   ```bash
   cd dist\TATool_MikuUI\models
   dir
   ```
   应该看到所有 `.pth` 文件

2. **检查文件大小**
   ```bash
   # 通用4x应该是约67MB
   # 动漫4x应该是约17MB
   # 其他模型约67MB
   ```

3. **运行程序测试**
   ```bash
   cd dist\TATool_MikuUI
   TATool_MikuUI.exe
   ```
   - 打开图片转换器
   - 勾选"启用高清放大"
   - 应该能看到所有模型选项
   - 选择任一模型不应提示下载

---

## 📊 打包大小预估

| 配置 | 包含模型 | 预计大小 |
|------|---------|---------|
| 精简版 | 0个 | ~300MB |
| 基础版 | 3个必备 | ~450MB |
| 推荐版 | 5个 | ~600MB |
| 完整版 | 7个全部 | ~700MB |

---

## 🔍 常见问题

### Q1: 为什么打包后找不到模型？

**检查：**
1. 打包前模型文件是否在 `taTools/models/` 下
2. `build_exe.spec` 中是否包含：
   ```python
   datas = [
       ('models', 'models'),  # ✅ 这行必须有
   ]
   ```
3. 重新打包时使用 `--clean` 参数

### Q2: 如何只打包部分模型？

**方法：**
1. 只下载需要的模型到 `models` 目录
2. 删除不需要的模型文件
3. 执行打包

### Q3: 模型文件损坏或无法使用？

**解决：**
1. 重新下载模型文件
2. 验证文件大小是否正确
3. 使用浏览器下载而非下载工具

### Q4: 打包时间很长？

**正常现象：**
- 包含AI模型后打包需要较长时间
- 约10-30分钟（取决于电脑性能）
- 第一次打包会更慢

---

## 🎯 推荐配置方案

### 方案A：标准分发版

**包含模型：**
- ✅ RealESRGAN_x4plus.pth (通用4x)
- ✅ RealESRGAN_x4plus_anime_6B.pth (动漫4x)

**特点：**
- 大小适中（~450MB）
- 覆盖90%使用场景
- 下载和分发友好

### 方案B：专业完整版

**包含模型：**
- ✅ 全部7个模型

**特点：**
- 功能完整（~700MB）
- 无需额外下载
- 适合离线使用

### 方案C：精简版

**包含模型：**
- ❌ 不包含模型

**特点：**
- 体积最小（~300MB）
- 用户自行下载
- 适合网络分发

---

## 📝 打包检查表

打包前确认：

- [ ] 所有需要的模型已下载到 `models` 目录
- [ ] 模型文件名正确无误
- [ ] 虚拟环境已激活
- [ ] PyInstaller已安装
- [ ] 有足够的磁盘空间（至少3GB）

打包后验证：

- [ ] `dist/TATool_MikuUI/models/` 目录存在
- [ ] 所有模型文件都在里面
- [ ] 程序能正常启动
- [ ] 选择AI模型不提示下载
- [ ] 测试一张图片能成功放大

---

## 🚢 分发建议

### 文件清单

```
发布包/
├── TATool_MikuUI/          # 主程序目录
│   ├── TATool_MikuUI.exe
│   ├── models/             # AI模型
│   ├── resources/          # 样式
│   └── _internal/          # 依赖
├── README.txt              # 使用说明
├── 模型说明.txt             # 模型介绍
└── 更新日志.txt             # 版本信息
```

### 压缩建议

- 使用 7-Zip 或 WinRAR
- 推荐压缩率：标准
- 不要使用最大压缩（解压太慢）

---

## 💡 自动化脚本

如果需要批量打包，可以创建自动化脚本：

```batch
@echo off
echo 开始完整版打包（包含所有AI模型）...
echo.

:: 检查模型
set MISSING=0
if not exist "models\RealESRGAN_x4plus.pth" set /a MISSING+=1
if not exist "models\RealESRGAN_x4plus_anime_6B.pth" set /a MISSING+=1
if not exist "models\RealESRGAN_x2plus.pth" set /a MISSING+=1

if %MISSING% GTR 0 (
    echo [错误] 缺少 %MISSING% 个必备模型！
    echo 请先下载所有模型
    pause
    exit /b 1
)

:: 执行打包
call build.bat

echo.
echo 打包完成！
pause
```

---

## 📞 技术支持

如有问题：
1. 查看 `BUILD_GUIDE.md` 详细说明
2. 查看 `UPSCAYL_MODELS_GUIDE.md` 模型指南
3. 检查打包日志输出

---

**重要提示：** 打包时确保 `models` 目录下有所有需要的模型文件，PyInstaller会自动将它们打包到最终的exe中！
