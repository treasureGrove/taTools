# 打包说明文档

## 环境准备

### 1. 安装PyInstaller
```bash
pip install pyinstaller
```

### 2. 确保所有依赖已安装
```bash
pip install -r requirements.txt
```

## 打包步骤

### 方法一：使用spec文件（推荐）

```bash
# 进入项目目录
cd taTools

# 使用spec文件打包
pyinstaller build_exe.spec
```

### 方法二：使用命令行

```bash
pyinstaller --name="TATool_MikuUI" ^
    --windowed ^
    --icon=resources/images/icon.ico ^
    --add-data "resources;resources" ^
    --add-data "models;models" ^
    --hidden-import=PySide6.QtCore ^
    --hidden-import=PySide6.QtGui ^
    --hidden-import=PySide6.QtWidgets ^
    --hidden-import=PIL ^
    --hidden-import=cv2 ^
    --hidden-import=numpy ^
    --hidden-import=torch ^
    --hidden-import=basicsr ^
    --hidden-import=realesrgan ^
    main.py
```

## AI模型集成

### 开发环境使用

1. **下载模型文件**
   - 访问：https://github.com/xinntao/Real-ESRGAN/releases
   - 下载所需的 `.pth` 文件

2. **放置模型文件**
   ```
   taTools/
   └── models/
       ├── RealESRGAN_x4plus.pth          (约67MB)
       ├── RealESRGAN_x4plus_anime_6B.pth (约17MB)
       └── RealESRGAN_x2plus.pth          (约67MB)
   ```

### 打包后使用

打包后的程序会在以下位置查找模型：

1. **exe同级目录**
   ```
   TATool_MikuUI.exe
   └── models/
       └── RealESRGAN_x4plus.pth
   ```

2. **用户主目录**（备用）
   ```
   C:\Users\<用户名>\.tatools\models\
   └── RealESRGAN_x4plus.pth
   ```

### 建议的分发方式

#### 方式一：不包含AI模型（体积小）
- 打包时不包含models文件夹
- 程序首次运行时提示用户下载
- 用户手动下载并放置到指定目录

#### 方式二：包含AI模型（体积大但即用）
- 将模型文件放入`models`目录
- PyInstaller会自动打包进exe
- 优点：用户无需额外下载
- 缺点：exe体积增加约70-150MB

## 打包输出

打包完成后会生成：

```
dist/
└── TATool_MikuUI/
    ├── TATool_MikuUI.exe    # 主程序
    ├── resources/            # 资源文件
    ├── models/              # AI模型（如果包含）
    └── _internal/           # 依赖库和其他文件
```

## 验证AI模型功能

### 1. 开发环境验证

```bash
# 运行程序
python main.py

# 测试步骤：
# 1. 打开图片转换工具
# 2. 勾选"启用高清放大"
# 3. 选择AI模型（如"通用4x"）
# 4. 添加测试图片
# 5. 开始转换
```

### 2. 打包后验证

```bash
# 进入打包目录
cd dist/TATool_MikuUI

# 运行exe
TATool_MikuUI.exe

# 执行相同测试步骤
```

### 3. 测试模型加载

如果模型加载失败，程序会：
- 显示错误提示
- 自动回退到传统放大算法
- 继续正常工作（不会崩溃）

## 常见问题

### Q1: 打包后找不到模型文件？

**解决方案：**
1. 检查models文件夹是否在exe同级目录
2. 检查模型文件名是否正确
3. 查看程序输出的错误信息

### Q2: 打包后程序启动慢？

**原因：**
- AI模型加载需要时间
- 首次运行PyTorch会进行初始化

**优化：**
- 考虑使用启动画面
- 延迟加载AI模型（用户选择时才加载）

### Q3: 打包体积太大？

**优化方案：**
1. 使用`--onefile`打包成单文件
2. 排除不需要的依赖
3. 不打包AI模型，由用户自行下载

### Q4: 显卡加速不工作？

**检查项：**
1. 确保CUDA版本与PyTorch兼容
2. 检查NVIDIA驱动是否安装
3. 程序会自动降级到CPU模式

## 性能对比

| 模式 | 打包体积 | 启动速度 | AI功能 |
|------|---------|---------|--------|
| 无AI模型 | ~300MB | 快 | 需下载 |
| 含1个模型 | ~370MB | 中 | 即用 |
| 含3个模型 | ~500MB | 慢 | 完整 |

## 推荐配置

**给最终用户：**
```
dist/
└── TATool_MikuUI/
    ├── TATool_MikuUI.exe
    ├── resources/
    ├── models/
    │   └── RealESRGAN_x4plus.pth  # 只打包最常用的模型
    ├── README.txt                  # 使用说明
    └── 模型下载指南.txt             # 其他模型的下载链接
```

## 自动化脚本

### Windows批处理脚本

创建 `build.bat`：

```batch
@echo off
echo 开始打包...
pyinstaller build_exe.spec --clean
echo.
echo 打包完成！
echo 输出目录: dist\TATool_MikuUI\
pause
```

使用：双击 `build.bat` 即可自动打包

## 测试检查清单

- [ ] 程序能正常启动
- [ ] 初音未来主题正常显示
- [ ] 图片转换功能正常
- [ ] AI放大功能可用（如有模型）
- [ ] 无AI模型时能回退到传统算法
- [ ] 错误提示清晰
- [ ] 没有崩溃或卡死

---

**提示：** 建议先在虚拟机或其他电脑上测试打包后的exe，确保在没有Python环境的系统上也能正常运行。
