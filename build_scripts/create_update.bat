@echo off
chcp 65001 >nul
echo ========================================
echo   TATool 更新包创建工具
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python
    pause
    exit /b 1
)

REM 运行创建脚本
python create_update_package.py %*

pause
