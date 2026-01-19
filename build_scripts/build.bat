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

:: 激活项目虚拟环境，如果不存在则创建并激活
if exist ".venv\Scripts\activate.bat" (
    echo [INFO] 激活虚拟环境 .venv
    call ".venv\Scripts\activate.bat"
) else (
    echo [INFO] 未找到 .venv，正在创建虚拟环境 .venv
    python -m venv .venv
    if exist ".venv\Scripts\activate.bat" (
        call ".venv\Scripts\activate.bat"
    ) else (
        echo [警告] 无法创建或激活虚拟环境，请手动准备好环境
    )
)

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

:: 如果没有检测到任何模型，则中止（此脚本为“完整打包”要求模型存在）
if %MODEL_COUNT%==0 (
    echo.
    echo ============================================
    echo [错误] 未检测到任何 AI 模型，无法进行“完整打包”。
    echo 请先将模型下载到项目的 models 目录，或运行 download_ai_models.bat 自动下载。
    echo.
    echo 示例: ..\download_ai_models.bat 或 阅读 README.md 中的模型获取说明
    echo ============================================
    pause
    exit /b 1
)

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

echo.
echo 正在安装AI推理相关的重依赖（PyTorch / torchvison / realesrgan 等）
echo 注意：这会显著增加下载与打包时间，并使打包体积大幅上升
python -m pip install torch torchvision basicsr realesrgan gfpgan facexlib --quiet
if errorlevel 1 (
    echo [警告] 安装部分AI依赖失败，打包可能无法包含AI功能，请手动安装 torch/torchvision
    echo 建议命令: python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
)
echo [完成] AI推理依赖安装（如果可用）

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

:: 自动清理旧的构建产物，避免残留影响打包
echo [INFO] 清理旧的 build/ 和 dist/ 目录...
echo [INFO] 尝试停止正在运行的应用进程以避免文件被占用...
taskkill /f /im TATool_MikuUI.exe >nul 2>&1
taskkill /f /im TATool_MikuUI.vshost.exe >nul 2>&1

:: 通过 WMIC 查找任何命令行中包含 TATool_MikuUI 或 dist 路径的进程并强制结束（若可用）
for /f "usebackq skip=1 tokens=*" %%P in (`wmic process where "CommandLine like '%%TATool_MikuUI%%' or CommandLine like '%%dist\\TATool_MikuUI%%'" get ProcessId 2^>nul`) do (
    for /f "tokens=1" %%I in ("%%P") do (
        if not "%%I"=="" (
            taskkill /pid %%I /f >nul 2>&1 || rem ignore
        )
    )
)

echo [INFO] 清理旧的 build/ 和 dist/ 目录...
set RETRY=0
:CLEAN_BUILD
if exist "build" (
    rd /s /q "build" >nul 2>&1
)
if exist "dist" (
    rd /s /q "dist" >nul 2>&1
)
if exist "build" goto CHECK_RETRY
if exist "dist" goto CHECK_RETRY
echo [OK] 清理完成
goto AFTER_CLEAN

:CHECK_RETRY
set /a RETRY+=1
if %RETRY% GEQ 6 (
    echo [ERROR] 无法删除 build/ 或 dist/ 目录，可能有文件被占用。
    echo [INFO] 正在尝试诊断占用该目录/文件的进程...

    set TARGET_DLL=dist\TATool_MikuUI\_internal\cv2\opencv_videoio_ffmpeg4120_64.dll
    if exist "%TARGET_DLL%" (
        echo [INFO] 检测到目标文件: %TARGET_DLL%
        where handle.exe >nul 2>&1
        if %errorlevel%==0 (
            echo [INFO] 使用 handle.exe 查找占用该文件的进程（需要管理员权限）...
            handle.exe "%CD%\%TARGET_DLL%" || echo [WARN] handle.exe 未能列出句柄或未以管理员运行
        ) else (
            echo [WARN] 未检测到 handle.exe。可从 Sysinternals 下载: https://learn.microsoft.com/sysinternals/downloads/handle
        )

        echo [INFO] 使用 PowerShell 尝试列出已加载该模块的进程（可能需要管理员权限）...
        powershell -NoProfile -Command "Get-Process | Where-Object { $_.Modules -ne $null -and ($_.Modules | Where-Object { $_.FileName -like '*opencv_videoio_ffmpeg4120_64.dll' }) } | Select-Object Id,ProcessName" 2>nul || echo [WARN] PowerShell 模块枚举失败（可能权限不足）
    ) else (
        echo [INFO] 未找到特定目标文件，列出 dist 下前 50 个文件以帮助诊断：
        dir /s /b dist | more
    )

    echo.
    echo 请关闭相关程序（例如已运行的 exe、IDE、或任何会加载 OpenCV/Torch 的进程），然后重试。
    pause
    exit /b 1
)
echo [WARN] 删除失败，等待并重试 (%RETRY%/6)...
timeout /t 2 >nul
goto CLEAN_BUILD

:AFTER_CLEAN


:: 步骤4：开始打包
echo ============================================
echo [步骤 4/4] 开始打包
echo ============================================
echo.
echo 正在打包，这需要5-10分钟...
echo 请耐心等待...
echo.

:: 如果检测到 models 目录，则通过 --add-data 将其包含进打包（Windows 下 src;dest）
set "EXTRA_PYINSTALLER_FLAG="
set "EXTRA_PYINSTALLER_VAL="
if %MODEL_COUNT% GTR 0 (
    set "EXTRA_PYINSTALLER_FLAG=--add-data"
    set "EXTRA_PYINSTALLER_VAL=models;models"
    echo [INFO] 将包含 models 目录到可执行文件
)

if defined EXTRA_PYINSTALLER_FLAG (
    echo [INFO] 使用 spec 文件进行打包 (包含 models/datas/binaries)
    python -m PyInstaller "%~dp0build_exe.spec" --clean --noconfirm
) else (
    python -m PyInstaller "%~dp0build_exe.spec" --clean --noconfirm
)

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
