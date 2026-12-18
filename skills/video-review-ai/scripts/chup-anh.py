#!/usr/bin/env python3
"""Chụp ảnh trang web để làm bằng chứng trong video, và ghi lại vị trí chữ để vẽ khung nhấn mạnh.

Cách dùng:
    python chup-anh.py <url> <file.png> [--rong 1080] [--cao 1350] [--tim "26.3k" --tim "Star"] [--cuon 0]
    python chup-anh.py --danh-sach chup.txt --thu-muc anh/
        (mỗi dòng trong chup.txt: <url> <file.png> [rộng cao] [| chữ cần tìm | chữ khác])

Cần: pip install playwright, rồi: python -m playwright install chromium
Kết quả: file.png và file.png.json (vị trí các chữ đã tìm, tính theo điểm ảnh của file.png).
Trong kịch bản, cảnh "anh" ghi "khung_chu": "26.3k" để vẽ khung quanh đúng chữ đó.
"""
import argparse
import json
import os
import sys
from pathlib import Path

JS_TIM = """
(chuoi) => {
  const kq = {};
  const di = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const nut = [];
  while (di.nextNode()) nut.push(di.currentNode);
  for (const c of chuoi) {
    for (const n of nut) {
      const i = n.textContent.indexOf(c);
      if (i < 0) continue;
      const r = document.createRange();
      r.setStart(n, i); r.setEnd(n, i + c.length);
      const b = r.getBoundingClientRect();
      if (b.width < 1 || b.height < 1) continue;
      if (b.bottom < 0 || b.top > window.innerHeight || b.right < 0 || b.left > window.innerWidth) continue;
      kq[c] = [b.left, b.top, b.width, b.height];
      break;
    }
  }
  return kq;
}
"""


def chup(trang, url, ra: Path, rong, cao, tim, cuon, ti_le):
    trang.set_viewport_size({"width": rong // ti_le, "height": cao // ti_le})
    try:
        trang.goto(url, wait_until="networkidle", timeout=45000)
    except Exception:
        trang.goto(url, wait_until="load", timeout=45000)
    trang.wait_for_timeout(800)
    if cuon:
        trang.mouse.wheel(0, cuon / ti_le)
        trang.wait_for_timeout(600)
    ra.parent.mkdir(parents=True, exist_ok=True)
    trang.screenshot(path=str(ra))
    khung = {}
    if tim:
        for k, (x, y, w, h) in trang.evaluate(JS_TIM, tim).items():
            khung[k] = [round(x * ti_le), round(y * ti_le), round(w * ti_le), round(h * ti_le)]
    Path(str(ra) + ".json").write_text(json.dumps({"url": url, "khung": khung}, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
    thieu = [c for c in tim if c not in khung]
    print(f"Đã chụp {ra}" + (f" (không thấy trên màn hình: {', '.join(thieu)})" if thieu else ""))


def main():
    ap = argparse.ArgumentParser(description="Chụp ảnh trang web cho video")
    ap.add_argument("url", nargs="?")
    ap.add_argument("ra", nargs="?")
    ap.add_argument("--rong", type=int, default=1080)
    ap.add_argument("--cao", type=int, default=1350)
    ap.add_argument("--tim", action="append", default=[], help="chữ cần ghi vị trí (dùng nhiều lần được)")
    ap.add_argument("--cuon", type=int, default=0, help="cuộn xuống bao nhiêu điểm ảnh trước khi chụp")
    ap.add_argument("--danh-sach", help="file danh sách cần chụp")
    ap.add_argument("--thu-muc", default=".", help="thư mục lưu ảnh khi dùng --danh-sach")
    ap.add_argument("--toi", action="store_true", help="chụp ở chế độ tối của trang")
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Thiếu Playwright. Cài: pip install playwright  rồi  python -m playwright install chromium")

    viec = []
    if a.danh_sach:
        for dong in Path(a.danh_sach).read_text(encoding="utf-8").splitlines():
            dong = dong.strip()
            if not dong or dong.startswith("#"):
                continue
            phan = [p.strip() for p in dong.split("|")]
            dau = phan[0].split()
            rong, cao = (int(dau[2]), int(dau[3])) if len(dau) >= 4 else (a.rong, a.cao)
            viec.append((dau[0], Path(a.thu_muc) / dau[1], rong, cao, [p for p in phan[1:] if p]))
    elif a.url and a.ra:
        viec.append((a.url, Path(a.ra), a.rong, a.cao, a.tim))
    else:
        ap.error("cần <url> <file.png> hoặc --danh-sach")

    ti_le = 2
    with sync_playwright() as pw:
        tuy_chon = {}
        if os.environ.get("CHROMIUM_PATH"):
            tuy_chon["executable_path"] = os.environ["CHROMIUM_PATH"]
        trinh = pw.chromium.launch(**tuy_chon)
        ngu_canh = trinh.new_context(device_scale_factor=ti_le, color_scheme="dark" if a.toi else "light",
                                     locale="vi-VN")
        trang = ngu_canh.new_page()
        for url, ra, rong, cao, tim in viec:
            try:
                chup(trang, url, ra, rong, cao, tim, a.cuon, ti_le)
            except Exception as e:  # một trang hỏng thì chụp tiếp trang khác
                print(f"Không chụp được {url}: {e}")
        trinh.close()


if __name__ == "__main__":
    main()
