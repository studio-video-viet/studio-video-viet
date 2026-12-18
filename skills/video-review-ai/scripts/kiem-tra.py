#!/usr/bin/env python3
"""Kiểm tra máy đã đủ công cụ để dựng video chưa."""
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

ok = True


def dong(ten, dat, goi_y=""):
    global ok
    print(f"[{'OK' if dat else 'THIẾU'}] {ten}" + ("" if dat else f"  ->  {goi_y}"))
    ok = ok and dat


dong(f"Python {sys.version.split()[0]}", sys.version_info >= (3, 9), "cài Python 3.9 trở lên")
try:
    import PIL  # noqa: F401
    dong("Pillow", True)
except ImportError:
    dong("Pillow", False, "pip install pillow")
dong("ffmpeg", bool(shutil.which("ffmpeg")), "xem references/cai-dat.md")
dong("ffprobe", bool(shutil.which("ffprobe")), "đi kèm ffmpeg")
try:
    import playwright  # noqa: F401
    print("[OK] Playwright (chụp ảnh trang web)")
except ImportError:
    print("[--] Chưa có Playwright: không tự chụp ảnh được (pip install playwright; python -m playwright install chromium)")

ch = None
for d in [Path.cwd(), *Path.cwd().parents]:
    if (d / "tiktok-studio" / "cau-hinh.json").is_file():
        ch = d / "tiktok-studio" / "cau-hinh.json"
        break
if ch:
    print(f"[OK] Cấu hình: {ch}")
    cfg = json.loads(ch.read_text(encoding="utf-8"))
    g = cfg.get("giong") or {}
    lenh = (g.get("lenh") or "").strip()
    if g.get("kieu") == "voice-skill":
        script = Path(os.path.expanduser(g["script"])) if g.get("script") else None
        if not script:
            cung_bo = Path(__file__).resolve().parents[2] / "giong-doc" / "scripts" / "doc_giong.py"
            script = cung_bo if cung_bo.is_file() else None
        if not script:
            goc = Path.home() / ".claude" / "skills"
            ds = sorted(goc.glob("*/scripts/doc_giong.py")) if goc.is_dir() else []
            script = ds[0] if ds else None
        dong("Skill giọng đọc (doc_giong.py)", bool(script and script.is_file()),
             "xem skills/giong-doc trong repo này")
    elif lenh:
        chuong_trinh = shlex.split(lenh, posix=(os.name != "nt"))[0]
        dong(f"Giọng đọc: {chuong_trinh}", bool(shutil.which(chuong_trinh)), "cài công cụ đọc, xem references/cai-dat.md")
    else:
        print("[--] Chưa đặt giọng đọc (video sẽ không có lời đọc)")
else:
    print("[--] Chưa có tiktok-studio/cau-hinh.json, cần chạy bước thiết lập")

sys.exit(0 if ok else 1)
