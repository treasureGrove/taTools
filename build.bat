@echo off
chcp 65001 >nul
echo ╔══════════════════════════════════════════════╗
echo ║   初音未来工具库 - 自动打包脚本            ║
echo ║   TATool Miku UI - Auto Build Script        ║
echo ╚══════════════════════════════════════════════╝
echo.

:: 检查是否在虚拟环境中
if not exist ".venv\Scripts\activate.bat" (
    echo [错误] 未找到虚拟环境！
    echo 请先创建虚拟环境: python -m venv .venv
    pause
    exit /b 1
)

:: 激活虚拟环境
echo [1/5] 激活虚拟环境...
call .venv\Scripts\activate.bat

:: 检查PyInstaller
echo.
echo [2/5] 检查PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [安装] PyInstaller未安装，正在安装...
    pip install pyinstaller
) else (
    echo [OK] PyInstaller已安装
)

:: 清理旧的构建文件
echo.
echo [3/5] 清理旧的构建文件...
if exist "build" rd /s /q build
if exist "dist" rd /s /q dist
echo [OK] 清理完成

:: 检查AI模型
echo.
echo [4/5] 检查AI模型...
set MODEL_COUNT=0

:: 检查所有支持的模型
if exist "models\RealESRGAN_x4plus.pth" (
    echo [OK] 通用4x
    set /a MODEL_COUNT+=1
)
if exist "models\RealESRGAN_x4plus_anime_6B.pth" (
    echo [OK] 动漫4x
    set /a MODEL_COUNT+=1
)
if exist "models\RealESRGAN_x2plus.pth" (
    echo [OK] 通用2x
    set /a MODEL_COUNT+=1
)
if exist "models\realesr-general-x4v3.pth" (
    echo [OK] 通用v3 4x
    set /a MODEL_COUNT+=1
)
if exist "models\Remacri.pth" (
    echo [OK] 照片增强4x
    set /a MODEL_COUNT+=1
)
if exist "models\UltraSharp.pth" (
    echo [OK] 超锐化4x
    set /a MODEL_COUNT+=1
)
if exist "models\DigitalArt.pth" (
    echo [OK] 数字艺术4x
    set /a MODEL_COUNT+=1
)

echo.
if %MODEL_COUNT%==0 (
    echo [提示] 未找到AI模型文件
    echo.
    echo 打包选项:
    echo   1. 精简版 - 不含模型 (约300MB)
    echo      用户需要自行下载模型
    echo.
    echo   2. 完整版 - 包含模型 (约400-700MB)
    echo      需要先下载模型到 models 目录
    echo.
    echo 当前将打包: 精简版
    echo 是否继续？(Y/N)
    choice /C YN /N
    if errorlevel 2 exit /b 0
) else (
    echo [OK] 找到 %MODEL_COUNT% 个AI模型，将打包完整版
    echo.
    echo 打包信息:
    echo   - 基础程序: ~300MB
    echo   - AI模型: ~67MB x %MODEL_COUNT%
    echo   - 预计总大小: ~%MODEL_SIZE%MB
    echo.
)

:: 开始打包
echo.
echo [5/5] 开始打包...
echo ========================================
pyinstaller build_exe.spec --clean

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

:: 打包成功
echo.
echo ╔══════════════════════════════════════════════╗
echo ║            打包成功完成！                    ║
echo ╚══════════════════════════════════════════════╝
echo.
echo 输出目录: dist\TATool_MikuUI\
echo 主程序: dist\TATool_MikuUI\TATool_MikuUI.exe
echo.

:: 显示打包信息
if exist "dist\TATool_MikuUI\TATool_MikuUI.exe" (
    for %%A in ("dist\TATool_MikuUI") do echo 文件夹大小: %%~zA 字节
    echo.
    echo 包含的AI模型: %MODEL_COUNT% 个
    echo.
)

echo 按任意键运行程序进行测试...
pause >nul

:: 运行打包后的程序
cd dist\TATool_MikuUI
start TATool_MikuUI.exe
cd ..\..

echo.
echo 测试完成后关闭程序即可。
pause
