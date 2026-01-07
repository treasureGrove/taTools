@echo off
chcp 65001 >nul
title TATool 一键打包工具

echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║                                                        ║
echo ║        🎵 TATool Miku UI - 一键打包工具 🎵           ║
echo ║                                                        ║
echo ╚════════════════════════════════════════════════════════╝
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

:: 检查虚拟环境
if not exist ".venv" (
    echo 📦 首次使用，正在设置环境...
    echo.
    echo [1/4] 创建虚拟环境...
    python -m venv .venv
    if errorlevel 1 (
        echo ❌ 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo ✅ 虚拟环境创建完成
    
    echo.
    echo [2/4] 激活虚拟环境...
    call .venv\Scripts\activate.bat
    
    echo.
    echo [3/4] 安装项目依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ 依赖安装失败
        pause
        exit /b 1
    )
    echo ✅ 依赖安装完成
    
    echo.
    echo [4/4] 安装 PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo ❌ PyInstaller 安装失败
        pause
        exit /b 1
    )
    echo ✅ PyInstaller 安装完成
    
    echo.
    echo ✨ 环境设置完成！
    echo.
) else (
    echo 📦 激活虚拟环境...
    call .venv\Scripts\activate.bat
    
    :: 检查 PyInstaller
    pip show pyinstaller >nul 2>&1
    if errorlevel 1 (
        echo 正在安装 PyInstaller...
        pip install pyinstaller
    )
)

:: 选择打包版本
echo.
echo ════════════════════════════════════════════════════════
echo   选择打包版本
echo ════════════════════════════════════════════════════════
echo.
echo   1. 精简版 (约 300-400MB)
echo      • 不包含 AI 图片增强模型
echo      • 包含所有其他功能
echo      • 适合首次发布和测试
echo.
echo   2. 完整版 (约 500-700MB)
echo      • 包含 AI 图片增强模型
echo      • 开箱即用
echo      • 适合正式发布
echo.
echo   3. 自定义打包
echo      • 手动选择要包含的功能
echo.

choice /C 123 /N /M "请选择 [1-3]: "
set PACK_TYPE=%errorlevel%

if %PACK_TYPE%==1 (
    echo.
    echo ✨ 准备打包精简版...
    set PACK_NAME=精简版
)

if %PACK_TYPE%==2 (
    echo.
    echo ✨ 准备打包完整版...
    set PACK_NAME=完整版
    
    :: 检查模型文件
    echo.
    echo 检查 AI 模型...
    set MODEL_FOUND=0
    if exist "models\*.pth" (
        set MODEL_FOUND=1
        echo ✅ 找到 AI 模型文件
    ) else (
        echo ⚠️  未找到 AI 模型文件
        echo.
        echo 完整版需要 AI 模型文件。
        echo.
        echo 选项：
        echo   1. 继续打包（不含模型）
        echo   2. 取消，手动下载模型后再打包
        echo.
        choice /C 12 /N /M "请选择 [1-2]: "
        if errorlevel 2 (
            echo.
            echo 已取消。请下载模型到 models 目录后重新运行。
            echo 模型下载指南: PACKAGE_WITH_MODELS.md
            pause
            exit /b 0
        )
    )
)

if %PACK_TYPE%==3 (
    echo.
    echo 自定义打包功能开发中...
    echo 当前请使用 build.bat 进行自定义打包
    pause
    exit /b 0
)

:: 清理旧构建
echo.
echo ════════════════════════════════════════════════════════
echo   清理旧构建文件
echo ════════════════════════════════════════════════════════
if exist "build" (
    echo 删除 build 目录...
    rd /s /q build
)
if exist "dist" (
    echo 删除 dist 目录...
    rd /s /q dist
)
echo ✅ 清理完成

:: 开始打包
echo.
echo ════════════════════════════════════════════════════════
echo   开始打包 - %PACK_NAME%
echo ════════════════════════════════════════════════════════
echo.
echo 这可能需要几分钟时间，请耐心等待...
echo.

pyinstaller build_exe.spec --clean

if errorlevel 1 (
    echo.
    echo ════════════════════════════════════════════════════════
    echo   ❌ 打包失败
    echo ════════════════════════════════════════════════════════
    echo.
    echo 请检查错误信息，常见问题：
    echo   1. 依赖未完全安装
    echo   2. 磁盘空间不足
    echo   3. 杀毒软件拦截
    echo.
    echo 详细打包指南: PACKAGE_GUIDE.md
    pause
    exit /b 1
)

:: 打包成功
echo.
echo ════════════════════════════════════════════════════════
echo   ✅ 打包成功！
echo ════════════════════════════════════════════════════════
echo.

:: 计算文件大小
for /f "tokens=3" %%a in ('dir /s "dist\TATool_MikuUI" ^| findstr /i "bytes"') do set SIZE=%%a
set /a SIZE_MB=%SIZE:~0,-3% / 1024 / 1024
echo 📦 打包信息:
echo    位置: dist\TATool_MikuUI\
echo    大小: 约 %SIZE_MB% MB
echo    版本: %PACK_NAME%
echo.

:: 询问是否测试运行
echo ════════════════════════════════════════════════════════
echo.
choice /C YN /N /M "是否立即测试运行？(Y/N): "
if errorlevel 2 goto :compress

echo.
echo 🚀 启动程序...
start "" "dist\TATool_MikuUI\TATool_MikuUI.exe"
echo.
echo 程序已启动，请测试各项功能是否正常。
echo.

:compress
:: 询问是否压缩
echo ════════════════════════════════════════════════════════
echo.
choice /C YN /N /M "是否压缩为发布包？(Y/N): "
if errorlevel 2 goto :end

echo.
echo 📦 压缩打包...

:: 检查是否安装 7zip
where 7z >nul 2>&1
if errorlevel 1 (
    echo ⚠️  未找到 7zip，使用系统自带压缩...
    echo    建议安装 7zip 获得更好的压缩率
    powershell -command "Compress-Archive -Path 'dist\TATool_MikuUI\*' -DestinationPath 'TATool_MikuUI_%PACK_NAME%_v1.0.0.zip' -Force"
) else (
    7z a -tzip "TATool_MikuUI_%PACK_NAME%_v1.0.0.zip" ".\dist\TATool_MikuUI\*"
)

if exist "TATool_MikuUI_%PACK_NAME%_v1.0.0.zip" (
    for %%A in ("TATool_MikuUI_%PACK_NAME%_v1.0.0.zip") do set ZIP_SIZE=%%~zA
    set /a ZIP_SIZE_MB=%ZIP_SIZE% / 1024 / 1024
    echo.
    echo ✅ 压缩完成！
    echo    文件: TATool_MikuUI_%PACK_NAME%_v1.0.0.zip
    echo    大小: %ZIP_SIZE_MB% MB
)

:end
echo.
echo ════════════════════════════════════════════════════════
echo   打包流程完成
echo ════════════════════════════════════════════════════════
echo.
echo 📁 输出目录: dist\TATool_MikuUI\
echo 📄 主程序: TATool_MikuUI.exe
echo.
echo 发布前检查清单:
echo   ☐ 程序能正常启动
echo   ☐ 所有功能正常工作
echo   ☐ 资源文件加载正常
echo   ☐ 在其他电脑上测试
echo.
echo 详细说明请查看: PACKAGE_GUIDE.md
echo.
pause
