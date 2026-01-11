@echo off
chcp 65001 >nul
echo ======================================
echo   一键安装所有 AI 库 (GPU版本)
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

echo [1/4] 检查 GPU...
python -c "import torch; print('CUDA可用:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A')" 2>nul
if errorlevel 1 (
    echo   正在安装 PyTorch...
)

echo.
echo [2/4] 安装 PyTorch (CUDA 11.8)...
pip install torch==2.2.0+cu118 torchvision==0.17.0+cu118 --index-url https://download.pytorch.org/whl/cu118

echo.
echo [3/4] 安装其他依赖...
pip install "numpy<2.0"
pip install basicsr realesrgan facexlib gfpgan
pip install openai-whisper moviepy imageio-ffmpeg

echo.
echo [4/4] 验证安装...
python -c "import torch; print('✓ PyTorch:', torch.__version__); print('✓ CUDA:', torch.cuda.is_available()); print('✓ GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A')"
python -c "import whisper; print('✓ Whisper 已安装')"
python -c "from basicsr.archs.rrdbnet_arch import RRDBNet; print('✓ BasicSR 已安装')"
python -c "from realesrgan import RealESRGANer; print('✓ Real-ESRGAN 已安装')"

echo.
echo ======================================
echo   ✓ 所有 AI 库安装完成！
echo ======================================
echo.
echo GPU加速: 已启用 (CUDA 11.8)
echo 可用功能:
echo   - Whisper 字幕生成
echo   - Real-ESRGAN 图片超分辨率
echo   - GFPGAN 人脸修复
echo.
pause
