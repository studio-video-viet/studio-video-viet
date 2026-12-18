#!/usr/bin/env python3
"""Dựng video review TikTok Shop 9:16 từ ảnh chụp sản phẩm + giọng đọc.

Dùng:
  python lam_video.py <thu-muc-du-an> [--buoc giong|dung|bia|tat-ca] [--doc-giong <duong-dan doc_giong.py>]

Thư mục dự án cần:
  anh/            ảnh chụp màn hình TikTok Shop (1080x2340)
  canh.json       danh sách cảnh (xem AGENTS.md)
Kết quả:
  giong/          canh-01.wav ... ket.wav (VieNeu)
  <ten>-review.mp4, <ten>-bia.jpg
"""
import argparse, json, os, shutil, subprocess, sys, glob
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
ZONE_TOP, ZONE_BOT = 470, 1540          # vùng đặt ảnh sản phẩm
ZOOM = 0.04                              # zoom tối đa 4% mỗi cảnh

FONT_CANDIDATES = {
    "Black": ["C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/arialbd.ttf"],
    "ExtraBold": ["C:/Windows/Fonts/seguisb.ttf", "C:/Windows/Fonts/arialbd.ttf"],
    "Bold": ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"],
}

def font(weight, size):
    for p in FONT_CANDIDATES[weight]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    c = [p for p in glob.glob("/usr/share/fonts/**/Inter*.*", recursive=True)
         if weight in os.path.basename(p) and "Display" not in p and "Italic" not in p]
    if c:
        return ImageFont.truetype(sorted(c, key=len)[0], size)
    raise SystemExit("Không tìm thấy font đậm có tiếng Việt")

def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        x = (cur + " " + w).strip()
        if d.textlength(x, font=f) <= maxw:
            cur = x
        else:
            out.append(cur); cur = w
    out.append(cur)
    return out

def doc(da):
    return json.loads((da / "canh.json").read_text(encoding="utf-8"))

# ---------- 1. giọng đọc ----------
def buoc_giong(da, cfg, doc_giong):
    canh = cfg["canh"]
    kb = {"giong": {"kieu": "voice-skill", "ten_giong": cfg.get("giong", "hai-dang"),
                    "toc_do": cfg.get("toc_do", 1.1)},
          "canh": [{"loi": c.get("doc", c["loi"])} for c in canh[:-1]],
          "ket": {"loi": canh[-1].get("doc", canh[-1]["loi"])}}
    (da / "kich-ban.json").write_text(json.dumps(kb, ensure_ascii=False, indent=1), encoding="utf-8")
    subprocess.run([sys.executable, doc_giong, str(da), "--giong", kb["giong"]["ten_giong"],
                    "--toc-do", str(kb["giong"]["toc_do"]), "--timing"], check=True)

def file_giong(da, n):
    names = [f"canh-{i:02d}" for i in range(1, n)] + ["ket"]
    out = []
    for nm in names:
        for ext in (".wav", ".flac"):
            p = da / "giong" / (nm + ext)
            if p.exists():
                out.append(p); break
        else:
            raise SystemExit(f"Thiếu file giọng {nm}.wav")
    return out

def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())

# ---------- 2. lớp hình ----------
def lop(da, i, c):
    im = Image.open(da / "anh" / c["anh"]).convert("RGB")
    x0, y0, x1, y1 = c.get("cat", [0, 609, 1080, 1689])
    p = im.crop((x0, y0, x1, y1))
    pw = 1000
    p = p.resize((pw, int(p.height * pw / p.width)), Image.LANCZOS)
    sm = p.resize((270, int(p.height * 270 / pw))).filter(ImageFilter.GaussianBlur(12))
    bg = sm.resize((W, H)).point(lambda v: int(v * 0.55 + 90))
    d = ImageDraw.Draw(bg, "RGBA")
    mau = c.get("mau_chu", "#5a2d0c")
    ft = font("Black", 84); y = 150
    for L in wrap(d, c["tieu_de"], ft, 980):
        tw = d.textlength(L, font=ft)
        d.text(((W - tw) / 2, y), L, font=ft, fill=mau, stroke_width=10, stroke_fill="white"); y += 100
    if c.get("phu_de"):
        fs = font("ExtraBold", 54); tw = d.textlength(c["phu_de"], font=fs)
        d.rounded_rectangle(((W - tw) / 2 - 30, y + 10, (W + tw) / 2 + 30, y + 100), 45, fill="#e8445a")
        d.text(((W - tw) / 2, y + 22), c["phu_de"], font=fs, fill="white")
    fb = font("Bold", 50); L = wrap(d, c["loi"], fb, 940); by = 1560
    d.rounded_rectangle((40, by, W - 40, by + len(L) * 66 + 50), 30, fill=(0, 0, 0, 150))
    yy = by + 25
    for l in L:
        tw = d.textlength(l, font=fb); d.text(((W - tw) / 2, yy), l, font=fb, fill="white"); yy += 66
    return bg, p

def khung(bg, p, D):
    """Zoom mượt dưới điểm ảnh (affine BICUBIC), không rung."""
    pw, ph = p.size
    y = (ZONE_TOP + ZONE_BOT) // 2 - ph // 2
    N = int(D * FPS) + 1
    for f in range(N):
        t = f / max(N - 1, 1)
        t = t * t * (3 - 2 * t) * 0.5 + t * 0.5
        a = 1 / (1 + ZOOM * t); cx, cy = pw / 2, ph / 2
        fr = p.transform((pw, ph), Image.AFFINE, (a, 0, cx - a * cx, 0, a, cy - a * cy),
                         resample=Image.BICUBIC)
        c = bg.copy(); c.paste(fr, (40, y))
        yield c.tobytes()

# ---------- 3. dựng ----------
def buoc_dung(da, cfg):
    canh = cfg["canh"]; gs = file_giong(da, len(canh))
    tmp = da / "_tam"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    lst = []
    for i, (c, g) in enumerate(zip(canh, gs)):
        D = round(dur(g) + 0.3, 3)
        bg, p = lop(da, i, c)
        seg = tmp / f"{i}.mp4"
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(g), "-filter_complex",
            f"[0:v]format=yuv420p[v];[1:a]apad,atrim=0:{D},aresample=48000,aformat=channel_layouts=stereo[a]",
            "-map", "[v]", "-map", "[a]", "-t", str(D), "-c:v", "libx264", "-preset", "medium",
            "-crf", "19", "-c:a", "aac", "-b:a", "160k", str(seg)], stdin=subprocess.PIPE)
        for fr in khung(bg, p, D):
            pr.stdin.write(fr)
        pr.stdin.close(); pr.wait()
        if pr.returncode: raise SystemExit("ffmpeg lỗi ở cảnh %d" % (i + 1))
        lst.append(f"file '{seg.name}'")
        print(f"cảnh {i+1}/{len(canh)}: {D}s")
    (tmp / "list.txt").write_text("\n".join(lst), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
                    "-c", "copy", str(tmp / "all.mp4")], check=True)
    T = dur(tmp / "all.mp4"); ra = da / f"{cfg['ten']}-review.mp4"
    nhac = cfg.get("nhac_nen")
    if nhac and Path(nhac).exists():
        fc = (f"[1:a]volume=0.12,afade=out:st={T-1.5:.2f}:d=1.5[m];"
              "[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "all.mp4"), "-stream_loop", "-1", "-i", nhac,
               "-filter_complex", fc]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "all.mp4"), "-filter_complex",
               "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"]
    subprocess.run(cmd + ["-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                          "-t", str(T), "-movflags", "+faststart", str(ra)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("XONG:", ra, f"{T:.1f}s", f"{ra.stat().st_size/1e6:.1f}MB")

# ---------- 4. bìa ----------
def buoc_bia(da, cfg):
    b = cfg["bia"]; c0 = cfg["canh"][0]
    im = Image.open(da / "anh" / b.get("anh", c0["anh"])).convert("RGB").crop(tuple(b.get("cat", c0.get("cat", [0, 609, 1080, 1689]))))
    bg = im.resize((270, 270)).filter(ImageFilter.GaussianBlur(10)).resize((W, H)).point(lambda v: int(v * 0.5 + 95))
    bg.paste(im.resize((1040, int(im.height * 1040 / im.width))), (20, 560))
    d = ImageDraw.Draw(bg, "RGBA"); mau = b.get("mau_chu", "#5a2d0c")
    def ctext(t, y, f, sw):
        while d.textlength(t, font=f) > 1020: f = font("Black", f.size - 4)
        tw = d.textlength(t, font=f); d.text(((W - tw) / 2, y), t, font=f, fill=mau, stroke_width=sw, stroke_fill="white")
    ctext(b["dong_1"], 150, font("Black", 104), 12)
    ctext(b["dong_2"], 300, font("ExtraBold", 70), 8)
    f = font("Black", 64); t = b["nhan_do"]; tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 36, 420, (W + tw) / 2 + 36, 520), 50, fill="#e8445a")
    d.text(((W - tw) / 2, 432), t, font=f, fill="white")
    f = font("Black", 70); t = b["nhan_duoi"]; tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 40, 1650, (W + tw) / 2 + 40, 1770), 60, fill=mau)
    d.text(((W - tw) / 2, 1667), t, font=f, fill="#ffe08a")
    ra = da / f"{cfg['ten']}-bia.jpg"; bg.save(ra, quality=92); print("BÌA:", ra)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("du_an"); ap.add_argument("--buoc", default="tat-ca")
    ap.add_argument("--doc-giong", default=os.environ.get("DOC_GIONG", ""))
    a = ap.parse_args(); da = Path(a.du_an).resolve(); cfg = doc(da)
    if a.buoc in ("giong", "tat-ca"):
        if not a.doc_giong: raise SystemExit("Cần --doc-giong <đường dẫn doc_giong.py>")
        buoc_giong(da, cfg, a.doc_giong)
    if a.buoc in ("bia", "tat-ca"): buoc_bia(da, cfg)
    if a.buoc in ("dung", "tat-ca"): buoc_dung(da, cfg)

if __name__ == "__main__":
    main()
