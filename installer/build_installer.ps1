# Build script: creates single EXE with PyInstaller and optionally compiles Inno Setup installer
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $project
$python = Join-Path $project ".\.venv\Scripts\python.exe"
if (-Not (Test-Path $python)) {
    Write-Host "Warning: venv python not found at $python. Using system python."
    $python = "python"
}
& $python -m pip install --upgrade pip
& $python -m pip install pyinstaller
if (Test-Path "requirements.txt") { & $python -m pip install -r "requirements.txt" }
& $python -m PyInstaller --onefile --name taTools ..\main.py
if (Get-Command "ISCC.exe" -ErrorAction SilentlyContinue) {
    & "ISCC.exe" "taTools_installer.iss"
} else {
    Write-Host "Inno Setup compiler (ISCC.exe) not found. Please install Inno Setup and run ISCC on taTools_installer.iss manually." 
}
Pop-Location
