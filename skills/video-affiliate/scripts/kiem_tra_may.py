#!/usr/bin/env python3
"""Kiểm tra máy đã đủ phần mềm để dựng video chưa, và in lệnh cài cho phần còn thiếu."""
import importlib.util
import platform
import shutil
import sys
from pathlib import Path

WIN = platform.system() == "Windows"
MAC = platform.system() == "Darwin"
thieu = []


def bao(ok, ten, cach_cai=None):
    print(f"  {'✓' if ok else '✗'} {ten}")
    if not ok and cach_cai:
        thieu.append((ten, cach_cai))


print("Kiểm tra máy:")
bao(sys.version_info >= (3, 9), f"Python {platform.python_version()} (cần 3.9 trở lên)",
    "winget install Python.Python.3.12" if WIN else ("brew install python" if MAC else "sudo apt install python3"))
co_ffmpeg = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
bao(co_ffmpeg, "ffmpeg", "winget install Gyan.FFmpeg  (cài xong đóng và mở lại cửa sổ lệnh)" if WIN
    else ("brew install ffmpeg" if MAC else "sudo apt install ffmpeg"))
bao(importlib.util.find_spec("PIL") is not None, "Pillow (vẽ chữ, ảnh bìa)", f'"{sys.executable}" -m pip install pillow')
phong = Path(__file__).resolve().parent.parent / "phong-chu" / "BeVietnamPro-ExtraBold.ttf"
bao(phong.exists(), "Phông chữ Be Vietnam Pro", "Tải lại skill, thư mục phong-chu/ bị thiếu")
co_edge = importlib.util.find_spec("edge_tts") is not None
print(f"  {'✓' if co_edge else '·'} edge-tts (tuỳ chọn, chỉ cần khi chọn giọng \"edge-tts\")")

if thieu:
    print("\nCòn thiếu. Chạy lần lượt các lệnh sau:")
    for ten, lenh in thieu:
        print(f"  [{ten}]  {lenh}")
    sys.exit(1)
print("\nMáy đã sẵn sàng.")
