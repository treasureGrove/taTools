# -*- coding: utf-8 -*-
# UAsset Tool Downloader

Write-Host "Downloading UAsset Tools..." -ForegroundColor Cyan

# Create libs directory
$libsDir = Join-Path $PSScriptRoot "libs"
New-Item -ItemType Directory -Force -Path $libsDir | Out-Null

Write-Host "`nOption 1: UAssetAPI (Python Integration)" -ForegroundColor Yellow

try {
    $url = "https://github.com/atenfyr/UAssetAPI/releases/download/v1.0.8.0/UAssetAPI.dll"
    $output = Join-Path $libsDir "UAssetAPI.dll"
    
    $webClient = New-Object System.Net.WebClient
    $webClient.Headers.Add("User-Agent", "PowerShell")
    $webClient.DownloadFile($url, $output)
    
    if (Test-Path $output) {
        $size = [math]::Round((Get-Item $output).Length / 1MB, 2)
        Write-Host "SUCCESS: UAssetAPI.dll downloaded!" -ForegroundColor Green
        Write-Host "Location: $output"
        Write-Host "Size: $size MB"
    }
}
catch {
    Write-Host "FAILED: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "`nManual download:"
    Write-Host "1. Visit: https://github.com/atenfyr/UAssetAPI/releases"
    Write-Host "2. Download UAssetAPI.dll"
    Write-Host "3. Save to: $libsDir"
}

Write-Host "`nOption 2: FModel (Recommended)" -ForegroundColor Yellow
Write-Host "Download: https://fmodel.app/download" -ForegroundColor Cyan
Write-Host "FModel is a GUI tool with complete support"

Read-Host "`nPress Enter to continue"
