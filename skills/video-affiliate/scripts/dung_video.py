#!/usr/bin/env python3
"""
Dựng video dọc 9:16 (YouTube Shorts, Facebook Reels) từ một thư mục dự án.

    python dung_video.py <thu-muc-du-an> [--cau-hinh duong/dan/cau-hinh-affiliate.json] [--khong-giong]

Thư mục dự án cần có:
    kich-ban.json      kịch bản (xem mau/kich-ban.mau.json)
    ảnh / clip thật    tên file khai báo trong kich-ban.json
    nhac.mp3           tuỳ chọn, nhạc bạn có quyền dùng

Kết quả trong <thu-muc-du-an>/xuat/:
    <ten>.mp4          1080x1920, 30 fps
    <ten>-bia.jpg      ảnh bìa 1080x1920
    dang-bai.txt       tiêu đề, mô tả, bình luận ghim cho từng nền tảng

Giọng đọc: đặt sẵn file trong <thu-muc-du-an>/giong/ (canh-01.wav, canh-02.wav, ..., ket.wav),
tạo bằng skill giọng đọc skills/giong-doc trong repo này hoặc tự thu.
Thiếu file thì cảnh đó không có giọng. Cấu hình "giong": {"kieu": "edge-tts"} để dùng edge-tts làm dự phòng.

Cần: Python 3.9+, ffmpeg, Pillow.
"""
import argparse
import asyncio
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SKILL_DIR = Path(__file__).resolve().parent.parent
FONT_DIR = SKILL_DIR / "phong-chu"
F_XBOLD = FONT_DIR / "BeVietnamPro-ExtraBold.ttf"
F_BOLD = FONT_DIR / "BeVietnamPro-Bold.ttf"
F_MED = FONT_DIR / "BeVietnamPro-Medium.ttf"
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
TEN_CAU_HINH = "cau-hinh-affiliate.json"

MAC_DINH = {
    "kenh": {"ten_hien_thi": "", "nen_tang": ["youtube", "facebook"]},
    "giong": {"kieu": "voice-skill"},
    "giao_dien": {"mau_chinh": "#2563EB", "mau_nut": "#FFD400", "nhan_bia": "REVIEW THẬT"},
    "cach_gan_link": ["nut-tren-video", "binh-luan-ghim"],
    "chu_nut_link": "Link ở bình luận ghim",
    "cong_khai": "Mình có nhận hoa hồng nhỏ nếu bạn mua qua link",
    "nhac_nen": None,
    "am_luong_nhac": 0.12,
}


# ------------------------------------------------------------------ tiện ích
def chay(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"\n[LỖI] {' '.join(map(str, cmd[:6]))} ...\n{r.stderr[-1500:]}")
    return r


def do_dai(path):
    r = chay(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(r.stdout.strip() or 0)


def co_tieng(path):
    r = chay(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path])
    return bool(r.stdout.strip())


def mau(h, mac_dinh=(37, 99, 235)):
    h = (h or "").lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if len(h) == 6 else mac_dinh


def sach(text):
    """Bỏ emoji (Pillow không vẽ emoji màu) và khoảng trắng thừa."""
    text = re.sub(r"[\U00010000-\U0010FFFF☀-➿️‍]", "", text or "")
    return re.sub(r"\s+", " ", text).strip()


def phong(path, size):
    return ImageFont.truetype(str(path), size)


def xuong_dong(text, f, rong):
    dong, cur = [], ""
    for w in text.split():
        t = f"{cur} {w}".strip()
        if f.getlength(t) <= rong or not cur:
            cur = t
        else:
            dong.append(cur)
            cur = w
    if cur:
        dong.append(cur)
    return dong


def ve_khoi(d, dong, f, cx, y, fill, vien=0, mau_vien=(0, 0, 0), hop=None, pad=(34, 22), bo=28):
    lh = int(f.size * 1.2)
    if hop and dong:
        wmax = max(f.getlength(l) for l in dong)
        d.rounded_rectangle([cx - wmax / 2 - pad[0], y - pad[1], cx + wmax / 2 + pad[0], y + lh * len(dong) + pad[1] - (lh - f.size)],
                            radius=bo, fill=hop)
    for i, l in enumerate(dong):
        d.text((cx, y + i * lh), l, font=f, fill=fill, anchor="ma", stroke_width=vien, stroke_fill=mau_vien)
    return y + lh * len(dong)


def chia_cau(text, toi_da=42):
    """Chia lời đọc thành từng đoạn phụ đề ngắn."""
    text = sach(text)
    if not text:
        return []
    manh = re.split(r"(?<=[,.!?;:])\s+", text)
    ra = []
    for m in manh:
        cur = ""
        for w in m.split():
            t = f"{cur} {w}".strip()
            if len(t) > toi_da and cur:
                ra.append(cur)
                cur = w
            else:
                cur = t
        if cur:
            ra.append(cur)
    return ra


# ------------------------------------------------------------------ đồ hoạ
def nut_link(d, text, mau_nut, cy=1300):
    f = phong(F_XBOLD, 46)
    t = sach(text)
    s = 20
    w = f.getlength(t) + 2 * (s * 2 + 34) + 30
    x0, x1 = W / 2 - w / 2, W / 2 + w / 2
    d.rounded_rectangle([x0 + 4, cy - 38, x1 + 4, cy + 50], radius=44, fill=(0, 0, 0, 110))
    d.rounded_rectangle([x0, cy - 44, x1, cy + 44], radius=44, fill=(*mau_nut, 255))
    d.text((W / 2, cy), t, font=f, fill=(20, 20, 20), anchor="mm")
    for cx in (x0 + 34 + s, x1 - 34 - s):
        d.polygon([(cx - s, cy - s * 0.6), (cx + s, cy - s * 0.6), (cx, cy + s * 0.75)], fill=(20, 20, 20))


def lop_chu(path, tieu_de=None, mau_chinh=(37, 99, 235), kenh=None, nut=None, mau_nut=(255, 212, 0), ghi_chu=None):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kenh:
        d.text((60, 90), sach(kenh), font=phong(F_BOLD, 34), fill=(255, 255, 255, 230), stroke_width=3, stroke_fill=(0, 0, 0, 160))
    if tieu_de:
        f = phong(F_XBOLD, 74)
        ve_khoi(d, xuong_dong(sach(tieu_de), f, W - 200), f, W / 2, 300, (255, 255, 255), hop=(*mau_chinh, 238))
    if nut:
        nut_link(d, nut, mau_nut)
    if ghi_chu:
        f = phong(F_MED, 30)
        ve_khoi(d, xuong_dong(sach(ghi_chu), f, W - 160), f, W / 2, 1760, (255, 255, 255, 235), vien=3, mau_vien=(0, 0, 0, 200))
    img.save(path)


def lop_phu_de(path, text):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = phong(F_BOLD, 56)
    ve_khoi(d, xuong_dong(text, f, W - 160)[:3], f, W / 2, 1420, (255, 255, 255), vien=7)
    img.save(path)


def nen_mo(anh):
    nen = anh.copy()
    ti = max(W / nen.width, H / nen.height)
    nen = nen.resize((int(nen.width * ti) + 1, int(nen.height * ti) + 1))
    x, y = (nen.width - W) // 2, (nen.height - H) // 2
    nen = nen.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(40))
    return Image.blend(nen, Image.new("RGB", (W, H), (0, 0, 0)), 0.25)


def anh_khung_doc(src, dst):
    """Ảnh bất kỳ tỉ lệ → khung 1080x1920: nền mờ + ảnh giữa."""
    anh = Image.open(src).convert("RGB")
    nen = nen_mo(anh)
    ti = min(W / anh.width, H * 0.62 / anh.height)
    if anh.width / anh.height <= W / H + 0.05:  # ảnh dọc sẵn thì phủ kín
        ti = max(W / anh.width, H / anh.height)
    fg = anh.resize((int(anh.width * ti), int(anh.height * ti)))
    nen.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    nen.save(dst, quality=93)


def ve_bia(src, dst, tieu_de, nhan, kenh, mau_chinh):
    anh = Image.open(src).convert("RGB")
    nen = nen_mo(anh)
    ti = min((W - 120) / anh.width, 1000 / anh.height)
    fg = anh.resize((int(anh.width * ti), int(anh.height * ti)))
    khung = Image.new("RGB", (fg.width + 24, fg.height + 24), (255, 255, 255))
    khung.paste(fg, (12, 12))
    nen.paste(khung, ((W - khung.width) // 2, 760))
    d = ImageDraw.Draw(nen, "RGBA")
    f = phong(F_XBOLD, 104)
    dong = xuong_dong(sach(tieu_de).upper(), f, W - 140)[:3]
    ve_khoi(d, dong, f, W / 2, 250, (255, 255, 255), hop=(*mau_chinh, 245), pad=(40, 30), bo=36)
    if nhan:
        fn = phong(F_XBOLD, 44)
        t = sach(nhan)
        tw = fn.getlength(t)
        d.rounded_rectangle([W / 2 - tw / 2 - 30, 120, W / 2 + tw / 2 + 30, 190], radius=35, fill=(255, 255, 255, 240))
        d.text((W / 2, 155), t, font=fn, fill=mau_chinh, anchor="mm")
    if kenh:
        d.text((W / 2, 1830), sach(kenh), font=phong(F_BOLD, 40), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    nen.save(dst, quality=92)


# ------------------------------------------------------------------ giọng
async def _tts(text, giong, toc_do, out):
    import edge_tts
    await edge_tts.Communicate(text, giong, rate=toc_do).save(str(out))


def tim_giong(du_an, ten):
    """File giọng do skill giọng đọc (vietnamese-voice-skill) hoặc người dùng tự thu, đặt trong giong/."""
    for duoi in (".wav", ".mp3", ".m4a"):
        p = du_an / "giong" / f"{ten}{duoi}"
        if p.exists():
            return p
    return None


def doc(text, cfg_giong, out):
    """Dự phòng: edge-tts (cần mạng, dịch vụ của Microsoft, tự kiểm tra điều khoản trước khi dùng thương mại)."""
    if not text:
        return None
    try:
        asyncio.run(_tts(sach(text), cfg_giong.get("giong", "vi-VN-HoaiMyNeural"), cfg_giong.get("toc_do", "+10%"), out))
        return out if out.exists() and out.stat().st_size > 0 else None
    except Exception as e:  # không mạng, chưa cài edge-tts...
        print(f"  ! Không tạo được giọng AI ({type(e).__name__}: {e}). Cảnh này không có giọng.")
        return None


# ------------------------------------------------------------------ dựng cảnh
def dung_canh(i, canh, du_an, tmp, cfg, ui, la_ket=False):
    media = du_an / canh["media"]
    if not media.exists():
        sys.exit(f"[LỖI] Không thấy file {media}. Kiểm tra tên trong kich-ban.json.")
    giong = None
    if canh.get("am_thanh"):
        giong = du_an / canh["am_thanh"]
    elif not ui["khong_giong"] and canh.get("loi"):
        giong = tim_giong(du_an, "ket" if la_ket else f"canh-{i + 1:02d}")
        if not giong and cfg["giong"].get("kieu") == "edge-tts":
            giong = doc(canh.get("loi"), cfg["giong"], tmp / f"giong{i}.mp3")
        elif not giong and cfg["giong"].get("kieu") not in ("khong", "tu-thu"):
            print(f"  ! Chưa có file giọng giong/{'ket' if la_ket else f'canh-{i + 1:02d}'}.wav, cảnh này không có giọng.")
    dai = float(canh.get("giay", 3))
    if giong:
        dai = max(dai, do_dai(giong) + 0.35)

    lop = tmp / f"lop{i}.png"
    nut = cfg["chu_nut_link"] if (la_ket or canh.get("nut_link")) and "nut-tren-video" in cfg["cach_gan_link"] else None
    lop_chu(lop, canh.get("chu"), ui["mau_chinh"], ui["kenh"] if i == 0 or la_ket else None,
            nut, ui["mau_nut"], cfg["cong_khai"] if la_ket else None)

    # phụ đề theo từng đoạn, thời gian chia theo số chữ
    doan = chia_cau(canh.get("loi", "")) if ui["phu_de"] else []
    tong = sum(len(x) for x in doan) or 1
    pd, t = [], 0.0
    for k, x in enumerate(doan):
        p = tmp / f"pd{i}_{k}.png"
        lop_phu_de(p, x)
        d = (dai - 0.35) * len(x) / tong
        pd.append((p, t, t + d))
        t += d

    la_anh = media.suffix.lower() in IMG_EXT
    inp = []
    if la_anh:
        khung = tmp / f"khung{i}.jpg"
        anh_khung_doc(media, khung)
        inp += ["-loop", "1", "-framerate", FPS, "-t", f"{dai:.3f}", "-i", khung]
        z = float(canh.get("zoom", 0.06))
        n = int(dai * FPS)
        v = (f"[0:v]scale=2160:3840,zoompan=z='1+{z}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
             f":d=1:s={W}x{H}:fps={FPS}[v0]")
    else:
        inp += ["-ss", str(canh.get("bat_dau", 0)), "-t", f"{dai:.3f}", "-i", media]
        v = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:4[bg];"
             f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={FPS}[v0]")
    inp += ["-i", lop]
    v += ";[v0][1:v]overlay=0:0[v1]"
    cur, idx = "v1", 2
    for k, (p, a, b) in enumerate(pd):
        inp += ["-i", p]
        v += f";[{cur}][{idx}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[p{k}]"
        cur, idx = f"p{k}", idx + 1
    v += f";[{cur}]format=yuv420p,setsar=1[vout]"

    # âm thanh: giọng + (tuỳ chọn) tiếng gốc clip, luôn đủ độ dài cảnh
    am = []
    if giong:
        inp += ["-i", giong]
        am.append(f"[{idx}:a]")
        idx += 1
    if not la_anh and canh.get("giu_tieng") and co_tieng(media):
        am.append("[0:a]")
    if not am:
        inp += ["-f", "lavfi", "-t", f"{dai:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
        am.append(f"[{idx}:a]")
    if len(am) == 1:
        a_f = f";{am[0]}aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{dai:.3f}[aout]"
    else:
        a_f = (f";{''.join(am)}amix=inputs={len(am)}:normalize=0,aresample=44100,"
               f"aformat=channel_layouts=stereo,apad,atrim=0:{dai:.3f}[aout]")

    out = tmp / f"canh{i:02d}.mp4"
    chay(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", v + a_f, "-map", "[vout]", "-map", "[aout]",
          "-t", f"{dai:.3f}", "-r", FPS, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
          "-c:a", "aac", "-b:a", "160k", out])
    print(f"  ✓ cảnh {i + 1}: {dai:.1f}s")
    return out


# ------------------------------------------------------------------ cấu hình
def tim_cau_hinh(du_an, chi_dinh):
    if chi_dinh:
        return Path(chi_dinh)
    for p in [du_an, *du_an.parents]:
        if (p / TEN_CAU_HINH).exists():
            return p / TEN_CAU_HINH
    return None


def gop(a, b):
    ra = dict(a)
    for k, v in (b or {}).items():
        ra[k] = gop(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return ra


def viet_dang_bai(kb, cfg, out):
    link = kb.get("link", "[DÁN LINK AFFILIATE]")
    db = kb.get("dang_bai", {})
    tag = " ".join(db.get("hashtag", []))
    the = lambda s: (s or "").replace("[LINK]", link)
    phan = []
    nen = cfg["kenh"].get("nen_tang", ["youtube", "facebook"])
    if "youtube" in nen:
        yt = db.get("youtube", {})
        phan.append("===== YOUTUBE SHORTS =====\n"
                    f"Tiêu đề: {the(yt.get('tieu_de'))}\n\nMô tả:\n{the(yt.get('mo_ta'))}\n{tag}\n\n"
                    f"Bình luận ghim:\n{the(yt.get('binh_luan_ghim'))}\n\n"
                    "Lưu ý: link trong mô tả và bình luận của Shorts thường không bấm được. "
                    "Người xem phải chép link, hoặc bạn gắn sản phẩm qua YouTube Shopping nếu kênh đủ điều kiện.\n")
    if "facebook" in nen:
        fb = db.get("facebook", {})
        phan.append("===== FACEBOOK REELS =====\n"
                    f"Nội dung:\n{the(fb.get('noi_dung'))}\n{tag}\n\n"
                    f"Bình luận ghim:\n{the(fb.get('binh_luan_ghim'))}\n")
    phan.append(f"Công khai: {cfg['cong_khai']}\n")
    out.write_text("\n".join(phan), encoding="utf-8")


# ------------------------------------------------------------------ chính
def main():
    ap = argparse.ArgumentParser(description="Dựng video affiliate 9:16")
    ap.add_argument("du_an", nargs="+")
    ap.add_argument("--cau-hinh")
    ap.add_argument("--khong-giong", action="store_true", help="bỏ giọng (dựng nhanh để xem thử)")
    args = ap.parse_args()
    for d in ["ffmpeg", "ffprobe"]:
        if not shutil.which(d):
            sys.exit(f"[LỖI] Chưa cài {d}. Chạy scripts/kiem_tra_may.py để xem cách cài.")

    for duong in args.du_an:
        du_an = Path(duong).resolve()
        kb_path = du_an / "kich-ban.json"
        if not kb_path.exists():
            sys.exit(f"[LỖI] Không thấy {kb_path}")
        kb = json.loads(kb_path.read_text(encoding="utf-8"))
        p_cfg = tim_cau_hinh(du_an, args.cau_hinh)
        cfg = gop(MAC_DINH, json.loads(p_cfg.read_text(encoding="utf-8")) if p_cfg else {})
        cfg = gop(cfg, kb.get("ghi_de_cau_hinh", {}))
        gd = cfg["giao_dien"]
        ui = {"mau_chinh": mau(gd.get("mau_chinh")), "mau_nut": mau(gd.get("mau_nut"), (255, 212, 0)),
              "kenh": cfg["kenh"].get("ten_hien_thi"), "phu_de": kb.get("phu_de", True),
              "khong_giong": args.khong_giong}
        ten = kb.get("ten") or du_an.name
        xuat = du_an / "xuat"
        xuat.mkdir(exist_ok=True)
        print(f"\n▶ {ten}  (cấu hình: {p_cfg or 'mặc định'})")

        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            canh = kb.get("canh", [])
            if not canh:
                sys.exit("[LỖI] kich-ban.json chưa có cảnh nào.")
            clips = [dung_canh(i, c, du_an, tmp, cfg, ui) for i, c in enumerate(canh)]
            ket = kb.get("ket")
            if ket:
                ket = {"media": ket.get("anh") or canh[0]["media"], "giay": ket.get("giay", 3),
                       "chu": ket.get("chu"), "loi": ket.get("loi")}
                clips.append(dung_canh(len(clips), ket, du_an, tmp, cfg, ui, la_ket=True))

            # ảnh bìa, và chèn 0,4 giây bìa ở đầu video để chọn làm khung bìa trên app
            bia = xuat / f"{ten}-bia.jpg"
            b = kb.get("bia", {})
            nguon = du_an / (b.get("anh") or canh[0]["media"])
            if nguon.suffix.lower() not in IMG_EXT:  # clip: lấy 1 khung hình làm ảnh bìa
                khung = tmp / "khung-bia.jpg"
                chay(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(b.get("giay_lay_khung", 1)), "-i", nguon,
                      "-frames:v", "1", khung])
                nguon = khung
            ve_bia(nguon, bia, b.get("tieu_de") or kb.get("tieu_de", ten), b.get("nhan", gd.get("nhan_bia")),
                   ui["kenh"], ui["mau_chinh"])
            if b.get("chen_dau_video", True):
                c0 = tmp / "bia.mp4"
                chay(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", FPS, "-t", "0.4", "-i", bia,
                      "-f", "lavfi", "-t", "0.4", "-i", "anullsrc=r=44100:cl=stereo",
                      "-vf", f"scale={W}:{H},format=yuv420p,setsar=1", "-r", FPS, "-c:v", "libx264", "-preset", "veryfast",
                      "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", c0])
                clips.insert(0, c0)

            ds = tmp / "ds.txt"
            ds.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")
            noi = tmp / "noi.mp4"
            chay(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", ds, "-c", "copy", noi])

            out = xuat / f"{ten}.mp4"
            nhac = du_an / "nhac.mp3" if (du_an / "nhac.mp3").exists() else (Path(cfg["nhac_nen"]) if cfg.get("nhac_nen") else None)
            if nhac and nhac.exists():
                tong = do_dai(noi)
                vol = kb.get("am_luong_nhac", cfg["am_luong_nhac"])
                chay(["ffmpeg", "-y", "-loglevel", "error", "-i", noi, "-stream_loop", "-1", "-i", nhac, "-filter_complex",
                      f"[1:a]volume={vol},afade=t=out:st={max(tong - 1.5, 0):.2f}:d=1.5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                      "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{tong:.3f}", out])
            else:
                shutil.copy(noi, out)

        viet_dang_bai(kb, cfg, xuat / "dang-bai.txt")
        mb = out.stat().st_size / 1e6
        print(f"✔ Xong: {out} ({do_dai(out):.1f}s, {mb:.1f} MB)\n  Bìa: {bia}\n  Chữ đăng bài: {xuat / 'dang-bai.txt'}")


if __name__ == "__main__":
    main()
