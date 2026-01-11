# 打包脚本说明

## 主打包脚本

### build.bat
**完整打包脚本 - 推荐使用**

自动完成所有打包流程：
- ✅ 检查 AI 模型文件
- ✅ 安装所有依赖（PyInstaller、PySide6、AI库等）
- ✅ 打包应用程序（包含资源、配置、模型）
- ✅ 生成 exe 到 `dist\TATool_MikuUI\`

**使用方法：**
```bash
cd build_scripts
build.bat
```

打包完成后：
- EXE 位置：`dist\TATool_MikuUI\TATool_MikuUI.exe`
- 直接运行测试
- 右键文件夹压缩为 zip 即可分发

---

## 辅助脚本

### create_update.bat
创建热更新包（用于已发布版本的更新）

### download_ai_models.bat  
下载 AI 模型（Whisper、RealESRGAN）

### install_ai_libs_gpu.bat
安装 GPU 版本的 AI 库（需要 NVIDIA 显卡）

---

## 打包说明

**包含的功能：**
- 图片格式转换器
- 图片批量预览器  
- 视频剪辑工具
- 自动字幕生成器（需要 Whisper 模型）
- AI 对话助手（已内置 openai、zhipuai）

**包大小：** ~340 MB（包含 AI 库）

**系统要求：**
- Windows 10/11 64位
- Python 3.8+（打包时需要）
- AI 功能需要 GPU（运行时可选）
