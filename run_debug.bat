@echo off
chcp 65001 >nul
if not exist "dist\TATool_MikuUI\TATool_MikuUI.exe" (
  echo [错误] 未找到 dist\TATool_MikuUI\TATool_MikuUI.exe，请先运行 build_scripts\build.bat 打包。
  pause
  exit /b 1
)






pauseecho 程序已退出，日志保存在: %LOGFILE%"%~dp0dist\TATool_MikuUI\TATool_MikuUI.exe" > "%LOGFILE%" 2>&1
nrem 以阻塞方式运行 exe，并把 stdout/stderr 重定向到日志文件nset LOGFILE=%~dp0dist\TATool_MikuUI\run.log
necho ===== Run %DATE% %TIME% =====> "%LOGFILE%"