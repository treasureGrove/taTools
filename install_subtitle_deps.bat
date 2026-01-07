@echo off
chcp 65001 >nul
echo ========================================
echo   自动字幕生成器 - 依赖安装脚本
echo ========================================
echo.

echo [1/3] 安装 OpenAI Whisper...
pip install openai-whisper
if errorlevel 1 (
    echo ❌ Whisper 安装失败
    pause
    exit /b 1
)
echo ✅ Whisper 安装成功
echo.

echo [2/3] 安装 FFmpeg-Python...
pip install ffmpeg-python
if errorlevel 1 (
    echo ❌ FFmpeg-Python 安装失败
    pause
    exit /b 1
)
echo ✅ FFmpeg-Python 安装成功
echo.

echo [3/3] 检查 MoviePy...
pip show moviepy >nul 2>&1
if errorlevel 1 (
    echo 正在安装 MoviePy...
    pip install moviepy
)
echo ✅ MoviePy 已就绪
echo.

echo ========================================
echo   所有依赖安装完成！
echo ========================================
echo.
echo 请确保系统已安装 FFmpeg：
echo   - Windows: choco install ffmpeg
echo   - 或下载：https://ffmpeg.org/download.html
echo.
echo 验证 FFmpeg 安装：
ffmpeg -version
if errorlevel 1 (
    echo.
    echo ⚠️  未检测到 FFmpeg，请手动安装
    echo    下载地址：https://ffmpeg.org/download.html
) else (
    echo.
    echo ✅ FFmpeg 已正确安装
)
echo.
pause
