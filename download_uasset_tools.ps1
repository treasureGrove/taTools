# UAsset 工具下载脚本

Write-Host "正在下载 UAsset 解析工具..." -ForegroundColor Cyan

# 创建 libs 目录
$libsDir = "$PSScriptRoot\libs"
New-Item -ItemType Directory -Force -Path $libsDir | Out-Null

Write-Host "`n方案 1: UAssetAPI (Python 集成)" -ForegroundColor Yellow
Write-Host "正在下载 UAssetAPI.dll..."

try {
    $url = "https://github.com/atenfyr/UAssetAPI/releases/download/v1.0.8.0/UAssetAPI.dll"
    $output = "$libsDir\UAssetAPI.dll"
    
    # 使用 .NET WebClient（更稳定）
    $webClient = New-Object System.Net.WebClient
    $webClient.Headers.Add("User-Agent", "PowerShell")
    $webClient.DownloadFile($url, $output)
    
    if (Test-Path $output) {
        Write-Host "✓ UAssetAPI.dll 下载成功！" -ForegroundColor Green
        Write-Host "  位置: $output"
        Write-Host "  大小: $([math]::Round((Get-Item $output).Length / 1MB, 2)) MB"
    }
} catch {
    Write-Host "✗ 下载失败: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "`n请手动下载："
    Write-Host "1. 访问: https://github.com/atenfyr/UAssetAPI/releases" -ForegroundColor Cyan
    Write-Host "2. 下载最新的 UAssetAPI.dll"
    Write-Host "3. 放到: $libsDir"
}

Write-Host "`n=== 方案 2: FModel (推荐) ===" -ForegroundColor Yellow
Write-Host "FModel 是图形界面工具"
Write-Host "下载地址: https://fmodel.app/download" -ForegroundColor Cyan
Write-Host ""
Write-Host "步骤: 1.下载 2.运行 3.设置目录 4.导出文件"

Write-Host "`n完成！按任意键退出..." -ForegroundColor Gray
Read-Host
