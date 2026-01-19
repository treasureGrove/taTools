@echo off
chcp 65001 >nul
title UAsset 工具 - 快速启动

echo.
echo ========================================
echo   UAsset 工具 - 快速启动
echo ========================================
echo.
echo 选择操作:
echo.
echo   1. 启动主程序（推荐）
echo   2. 直接启动 FModel
echo   3. 下载/更新 FModel
echo   4. 退出
echo.
echo ========================================
echo.

set /p choice="请输入选项 (1-4): "

if "%choice%"=="1" goto main
if "%choice%"=="2" goto fmodel
if "%choice%"=="3" goto download
if "%choice%"=="4" goto end

echo 无效选项
pause
goto end

:main
echo.
echo 正在启动主程序...
python main.py
goto end

:fmodel
echo.
if exist "tools\FModel\FModel.exe" (
    echo 正在启动 FModel...
    start "" "tools\FModel\FModel.exe"
    echo.
    echo FModel 已启动！
    echo.
    echo 使用提示:
    echo 1. Directory → Add Undetected Game
    echo 2. 选择 UE 项目文件夹
    echo 3. 右键 .uasset → Export Raw Data (.json^)
    echo 4. 回到主程序打开 JSON 查看
) else (
    echo [错误] 未找到 FModel.exe
    echo 请先运行选项 3 下载 FModel
)
echo.
pause
goto end

:download
echo.
echo 正在下载 FModel...
python download_fmodel.py
pause
goto end

:end
