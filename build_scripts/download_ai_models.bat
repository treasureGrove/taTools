@echo off
chcp 65001 >nul
echo ======================================
echo   下载所有 AI 模型
echo ======================================
echo.

:: 激活虚拟环境
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else (
    echo [错误] 虚拟环境不存在
    echo 请先运行: python -m venv .venv
    pause
    exit /b 1
)

echo 选择下载模式:
echo   1. 下载必需模型（推荐，约200MB）
echo   2. 下载所有模型（完整版，约2GB+）
echo   3. 列出所有可用模型
echo   4. 退出
echo.
set /p choice="请选择 (1-4): "

if "%choice%"=="1" (
    echo.
    echo 开始下载必需模型...
    python utils\ai_model_manager.py download-essential
) else if "%choice%"=="2" (
    echo.
    echo 开始下载所有模型...
    echo 这将需要较长时间和大量磁盘空间...
    set /p confirm="确认继续? (y/n): "
    if /i "%confirm%"=="y" (
        python utils\ai_model_manager.py download-all
    )
) else if "%choice%"=="3" (
    python utils\ai_model_manager.py list
) else (
    exit /b 0
)

echo.
echo.
echo 下载完成！
echo.
echo 模型位置: models\
echo   - whisper\       语音识别模型
echo   - realesrgan\    图片超分辨率模型
echo   - rife\          视频插帧模型
echo.
pause
