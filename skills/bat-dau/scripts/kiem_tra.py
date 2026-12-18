#!/usr/bin/env python3
"""Kiểm tra máy cho cả bộ skill Video Tiếng Việt và in lệnh cài cho phần còn thiếu.

Chạy:  python kiem_tra.py          (chỉ kiểm tra)
       python kiem_tra.py --cai    (tự cài các gói Python còn thiếu bằng pip)
"""
import importlib.util
import platform
import shutil
import subprocess
import sys
from pathlib import Path

WIN = platform.system() == "Windows"
MAC = platform.system() == "Darwin"
BO = Path(__file__).resolve().parents[2]  # thư mục skills/
thieu, goi_pip = [], []


def bao(ok, ten, cach_cai=None, pip=None, tuy_chon=False):
    dau = "✓" if ok else ("·" if tuy_chon else "✗")
    print(f"  {dau} {ten}")
    if not ok and not tuy_chon:
        if pip:
            goi_pip.append(pip)
        if cach_cai:
            thieu.append((ten, cach_cai))


print(f"Máy: {platform.system()} {platform.release()}, Python {platform.python_version()}\n")
print("Bắt buộc:")
bao(sys.version_info >= (3, 10), "Python 3.10 trở lên",
    "winget install Python.Python.3.12" if WIN else ("brew install python@3.12" if MAC else "sudo apt install python3"))
bao(bool(shutil.which("ffmpeg") and shutil.which("ffprobe")), "ffmpeg (ghép video, âm thanh)",
    "winget install Gyan.FFmpeg   (cài xong đóng và mở lại cửa sổ lệnh / Claude Code)" if WIN
    else ("brew install ffmpeg" if MAC else "sudo apt install ffmpeg"))
bao(importlib.util.find_spec("PIL") is not None, "Pillow (vẽ chữ, ảnh bìa)",
    f'"{sys.executable}" -m pip install "Pillow>=10"', pip="Pillow>=10")
for ten in ["video-affiliate", "video-review-ai", "giong-doc", "phong-cach-video"]:
    bao((BO / ten / "SKILL.md").is_file(), f"Skill {ten}", "Cài lại bộ skill (thiếu thư mục)")
bao((BO / "phong-cach-video" / "phong-chu").is_dir(), "Phông chữ tiếng Việt", "Cài lại bộ skill (thiếu phong-chu/)")

print("\nGiọng đọc (nên có):")
co_vieneu = importlib.util.find_spec("vieneu") is not None
bao(co_vieneu, "VieNeu-TTS (giọng đọc tiếng Việt offline, ~1–2 GB lần đầu)",
    f'"{sys.executable}" -m pip install -r "{BO / "giong-doc" / "requirements.txt"}"', pip="vieneu>=3.8.0")

print("\nTuỳ chọn:")
bao(importlib.util.find_spec("playwright") is not None, "Playwright (tự chụp ảnh màn hình web cho video review)",
    tuy_chon=True)

if "--cai" in sys.argv and goi_pip:
    print("\nĐang cài gói Python còn thiếu:", ", ".join(goi_pip))
    r = subprocess.run([sys.executable, "-m", "pip", "install", *goi_pip])
    if r.returncode == 0:
        print("Cài xong. Chạy lại lệnh kiểm tra để chắc chắn.")
    sys.exit(r.returncode)

if thieu:
    print("\nCòn thiếu. Chạy lần lượt:")
    for ten, lenh in thieu:
        print(f"  [{ten}]  {lenh}")
    sys.exit(1)
print("\nMáy đã sẵn sàng. Thử: \"làm video affiliate\" hoặc \"làm video review công cụ AI\".")
