@echo off
chcp 65001 >nul
echo ======================================
echo   准备打包 TATool_MikuUI
echo ======================================
echo.

:: 1. 检查虚拟环境
if not exist ".venv" (
    echo [错误] 虚拟环境不存在，请先运行: python -m venv .venv
    pause
    exit /b 1
)

:: 2. 激活虚拟环境
echo [1/4] 激活虚拟环境...
call .venv\Scripts\activate.bat

:: 3. 安装依赖
echo.
echo [2/4] 确保所有依赖已安装...
python -m pip install -r requirements.txt
python -m pip install pyinstaller

:: 4. 下载 Whisper 模型
echo.
echo [3/4] 下载 Whisper 模型到本地...
if not exist "models\whisper\base.pt" (
    echo 正在下载 base 模型（约140MB），请稍候...
    python download_whisper_model.py
    if errorlevel 1 (
        echo [警告] 模型下载失败，但会继续打包
    ) else (
        echo ✓ 模型下载成功
    )
) else (
    echo ✓ 模型已存在，跳过下载
)

:: 5. 开始打包
echo.
echo [4/4] 开始打包应用程序...
echo 这可能需要几分钟时间，请耐心等待...
echo.

pyinstaller build_exe.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo ======================================
echo   打包完成！
echo ======================================
echo.
echo 可执行文件位置: dist\TATool_MikuUI\TATool_MikuUI.exe
echo.
echo 提示：
echo - 整个 dist\TATool_MikuUI 文件夹包含所有必需文件
echo - 可以将该文件夹复制到其他电脑使用
echo - 应用大小约 300-500MB（包含 Whisper 模型）
echo.
pause
