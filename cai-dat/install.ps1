# Cài môi trường cho Studio Video Việt trên Windows (chế độ CPU).
# Chạy từ thư mục gốc repo:  powershell -ExecutionPolicy Bypass -File cai-dat\install.ps1
$ErrorActionPreference = "Stop"
$goc = Split-Path $PSScriptRoot -Parent
Set-Location $goc

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host "Chưa có ffmpeg. Cài bằng: winget install Gyan.FFmpeg  (rồi mở lại cửa sổ)"
}
$env:PYTHONUTF8 = "1"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
if (-not (Test-Path .venv)) {
    if (Get-Command py -ErrorAction SilentlyContinue) { py -3.11 -m venv .venv }
    elseif (Get-Command python -ErrorAction SilentlyContinue) { python -m venv .venv }
    else { throw "Cần Python 3.11: winget install Python.Python.3.11 (rồi mở lại cửa sổ)" }
}
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r skills\giong-doc\requirements.txt pillow numpy
Write-Host "Xong phần Python. Lần đọc giọng đầu tiên sẽ tải model VieNeu (vài GB)."

if (Get-Command npm -ErrorAction SilentlyContinue) {
    Push-Location dong-co\hoat-hinh; npm install; npx playwright install chromium; Pop-Location
} else {
    Write-Host "Chưa có Node 20+: bỏ qua xưởng hoạt hình. Cài bằng: winget install OpenJS.NodeJS.LTS"
}
.\.venv\Scripts\python.exe skills\bat-dau\scripts\kiem_tra.py
