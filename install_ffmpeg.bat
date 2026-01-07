@echo off
chcp 65001 >nul
echo ======================================
echo   安装 FFmpeg (音视频处理必需)
echo ======================================
echo.

echo 正在通过 conda 安装 ffmpeg...
echo.

call .venv\Scripts\activate.bat
conda install -y ffmpeg -c conda-forge

if errorlevel 1 (
    echo.
    echo [提示] conda 安装失败，尝试使用 pip...
    pip install imageio-ffmpeg
    echo.
    echo ✓ 已安装 imageio-ffmpeg (Python 版本)
) else (
    echo.
    echo ✓ FFmpeg 安装成功！
)

echo.
echo 验证安装...
python -c "import imageio_ffmpeg; print('FFmpeg 路径:', imageio_ffmpeg.get_ffmpeg_exe())" 2>nul
if errorlevel 1 (
    echo [注意] 如果仍有问题，请手动下载 FFmpeg:
    echo   https://www.gyan.dev/ffmpeg/builds/
    echo   下载后添加到系统 PATH
)

echo.
pause
