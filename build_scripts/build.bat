@echo off
chcp 65001 >nul
cls
echo.
echo ============================================
echo   TATool 完整打包 - 包含AI和模型
echo ============================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python
    pause
    exit /b 1
)

echo 当前Python版本:
python --version
echo.

:: 步骤1：检查AI模型
echo ============================================
echo [步骤 1/4] 检查AI模型文件
echo ============================================
echo.

cd ..

set MODEL_COUNT=0

echo 检查Whisper模型...
if exist "models\whisper\base.pt" (
    echo   [找到] models\whisper\base.pt
    set /a MODEL_COUNT+=1
) else (
    echo   [缺失] models\whisper\base.pt
)

echo.
echo 检查RealESRGAN模型...
if exist "models\realesrgan\RealESRGAN_x4plus.pth" (
    echo   [找到] RealESRGAN_x4plus.pth
    set /a MODEL_COUNT+=1
) else (
    echo   [缺失] RealESRGAN_x4plus.pth
)

if exist "models\realesrgan\RealESRGAN_x4plus_anime_6B.pth" (
    echo   [找到] RealESRGAN_x4plus_anime_6B.pth
    set /a MODEL_COUNT+=1
) else (
    echo   [缺失] RealESRGAN_x4plus_anime_6B.pth
)

echo.
echo 找到 %MODEL_COUNT% 个AI模型
echo.

:: 步骤2：安装依赖
echo ============================================
echo [步骤 2/4] 安装打包依赖
echo ============================================
echo.

echo 正在安装PyInstaller和核心依赖...
python -m pip install pyinstaller PySide6 Pillow opencv-python numpy markdown imageio --quiet
echo [成功] 核心依赖已安装

echo.
echo 正在安装AI对话库...
python -m pip install openai zhipuai --quiet
echo [成功] AI对话库已安装

:: 步骤3：确认打包配置
echo.
echo ============================================
echo [步骤 3/4] 打包配置
echo ============================================
echo.

echo 将要打包的内容:
echo   ✓ 应用程序本体
echo   ✓ UI资源文件 ^(resources/^)
echo   ✓ 配置文件 ^(config/^)
if %MODEL_COUNT% GTR 0 (
    echo   ✓ AI模型文件 ^(models/^) - %MODEL_COUNT% 个模型
) else (
    echo   ✗ AI模型文件 ^(无^)
)
echo   ✓ AI对话功能 ^(openai, zhipuai^)
echo.

:: 步骤4：开始打包
echo ============================================
echo [步骤 4/4] 开始打包
echo ============================================
echo.
echo 正在打包，这需要5-10分钟...
echo 请耐心等待...
echo.

python -m PyInstaller "%~dp0build_exe.spec" --clean --noconfirm

if errorlevel 1 (
    echo.
    echo ============================================
    echo   打包失败！
    echo ============================================
    echo.
    pause
    exit /b 1
)

:: 打包成功
echo.
echo ============================================
echo   🎉 打包成功！
echo ============================================
echo.

if exist "dist\TATool_MikuUI\TATool_MikuUI.exe" (
    echo 输出位置: dist\TATool_MikuUI\
    echo 主程序: TATool_MikuUI.exe
    echo.
    
    if %MODEL_COUNT% GTR 0 (
        echo ✓ 已包含 %MODEL_COUNT% 个AI模型
    )
    echo ✓ 已包含 AI对话功能
    echo.
    
    echo 下一步:
    echo   1. 测试: dist\TATool_MikuUI\TATool_MikuUI.exe
    echo   2. 压缩分发: 右键文件夹压缩为zip
    echo.
) else (
    echo [错误] 未找到可执行文件
)

echo.
pause
