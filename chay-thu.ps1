# Chạy thử: dựng 1 video mẫu (cốc giữ nhiệt) để kiểm tra máy đã cài đủ.
# Dùng:  powershell -ExecutionPolicy Bypass -File chay-thu.ps1
$ErrorActionPreference = "Stop"
$env:PYTHONUTF8 = "1"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$goc = $PSScriptRoot
$py = if ($env:PY) { $env:PY } elseif (Test-Path "$goc\.venv\Scripts\python.exe") { "$goc\.venv\Scripts\python.exe" } else { "python" }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { throw "Chưa có ffmpeg. Chạy cai-dat\install.ps1 trước." }

$vd = "$goc\dong-co\video-ban-hang"
& $py "$vd\vi-du\tao_anh_demo.py"
if ($LASTEXITCODE) { throw "Lỗi khi vẽ ảnh mẫu" }
Write-Host "Đang đọc giọng và dựng video (lần đầu tải model giọng, có thể mất vài phút)..."
& $py "$vd\lam_video.py" "$vd\vi-du\demo" --buoc tat-ca --doc-giong "$goc\skills\giong-doc\scripts\doc_giong.py"
if ($LASTEXITCODE) { throw "Dựng video lỗi, xem thông báo ở trên" }
Write-Host "`nXong. Mở video: $vd\vi-du\demo\demo-coc-giu-nhiet-review.mp4"
