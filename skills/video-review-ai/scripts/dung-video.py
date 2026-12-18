#!/usr/bin/env python3
"""Dựng video TikTok dọc 9:16 từ một file kich-ban.json.

Cách dùng:
    python dung-video.py <thư mục dự án> [--cau-hinh cau-hinh.json] [--khong-giong] [--xem-truoc]

Cần: Python 3.9+, Pillow, ffmpeg và ffprobe trong PATH.
Kết quả: <dự án>/xuat/<ten>.mp4 và <dự án>/xuat/bia.jpg

Có: chữ và thẻ chuyển động, chuyển cảnh, phụ đề karaoke tô từng chữ, linh vật nhún theo giọng
(nhép miệng nếu có ảnh miệng mở), ảnh chụp phóng chậm có khung nhấn mạnh, đếm số, tiếng hiệu ứng.
"""
import argparse
import array
import hashlib
import json
import math
import os
import random
import shlex
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Thiếu Pillow. Cài bằng: pip install pillow")

RONG, CAO, FPS = 1080, 1920, 30
LE = 80
CHUYEN = 0.35  # giây cho mỗi hiệu ứng hiện ra (nhân với NHIP của phong cách)
NHIP = 1.0
# kiểu thẻ theo phong cách: bo góc, viền, bóng, nghiêng
THE = {"bo": 36, "vien": 0, "bong": "khong", "nghieng": 0, "mau_vien": (0, 0, 0)}
VUNG = (LE, 230, RONG - 2 * LE, 1150)  # vùng nội dung (x, y, rộng, cao), phía dưới để phụ đề và linh vật
PHU_DE_Y = 1480
SR = 44100

PHONG_DU_PHONG = [
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/noto/NotoSans-Bold.ttf",
]


# ---------------------------------------------------------------- tiện ích

def bao_loi(thong_bao):
    sys.exit(f"Lỗi: {thong_bao}")


def mau(ma, mac_dinh="#000000"):
    ma = (ma or mac_dinh).lstrip("#")
    if len(ma) == 3:
        ma = "".join(c * 2 for c in ma)
    try:
        return tuple(int(ma[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return mau(mac_dinh)


def tron(a, b, p):
    return tuple(int(a[i] + (b[i] - a[i]) * p) for i in range(3))


def em(p):
    """Đường cong mượt (ease-out)."""
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def nay(p):
    """Đường cong có nảy nhẹ (back-out)."""
    p = max(0.0, min(1.0, p))
    c = 1.70158
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def chay(lenh, dau_vao=None):
    kq = subprocess.run(lenh, input=dau_vao, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if kq.returncode != 0:
        print(kq.stderr.decode("utf-8", "replace")[-1500:])
        bao_loi(f"lệnh hỏng: {' '.join(str(x) for x in lenh[:4])} ...")
    return kq.stdout.decode("utf-8", "replace")


def do_dai(file):
    return float(chay(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                       "-of", "default=nw=1:nk=1", str(file)]).strip())


def tim_cau_hinh(du_an: Path, chi_dinh):
    if chi_dinh:
        p = Path(chi_dinh)
        if not p.is_file():
            bao_loi(f"không thấy file cấu hình {p}")
        return p
    for thu_muc in [du_an, *du_an.parents]:
        for ung_vien in (thu_muc / "cau-hinh.json", thu_muc / "tiktok-studio" / "cau-hinh.json"):
            if ung_vien.is_file():
                return ung_vien
    bao_loi("chưa có tiktok-studio/cau-hinh.json. Hãy chạy bước thiết lập trước.")


def tim_phong(cau_hinh, goc: Path):
    rieng = (cau_hinh.get("hinh") or {}).get("phong_chu") or ""
    if rieng:
        p = Path(rieng)
        if not p.is_absolute():
            p = goc / p
        if p.is_file():
            return str(p)
        print(f"Không thấy phông {p}, dùng phông có sẵn trên máy.")
    for p in PHONG_DU_PHONG:
        if os.path.isfile(p):
            return p
    bao_loi("không tìm thấy phông chữ có dấu tiếng Việt. Xem references/cai-dat.md, mục phông chữ.")


def duong_dan(goc: Path, p):
    if not p:
        return None
    p = Path(os.path.expanduser(str(p)))
    return p if p.is_absolute() else goc / p


# ---------------------------------------------------------------- chữ

class Chu:
    def __init__(self, duong):
        self.duong = duong
        self._f = {}

    def f(self, co):
        co = int(co)
        if co not in self._f:
            self._f[co] = ImageFont.truetype(self.duong, co)
        return self._f[co]

    def ngat(self, van_ban, co, rong):
        f = self.f(co)
        dong = []
        for doan in str(van_ban).split("\n"):
            hien = ""
            for tu in doan.split():
                thu = f"{hien} {tu}".strip()
                if f.getlength(thu) <= rong or not hien:
                    hien = thu
                else:
                    dong.append(hien)
                    hien = tu
            if hien:
                dong.append(hien)
        return dong

    def vua(self, van_ban, rong, cao, co_lon, co_nho=28, gian=1.2):
        co = co_lon
        while co > co_nho:
            dong = self.ngat(van_ban, co, rong)
            if len(dong) * co * gian <= cao and all(self.f(co).getlength(d) <= rong for d in dong):
                return co, dong
            co -= 4
        return co_nho, self.ngat(van_ban, co_nho, rong)

    def anh_chu(self, van_ban, rong, cao, co_lon, mau_chu, mau_nhan=None, tu_nhan=(), can="giua", gian=1.2):
        """Vẽ đoạn chữ thành ảnh RGBA vừa khít. Những từ trong tu_nhan tô màu nhấn."""
        co, dong = self.vua(van_ban, rong, cao, co_lon, gian=gian)
        f = self.f(co)
        h = int(len(dong) * co * gian + co * 0.3)
        img = Image.new("RGBA", (rong, max(1, h)), (0, 0, 0, 0))
        ve = ImageDraw.Draw(img)
        nhan = {t.lower().strip(".,!?:;") for t in tu_nhan}
        cach = f.getlength(" ")
        for i, d in enumerate(dong):
            w = f.getlength(d)
            x = (rong - w) / 2 if can == "giua" else 0
            y = i * co * gian
            for tu in d.split(" "):
                to = mau_nhan if (mau_nhan and tu.lower().strip(".,!?:;") in nhan) else mau_chu
                ve.text((x, y), tu, font=f, fill=to)
                x += f.getlength(tu) + cach
        return img


# ---------------------------------------------------------------- lớp hình động

class Hinh:
    """Một mảng hình RGBA xuất hiện ở thời điểm t0 với một kiểu chuyển động."""

    def __init__(self, img, x, y, t0=0.0, kieu="truot-len", dai=None):
        self.img, self.x, self.y, self.t0, self.kieu = img, int(x), int(y), t0, kieu
        self.dai = (dai or CHUYEN) * NHIP
        self._bo = {}

    def _bien_the(self, ti_le, alpha):
        k = (round(ti_le, 2), round(alpha, 1))
        if k not in self._bo:
            im = self.img
            if k[0] != 1.0:
                w, h = max(1, int(im.width * k[0])), max(1, int(im.height * k[0]))
                im = im.resize((w, h), Image.BILINEAR)
            if k[1] < 1.0:
                im = im.copy()
                im.putalpha(im.getchannel("A").point(lambda v, a=k[1]: int(v * a)))
            self._bo[k] = im
            if len(self._bo) > 40:
                self._bo.pop(next(iter(self._bo)))
        return self._bo[k]

    def ve(self, khung, t):
        if t < self.t0:
            return
        p = (t - self.t0) / self.dai
        if p >= 1:
            dan(khung, self.img, self.x, self.y)
            return
        dx = dy = 0
        ti_le, alpha = 1.0, em(p)
        if self.kieu == "truot-len":
            dy = (1 - em(p)) * 80
        elif self.kieu == "truot-xuong":
            dy = -(1 - em(p)) * 60
        elif self.kieu == "truot-trai":
            dx = (1 - em(p)) * 140
        elif self.kieu == "pop":
            ti_le = max(0.3, nay(p))
            alpha = min(1.0, p * 3)
        elif self.kieu == "phong-to":
            ti_le = 0.85 + 0.15 * nay(p)
        elif self.kieu == "lo-dan":  # hiện dần từ trái sang (gõ chữ, vẽ nét)
            w = max(1, int(self.img.width * em(p)))
            dan(khung, self.img.crop((0, 0, w, self.img.height)), self.x, self.y)
            return
        im = self._bien_the(ti_le, alpha)
        cx = self.x + self.img.width / 2
        cy = self.y + self.img.height / 2
        dan(khung, im, int(cx - im.width / 2 + dx), int(cy - im.height / 2 + dy))


def dan(khung, im, x, y):
    """alpha_composite có cắt khi hình tràn ra ngoài khung."""
    if x >= khung.width or y >= khung.height or x + im.width <= 0 or y + im.height <= 0:
        return
    cx, cy = max(0, -x), max(0, -y)
    if cx or cy or x + im.width > khung.width or y + im.height > khung.height:
        im = im.crop((cx, cy, min(im.width, khung.width - x), min(im.height, khung.height - y)))
    khung.alpha_composite(im, (max(0, x), max(0, y)))


def the(rong, cao, mau_nen, bo=None, vien=None, bong=True):
    """Thẻ bo góc theo kiểu của phong cách (THE). Bóng vẽ bên trong khung ảnh nên thẻ nhỏ đi một chút."""
    rong, cao = int(rong), int(cao)
    img = Image.new("RGBA", (rong, cao), (0, 0, 0, 0))
    bo = THE["bo"] if bo is None else bo
    kieu_bong = THE["bong"] if bong else "khong"
    x0, y0, x1, y1 = 0, 0, rong - 1, cao - 1
    if kieu_bong == "cung":
        ImageDraw.Draw(img).rounded_rectangle([12, 12, x1, y1], radius=bo, fill=THE["mau_vien"])
        x1, y1 = x1 - 12, y1 - 12
    elif kieu_bong in ("mem", "phat-sang"):
        from PIL import ImageFilter
        lop = Image.new("RGBA", (rong, cao), (0, 0, 0, 0))
        mau_bong = (0, 0, 0, 90) if kieu_bong == "mem" else THE["mau_vien"] + (190,)
        ImageDraw.Draw(lop).rounded_rectangle([16, 16 + (8 if kieu_bong == "mem" else 0), x1 - 16, y1 - 16],
                                              radius=bo, fill=mau_bong)
        img = lop.filter(ImageFilter.GaussianBlur(12))
        x0, y0, x1, y1 = 14, 14, x1 - 14, y1 - 14
    do_vien = THE["vien"] if vien is None else vien
    ImageDraw.Draw(img).rounded_rectangle([x0, y0, x1, y1], radius=bo, fill=mau_nen,
                                          outline=THE["mau_vien"] if do_vien else None, width=do_vien or 0)
    return img


def nghieng(im):
    """Xoay nhẹ thẻ/nhãn theo phong cách."""
    goc = THE["nghieng"]
    return im.rotate(goc, resample=Image.BICUBIC, expand=True) if goc else im


def chip(chu: Chu, van_ban, co, nen, mau_chu):
    f = chu.f(co)
    w = int(f.getlength(van_ban) + co * 1.2)
    h = int(co * 1.6)
    img = the(w, h, nen, bo=min(h // 2, max(THE["bo"], 8)), vien=0, bong=False)
    ImageDraw.Draw(img).text((co * 0.6, co * 0.25), van_ban, font=f, fill=mau_chu)
    return img


# ---------------------------------------------------------------- âm thanh

def ghi_wav(path, mau_so):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(struct.pack(f"<{len(mau_so)}h", *[max(-32767, min(32767, int(v * 32767))) for v in mau_so]))


def tao_hieu_ung(thu_muc: Path):
    """Tự tổng hợp 3 tiếng hiệu ứng bằng code, không dùng mẫu của ai."""
    thu_muc.mkdir(parents=True, exist_ok=True)
    rd = random.Random(7)
    if not (thu_muc / "pop.wav").is_file():
        n = int(SR * 0.12)
        ghi_wav(thu_muc / "pop.wav", [math.sin(2 * math.pi * (900 - 500 * i / n) * i / SR) * math.exp(-i / (SR * 0.025)) * 0.8
                                       for i in range(n)])
    if not (thu_muc / "whoosh.wav").is_file():
        n = int(SR * 0.35)
        out, lp = [], 0.0
        for i in range(n):
            p = i / n
            a = 0.08 + 0.5 * p  # bộ lọc mở dần cho tiếng gió lướt
            lp += a * (rd.uniform(-1, 1) - lp)
            out.append(lp * math.sin(math.pi * p) ** 1.5 * 0.9)
        ghi_wav(thu_muc / "whoosh.wav", out)
    if not (thu_muc / "ding.wav").is_file():
        n = int(SR * 0.6)
        ghi_wav(thu_muc / "ding.wav", [(math.sin(2 * math.pi * 1318.5 * i / SR) + 0.4 * math.sin(2 * math.pi * 2637 * i / SR))
                                        * math.exp(-i / (SR * 0.15)) * 0.45 for i in range(n)])
    return {k: thu_muc / f"{k}.wav" for k in ("pop", "whoosh", "ding")}


def do_to_tung_khung(file_wav: Path, tong_khung):
    """Độ to giọng đọc (0..1) cho từng khung hình, dùng cho linh vật nhép miệng."""
    sr = 8000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(file_wav), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         stdout=subprocess.PIPE).stdout
    a = array.array("h")
    a.frombytes(raw[: len(raw) // 2 * 2])
    moi = sr // FPS
    kq = []
    for k in range(tong_khung):
        doan = a[k * moi:(k + 1) * moi]
        kq.append(math.sqrt(sum(v * v for v in doan) / len(doan)) / 32768 if doan else 0.0)
    dinh = max(kq) if kq and max(kq) > 0 else 1
    return [min(1.0, v / dinh * 1.3) for v in kq]


# ---------------------------------------------------------------- giọng

def tao_giong_lenh(lenh, van_ban, ra: Path):
    file_chu = ra.with_suffix(".txt")
    file_chu.write_text(van_ban, encoding="utf-8")
    thay = {"{van_ban}": van_ban, "{van_ban_file}": str(file_chu), "{ra}": str(ra)}
    phan = []
    for p in shlex.split(lenh, posix=(os.name != "nt")):
        for k, v in thay.items():
            p = p.replace(k, v)
        phan.append(p)
    kq = subprocess.run(phan, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if kq.returncode != 0 or not ra.is_file():
        print(kq.stderr[-800:])
        bao_loi("lệnh giọng đọc hỏng. Thử chạy tay lệnh trong giong.lenh để xem lỗi.")


def toc_do_so(toc):
    if isinstance(toc, (int, float)):
        return toc
    return {"cham": 0.9, "chậm": 0.9, "nhanh": 1.1}.get(str(toc).strip().lower(), 1.0)


def tim_voice_skill(g):
    if g.get("script"):
        p = Path(os.path.expanduser(g["script"]))
        return p if p.is_file() else None
    cung_bo = Path(__file__).resolve().parents[2] / "giong-doc" / "scripts" / "doc_giong.py"
    if cung_bo.is_file():
        return cung_bo
    goc = Path.home() / ".claude" / "skills"
    ds = sorted(goc.glob("*/scripts/doc_giong.py")) if goc.is_dir() else []
    return ds[0] if ds else None


def chuan_bi_giong(cau_hinh, kb, du_an: Path, khong_giong):
    """Trả về danh sách file giọng (hoặc None) cho từng cảnh."""
    g = cau_hinh.get("giong") or {}
    canh = kb["canh"]
    giong_dir = du_an / "giong"
    giong_dir.mkdir(exist_ok=True)
    if khong_giong:
        return [None] * len(canh)
    if g.get("kieu") == "voice-skill":
        script = tim_voice_skill(g)
        if not script:
            bao_loi("không tìm thấy skill giọng đọc (scripts/doc_giong.py). Cài vietnamese-voice-skill "
                    "hoặc ghi đường dẫn vào giong.script trong cấu hình.")
        print("Đang tạo giọng bằng skill giọng đọc...")
        if subprocess.run([sys.executable, str(script), str(du_an), "--giong", str(g.get("ten_giong") or "hai-dang"),
                           "--toc-do", str(toc_do_so(g.get("toc_do")))]).returncode != 0:
            bao_loi("skill giọng đọc báo lỗi, xem dòng phía trên.")
        kq = []
        for i in range(1, len(canh) + 1):
            p = giong_dir / f"canh-{i:02d}.wav"
            if not p.is_file() and i == len(canh) and (giong_dir / "ket.wav").is_file():
                p = giong_dir / "ket.wav"
            kq.append(p if p.is_file() else None)
        return kq
    duoi = g.get("duoi") or "wav"
    if g.get("tu_thu"):
        return [(giong_dir / f"{i:02d}.{duoi}") if (giong_dir / f"{i:02d}.{duoi}").is_file() else None
                for i in range(1, len(canh) + 1)]
    lenh = (g.get("lenh") or "").strip()
    if not lenh:
        return [None] * len(canh)
    kq = []
    for i, c in enumerate(canh, 1):
        loi = (c.get("loi") or "").strip()
        if not loi:
            kq.append(None)
            continue
        am = giong_dir / f"{i:02d}.{duoi}"
        dau = giong_dir / f"{i:02d}.hash"
        ma = hashlib.sha1((loi + json.dumps(g, sort_keys=True)).encode()).hexdigest()
        if not (am.is_file() and dau.is_file() and dau.read_text() == ma):
            tao_giong_lenh(lenh, loi, am)
            dau.write_text(ma)
        kq.append(am)
    return kq


def uoc_luong(van_ban):
    return max(2.0, len(van_ban.split()) * 0.28 + 0.6)


# ---------------------------------------------------------------- phụ đề karaoke

class PhuDe:
    """Phụ đề hiện từng cụm ngắn (tối đa 2 dòng), chữ đang đọc được làm nổi.

    Kiểu (st["kieu"]): karaoke (ô màu chạy theo chữ), hop (hộp nền, chữ đang đọc đổi màu),
    vien (chữ viền dày, không hộp), noi-tu (chữ đang đọc to lên), toi-gian (chữ trần có bóng),
    bang-dinh (dải băng vuông góc). Thời điểm từng chữ là ước lượng theo độ dài chữ."""

    def __init__(self, chu: Chu, van_ban, bat_dau, ket_thuc, st):
        self.chu, self.st = chu, st
        van_ban = str(van_ban)
        if st.get("chu_hoa"):
            van_ban = van_ban.upper()
        tu = van_ban.split()
        self.tu = tu
        self.trang = []
        if not tu:
            return
        nang = [len(t) + 2 for t in tu]
        tong = sum(nang)
        dai = max(0.5, ket_thuc - bat_dau)
        self.moc = []
        t = bat_dau
        for n in nang:
            self.moc.append(t)
            t += dai * n / tong
        self.co = 64 if st["kieu"] in ("vien", "noi-tu", "toi-gian") else 60
        f = chu.f(self.co)
        rong = RONG - 2 * LE - 60
        toi_da = int(st.get("so_tu") or 0)
        trang, dong, x, so_tu_dong = [], 0, 0, 0
        cach = f.getlength(" ")
        for i, t_ in enumerate(tu):
            w = f.getlength(t_)
            if x and (x + w > rong or (toi_da and so_tu_dong >= toi_da)):
                dong += 1
                x, so_tu_dong = 0, 0
                if dong == 2:
                    self.trang.append(trang)
                    trang, dong = [], 0
            trang.append((i, x, dong))
            x += w + cach
            so_tu_dong += 1
        if trang:
            self.trang.append(trang)
        self.rong_dong = {}
        for k, tr in enumerate(self.trang):
            for d in (0, 1):
                ds = [(i, x) for i, x, dd in tr if dd == d]
                if ds:
                    i, x = ds[-1]
                    self.rong_dong[(k, d)] = x + f.getlength(tu[i])

    def ve(self, khung, ve, t):
        if not self.trang or t < self.moc[0] - 0.05:
            return
        st = self.st
        kieu = st["kieu"]
        hien = max(i for i, m in enumerate(self.moc) if m <= max(t, self.moc[0]))
        k = next(k for k, tr in enumerate(self.trang) if any(i == hien for i, _, _ in tr))
        tr = self.trang[k]
        f = self.chu.f(self.co)
        cao_dong = self.co * 1.3
        so_dong = 1 + max(d for _, _, d in tr)
        cao = so_dong * cao_dong + 50
        y0 = st["y"]
        if kieu in ("hop", "karaoke"):
            ve.rounded_rectangle([LE, y0, RONG - LE, y0 + cao], radius=28, fill=st["nen"] + (235,))
        elif kieu == "bang-dinh":
            ve.rectangle([LE - 20, y0 + 6, RONG - LE + 20, y0 + cao - 6], fill=st["nen"] + (245,))
        for i, x, d in tr:
            x0 = (RONG - self.rong_dong[(k, d)]) / 2 + x
            y = y0 + 25 + d * cao_dong
            tu = self.tu[i]
            dang = i == hien
            mau_chu = st["chu"] if i >= hien else (st["chu_qua"] if kieu in ("hop", "karaoke", "bang-dinh") else st["chu"])
            vien = {}
            if kieu in ("vien", "noi-tu"):
                vien = {"stroke_width": 6, "stroke_fill": st["nen"]}
            if kieu == "toi-gian":
                ve.text((x0 + 3, y + 4), tu, font=f, fill=(0, 0, 0, 140))
            if dang and kieu == "karaoke":
                w = f.getlength(tu)
                ve.rounded_rectangle([x0 - 10, y - 4, x0 + w + 10, y + self.co * 1.15], radius=14, fill=st["to"])
                ve.text((x0, y), tu, font=f, fill=st["chu_tren_to"])
            elif dang and kieu == "noi-tu":
                f2 = self.chu.f(int(self.co * 1.18))
                w, w2 = f.getlength(tu), f2.getlength(tu)
                ve.text((x0 - (w2 - w) / 2, y - self.co * 0.12), tu, font=f2, fill=st["to"], **vien)
            else:
                ve.text((x0, y), tu, font=f, fill=st["to"] if dang else mau_chu, **vien)


# ---------------------------------------------------------------- cảnh

class Canh:
    def __init__(self, dung, c, i, bat_dau, dai, dai_giong):
        self.dung, self.c, self.i, self.bat_dau, self.dai = dung, c, i, bat_dau, dai
        self.hinh = []
        self.su_kien = []  # (thời điểm trong cảnh, tên tiếng, âm lượng)
        self.anh_dong = None
        self.so = None
        d = dung
        loai = c.get("loai", "noi")
        chu = c.get("chu", "")
        x, y, r, h = d.vung

        if i > 0:
            self.su_kien.append((0.0, "whoosh", 0.5))
        if loai == "mo-dau":
            if c.get("nhan"):
                im = nghieng(chip(d.chu_nd, c["nhan"], 48, d.nhan, d.chu_tren_nhan))
                self.hinh.append(Hinh(im, (RONG - im.width) / 2, y + 20, 0.0, "truot-xuong"))
            im = d.chu.anh_chu(d.hoa(chu or d.kb.get("tieu_de", "")), r, h - 200, 128, d.mau_chu, d.nhan,
                               d.hoa_ds(c.get("tu_nhan", [])), can=d.can, gian=1.12)
            self.hinh.append(Hinh(im, x, y + (h - im.height) / 2, 0.1, d.vao or "pop"))
            self.su_kien.append((0.1, "pop", 0.6))
        elif loai == "anh":
            if chu:
                im = d.chu.anh_chu(d.hoa(chu), r, 190, 72, d.mau_chu, d.nhan, d.hoa_ds(c.get("tu_nhan", [])))
                self.hinh.append(Hinh(im, x, y, 0.0, "truot-xuong"))
            self.anh_dong = AnhDong(d, c, (x, y + 220, r, h - 330))
            if c.get("link"):
                im = chip(d.chu_nd, "LINK  " + c["link"], 34, d.nhan, d.chu_tren_nhan)
                if im.width > RONG - 40:
                    im = im.resize((RONG - 40, int(im.height * (RONG - 40) / im.width)), Image.LANCZOS)
                self.hinh.append(Hinh(im, (RONG - im.width) / 2, y + h - 90, 0.5, "truot-len"))
            if self.anh_dong.khung:
                self.su_kien.append((self.anh_dong.luc_khung, "ding", 0.4))
        elif loai == "danh-sach":
            if chu:
                im = d.chu.anh_chu(d.hoa(chu), r, 170, 76, d.mau_chu, d.nhan, d.hoa_ds(c.get("tu_nhan", [])))
                self.hinh.append(Hinh(im, x, y, 0.0, "truot-xuong"))
            ds = c.get("y") or []
            moi = min(220, (h - 220) / max(1, len(ds)))
            loi = c.get("loi", "")
            for k, y_tu in enumerate(ds):
                chu_y = y_tu if isinstance(y_tu, str) else y_tu.get("chu", "")
                khi = None if isinstance(y_tu, str) else y_tu.get("khi")
                t0 = 0.25 + k * min(0.9, dai_giong / (len(ds) + 1))
                if khi and khi.lower() in loi.lower():
                    t0 = max(0.15, dai_giong * loi.lower().index(khi.lower()) / max(1, len(loi)))
                im = the(r, moi - 30, d.phu)
                ve = ImageDraw.Draw(im)
                cy = (moi - 30) / 2
                ve.ellipse([28, cy - 38, 104, cy + 38], fill=d.nhan)
                f = d.chu.f(46)
                so = str(k + 1)
                ve.text((66 - f.getlength(so) / 2, cy - 30), so, font=f, fill=d.chu_tren_nhan)
                ct = d.chu_nd.anh_chu(chu_y, r - 170, moi - 60, 56, d.chu_tren_phu, can="trai")
                im.alpha_composite(ct, (130, int(cy - ct.height / 2 + 6)))
                kieu_y = "truot-trai" if d.vao in (None, "truot-len", "truot-trai") else d.vao
                self.hinh.append(Hinh(nghieng(im), x, y + 210 + k * moi, t0, kieu_y))
                self.su_kien.append((t0, "pop", 0.5))
        elif loai == "con-so":
            self.so = (float(c.get("so", 0)), str(c.get("don_vi", "")), c.get("so_chu"))
            if chu:
                im = d.chu.anh_chu(d.hoa(chu), r, 300, 80, d.mau_chu, d.nhan, d.hoa_ds(c.get("tu_nhan", [])))
                self.hinh.append(Hinh(im, x, y + h - 330, 0.3, "truot-len"))
            self.su_kien.append((1.3, "ding", 0.5))
        elif loai == "ket":
            im = d.chu.anh_chu(d.hoa(chu or "Theo dõi để xem công cụ tiếp theo"), r, h - 300, 104, d.mau_chu, d.nhan,
                               d.hoa_ds(c.get("tu_nhan", [])), can=d.can)
            self.hinh.append(Hinh(im, x, y + (h - 300 - im.height) / 2, 0.0, d.vao or "pop"))
            if d.tai_khoan:
                self.nut = nghieng(chip(d.chu_nd, d.tai_khoan, 56, d.nut, d.chu_tren_nut))
                self.hinh.append(Hinh(self.nut, (RONG - self.nut.width) / 2, y + h - 200, 0.4, "pop"))
                self.su_kien.append((0.4, "pop", 0.6))
        else:  # noi
            im = the(r, h - 260, d.phu)
            ct = d.chu.anh_chu(d.hoa(chu), r - 100, h - 360, 92, d.chu_tren_phu, d.nhan, d.hoa_ds(c.get("tu_nhan", [])),
                               can=d.can)
            im.alpha_composite(ct, (50, int((im.height - ct.height) / 2)))
            self.hinh.append(Hinh(nghieng(im), x, y + 130, 0.0, d.vao or "truot-len"))

        if loai != "mo-dau" and d.tai_khoan and loai != "ket":
            self.hinh.insert(0, Hinh(chip(d.chu_nd, d.tai_khoan, 34, d.phu, d.chu_tren_phu), LE, 110, 0.0, "truot-xuong", 0.25))

        if i == 0:
            self.kieu_chuyen = None
        elif d.chuyen_canh:
            self.kieu_chuyen = d.chuyen_canh
        else:
            self.kieu_chuyen = ("quet", "mo", "truot")[i % 3]

    def ve(self, khung, ve, t):
        d = self.dung
        if self.anh_dong:
            self.anh_dong.ve(khung, ve, t, self.dai)
        if self.so:
            gia_tri, don_vi, so_chu = self.so
            p = em(min(1.0, t / 1.3))
            hien = gia_tri * p
            s = so_chu if (so_chu and p >= 1) else (f"{hien:,.0f}".replace(",", ".") if gia_tri >= 100 or gia_tri == int(gia_tri)
                                                     else f"{hien:.1f}".replace(".", ","))
            ti_le = 1 + 0.08 * max(0.0, 1 - abs(t - 1.35) / 0.2) if d.nay_so else 1
            f = d.chu.f(int(260 * ti_le))
            w = f.getlength(s)
            y = d.vung[1] + 120
            ve.text(((RONG - w) / 2, y), s, font=f, fill=d.nhan)
            if don_vi:
                f2 = d.chu_nd.f(80)
                ve.text(((RONG - f2.getlength(don_vi)) / 2, y + 320), don_vi, font=f2, fill=d.mau_chu)
        for h in self.hinh:
            h.ve(khung, t)
        # chuyển cảnh ở đầu cảnh
        if self.kieu_chuyen and t < 0.3:
            p = t / 0.3
            if self.kieu_chuyen == "quet":
                x0 = int(RONG * (em(p) * 1.4 - 0.2))
                ve.rectangle([x0 - 260, 0, x0, CAO], fill=d.nhan + (int(255 * (1 - p)),))
            elif self.kieu_chuyen == "mo":
                ve.rectangle([0, 0, RONG, CAO], fill=d.nen + (int(255 * (1 - em(p))),))
            elif self.kieu_chuyen == "nhay":  # nháy lệch màu 2 đến 3 khung
                if t < 0.2:
                    to = d.nhan if t < 0.07 else (d.mau_khung if t < 0.14 else d.nen)
                    ve.rectangle([0, 0, RONG, CAO], fill=to + (110,))
            elif self.kieu_chuyen == "truot":
                ve.rectangle([0, int(CAO * em(p)), RONG, CAO], fill=d.phu + (int(200 * (1 - p)),))


class AnhDong:
    """Ảnh chụp màn hình: phóng chậm về phía khung nhấn mạnh, khung vẽ dần ra."""

    def __init__(self, d, c, hop):
        self.d, self.hop = d, hop
        self.khung = None
        self.luc_khung = float(c.get("khung_luc", 1.0))
        p = d.du_an / c.get("anh", "")
        if not p.is_file():
            print(f"Thiếu ảnh {p}, để trống chỗ ảnh.")
            self.src = None
            return
        self.src = Image.open(p).convert("RGB")
        if c.get("khung"):
            self.khung = [float(v) for v in c["khung"]]
        elif c.get("khung_chu"):
            meta = p.with_name(p.name + ".json")
            if meta.is_file():
                bo = json.loads(meta.read_text(encoding="utf-8")).get("khung", {})
                if bo.get(c["khung_chu"]):
                    self.khung = [float(v) for v in bo[c["khung_chu"]]]
            if not self.khung:
                print(f"Không tìm thấy chữ '{c['khung_chu']}' trong {meta.name}. Chụp lại bằng chup-anh.py --tim.")
        x, y, r, h = hop
        self.ti_le = min(r / self.src.width, h / self.src.height)
        self.w, self.h = int(self.src.width * self.ti_le), int(self.src.height * self.ti_le)
        self.ox, self.oy = int(x + (r - self.w) / 2), int(y + (h - self.h) / 2)
        self.nen = the(self.w + 32, self.h + 32, d.phu, bo=30)

    def ve(self, khung, ve, t, dai):
        if not self.src:
            return
        hien = em(min(1.0, t / CHUYEN))
        zoom = 1 + 0.08 * (t / max(dai, 0.1)) if self.d.zoom_anh else 1.0
        if self.khung:
            kx, ky, kw, kh = self.khung
            tx, ty = (kx + kw / 2) / self.src.width, (ky + kh / 2) / self.src.height
        else:
            tx, ty = 0.5, 0.35
        cw, ch = self.src.width / zoom, self.src.height / zoom
        cx = min(max(tx * self.src.width - cw / 2, 0), self.src.width - cw)
        cy = min(max(ty * self.src.height - ch / 2, 0), self.src.height - ch)
        im = self.src.resize((self.w, self.h), Image.BILINEAR, box=(cx, cy, cx + cw, cy + ch)).convert("RGBA")
        dy = int((1 - hien) * 60)
        if hien < 1:
            im.putalpha(int(255 * hien))
        dan(khung, self.nen, self.ox - 16, self.oy - 16 + dy)
        dan(khung, im, self.ox, self.oy + dy)
        if self.khung and t >= self.luc_khung:
            p = em((t - self.luc_khung) / 0.4)
            s = self.w / cw
            kx, ky, kw, kh = self.khung
            x0, y0 = self.ox + (kx - cx) * s, self.oy + (ky - cy) * s + dy
            x1, y1 = x0 + kw * s, y0 + kh * s
            dem = 14 + 40 * (1 - p)
            ve.rounded_rectangle([x0 - dem, y0 - dem, x1 + dem, y1 + dem], radius=16,
                                 outline=self.d.mau_khung + (int(255 * p),), width=8)


# ---------------------------------------------------------------- dựng

def nen_tu_phong_cach(h):
    """Nếu cấu hình dùng phong cách của video-style-skill, gọi scripts/ve.py của skill đó để vẽ nền."""
    ma = h.get("phong_cach")
    if not ma or h.get("nguon_phong_cach") != "video-style-skill":
        return None
    ung_vien = []
    if h.get("phong_chu"):
        ung_vien.append(Path(h["phong_chu"]).resolve().parent.parent)
    ung_vien.append(Path(__file__).resolve().parents[2] / "phong-cach-video")
    goc_skill = Path.home() / ".claude" / "skills"
    if goc_skill.is_dir():
        ung_vien += [p.parent.parent for p in goc_skill.glob("*/scripts/ve.py")]
    for goc in ung_vien:
        if (goc / "scripts" / "ve.py").is_file() and (goc / "phong-cach" / f"{ma}.json").is_file():
            try:
                sys.path.insert(0, str(goc / "scripts"))
                import ve as ve_pc  # noqa: E402
                return ve_pc.ve_nen(ve_pc.doc_phong_cach(ma), RONG, CAO)
            except Exception as e:  # nền lỗi thì dùng nền đơn giản, không dừng cả video
                print(f"Không vẽ được nền phong cách {ma}: {e}")
                return None
            finally:
                sys.path.pop(0)
    print(f"Không tìm thấy video-style-skill để vẽ nền '{ma}', dùng nền đơn giản.")
    return None


class Dung:
    def __init__(self, cau_hinh, kb, du_an: Path, goc: Path):
        self.kb, self.du_an, self.goc = kb, du_an, goc
        h = cau_hinh.get("hinh") or {}
        m = h.get("mau") or {}
        self.nen = mau(m.get("nen"), "#FFFFFF")
        self.mau_chu = mau(m.get("chu"), "#111111")
        self.nhan = mau(m.get("nhan"), "#2563EB")
        self.phu = mau(m.get("phu"), "#F1F5F9")
        self.mau_khung = mau(m.get("khung"), "#EF4444")
        self.nen2 = mau(m.get("nen2") or m.get("nen"), "#FFFFFF")
        self.chu_tren_phu = mau(m.get("chu_tren_phu") or m.get("chu"), "#111111")
        self.chu_tren_nhan = mau(m.get("chu_tren_nhan") or m.get("nen"), "#FFFFFF")
        self.nut = mau(m.get("nut") or m.get("nhan"), "#2563EB")
        self.chu_tren_nut = mau(m.get("chu_tren_nut") or m.get("chu_tren_nhan") or m.get("nen"), "#FFFFFF")
        self.chu = Chu(tim_phong(cau_hinh, goc))
        p_nd = duong_dan(goc, h.get("phong_chu_noi_dung"))
        self.chu_nd = Chu(str(p_nd)) if p_nd and p_nd.is_file() else self.chu
        self.chu_hoa = bool(h.get("chu_hoa_tieu_de"))
        self.can = "trai" if (h.get("bo_cuc") or {}).get("can") == "trai" else "giua"
        self.pc = h  # phong cách (nếu có) từ video-style-skill

        # kiểu thẻ
        th = h.get("the") or {}
        THE.update({"bo": int(th.get("bo_goc", 36)), "vien": int(th.get("vien", 0)),
                    "bong": th.get("bong", "khong"), "nghieng": float(th.get("nghieng", 0)),
                    "mau_vien": self.mau_khung})
        # chuyển động
        cd = h.get("chuyen_dong") or {}
        global NHIP
        NHIP = {"cham": 1.4, "nhanh": 0.7}.get(cd.get("nhip"), 1.0)
        self.vao = {"truot-len": "truot-len", "truot-ngang": "truot-trai", "hien-dan": "mo", "phong-to": "phong-to",
                    "nay": "pop", "go-chu": "lo-dan", "ve-net": "lo-dan"}.get(cd.get("vao"))
        self.chuyen_canh = {"cat": "cat", "mo-dan": "mo", "lia": "truot", "xoa": "quet", "nhap-nhay": "nhay",
                            "phong-to": "mo"}.get(cd.get("chuyen_canh"))
        self.zoom_anh = cd.get("zoom_anh", True) is not False
        self.nay_so = cd.get("nay_so", True) is not False

        # phụ đề
        pd = h.get("phu_de") or {}
        self.pd_giua = pd.get("vi_tri") in ("giua", "tren")
        to = mau(pd.get("to"), "#000000") if pd.get("to") else self.nhan
        nen_pd = mau(pd.get("nen"), "#000000") if pd.get("nen") else self.phu
        chu_pd = mau(pd.get("chu"), "#000000") if pd.get("chu") else self.chu_tren_phu
        self.pd_st = {
            "kieu": pd.get("kieu") if pd.get("kieu") in ("hop", "vien", "karaoke", "noi-tu", "toi-gian", "bang-dinh") else "karaoke",
            "chu_hoa": bool(pd.get("chu_hoa")), "so_tu": pd.get("so_tu_moi_dong"),
            "nen": nen_pd, "chu": chu_pd, "to": to, "chu_qua": tron(chu_pd, nen_pd, 0.25),
            "chu_tren_to": self.chu_tren_nhan if not pd.get("to") else ((17, 17, 17) if sum(to) > 380 else (255, 255, 255)),
            "y": 1230 if self.pd_giua else PHU_DE_Y,
        }
        self.tai_khoan = (cau_hinh.get("kenh") or {}).get("tai_khoan") or ""
        v = cau_hinh.get("video") or {}
        self.hien_phu_de = v.get("phu_de", True)
        self.lv = self.lv_mo = None
        lv = h.get("linh_vat") or {}
        if lv.get("co") and lv.get("anh"):
            p = duong_dan(goc, lv["anh"])
            if p and p.is_file():
                self.lv = self._lv(p)
                p2 = duong_dan(goc, lv.get("anh_mieng_mo"))
                if p2 and p2.is_file():
                    self.lv_mo = self._lv(p2)
            else:
                print(f"Không thấy ảnh linh vật {p}, bỏ qua linh vật.")
        self.nen_tinh = self._nen()
        # có linh vật thì thu vùng nội dung lại để linh vật không che chữ
        if self.pd_giua:
            self.vung = (VUNG[0], VUNG[1], VUNG[2], 970)
            self.lv_day = 1700  # phụ đề ở giữa thì linh vật đứng thấp hơn, dưới phụ đề
        else:
            self.vung = (VUNG[0], VUNG[1], VUNG[2], 900 if self.lv else VUNG[3])
            self.lv_day = PHU_DE_Y - 10

    def hoa(self, t):
        return str(t).upper() if self.chu_hoa else t

    def hoa_ds(self, ds):
        return [str(x).upper() for x in ds] if self.chu_hoa else ds

    def _lv(self, p, cao=300):
        im = Image.open(p).convert("RGBA")
        return im.resize((max(1, int(im.width * cao / im.height)), cao), Image.LANCZOS)

    def _nen(self):
        """Nền: vẽ bằng video-style-skill nếu có phong cách, không thì dải màu nen -> nen2 và vài đốm màu nhấn."""
        anh = nen_tu_phong_cach(self.pc)
        if anh is not None:
            return anh.convert("RGBA")
        img = Image.new("RGBA", (RONG, CAO), self.nen + (255,))
        if self.nen2 != self.nen:
            ve0 = ImageDraw.Draw(img)
            for yy in range(0, CAO, 8):
                ve0.rectangle([0, yy, RONG, yy + 8], fill=tron(self.nen, self.nen2, yy / CAO) + (255,))
        lop = Image.new("RGBA", (RONG, CAO), (0, 0, 0, 0))
        ve = ImageDraw.Draw(lop)
        for (cx, cy, r) in ((RONG * 0.9, 160, 360), (60, CAO * 0.55, 300), (RONG * 0.75, CAO - 120, 260)):
            for k in range(12, 0, -1):
                rr = r * k / 12
                ve.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=self.nhan + (int(5 + 2 * (12 - k) / 12),))
        return Image.alpha_composite(img, lop)

    def ve_linh_vat(self, khung, t_tong, to):
        if not self.lv:
            return
        mo = self.lv_mo is not None and to > 0.25
        im = self.lv_mo if mo else self.lv
        nhun = math.sin(t_tong * 2 * math.pi * 0.6) * 8
        bat = -to * 18
        sx = 1 + to * 0.04
        if sx != 1:
            im = im.resize((int(im.width * sx), int(im.height * (2 - sx))), Image.BILINEAR)
        hien = em(min(1.0, t_tong / 0.5))
        x = RONG - im.width - 30
        y = self.lv_day - im.height + nhun + bat + (1 - hien) * 300
        dan(khung, im, int(x), int(y))

    def bia(self):
        b = self.kb.get("bia") or {}
        img = self.nen_tinh.copy()
        ve = ImageDraw.Draw(img)
        chu = b.get("chu") or self.kb.get("tieu_de", "")
        x, r = LE, RONG - 2 * LE
        if b.get("anh") and (self.du_an / b["anh"]).is_file():
            anh = Image.open(self.du_an / b["anh"]).convert("RGB")
            tl = max(RONG / anh.width, CAO * 0.55 / anh.height)
            anh = anh.resize((int(anh.width * tl), int(anh.height * tl)), Image.LANCZOS)
            img.paste(anh.crop((0, 0, RONG, int(CAO * 0.55))), (0, 0))
            vung_y, vung_h = int(CAO * 0.55) + 60, int(CAO * 0.32)
        else:
            vung_y, vung_h = 380, CAO - 900
        ct = self.chu.anh_chu(self.hoa(chu), r, vung_h, 150, self.mau_chu, self.nhan, self.hoa_ds(b.get("tu_nhan", [])),
                              gian=1.08)
        img.alpha_composite(ct, (x, int(vung_y + (vung_h - ct.height) / 2)))
        if b.get("nhan"):
            ch = nghieng(chip(self.chu_nd, b["nhan"], 60, self.nhan, self.chu_tren_nhan))
            img.alpha_composite(ch, (int((RONG - ch.width) / 2), max(40, vung_y - 130)))
        if self.lv:
            dan(img, self.lv, RONG - self.lv.width - 30, CAO - self.lv.height - 230)
        if self.tai_khoan:
            f = self.chu.f(46)
            ve.text(((RONG - f.getlength(self.tai_khoan)) / 2, CAO - 170), self.tai_khoan, font=f, fill=self.mau_chu)
        return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser(description="Dựng video TikTok 9:16 từ kich-ban.json")
    ap.add_argument("du_an")
    ap.add_argument("--cau-hinh")
    ap.add_argument("--khong-giong", action="store_true", help="bỏ qua giọng đọc, chỉ ước lượng thời gian")
    ap.add_argument("--xem-truoc", action="store_true", help="chỉ xuất vài ảnh khung hình để xem nhanh")
    a = ap.parse_args()

    for cc in ("ffmpeg", "ffprobe"):
        if not shutil.which(cc):
            bao_loi(f"thiếu {cc}. Xem references/cai-dat.md")

    du_an = Path(a.du_an).resolve()
    file_kb = du_an / "kich-ban.json"
    if not file_kb.is_file():
        bao_loi(f"không thấy {file_kb}")
    kb = json.loads(file_kb.read_text(encoding="utf-8"))
    if not kb.get("canh"):
        bao_loi("kịch bản chưa có cảnh nào")
    file_ch = tim_cau_hinh(du_an, a.cau_hinh)
    cau_hinh = json.loads(file_ch.read_text(encoding="utf-8"))
    goc = file_ch.parent
    v = cau_hinh.get("video") or {}

    ten = kb.get("ten") or du_an.name
    xuat = du_an / "xuat"
    tam = xuat / "tam"
    tam.mkdir(parents=True, exist_ok=True)

    dung = Dung(cau_hinh, kb, du_an, goc)
    giong = chuan_bi_giong(cau_hinh, kb, du_an, a.khong_giong)

    # thời lượng từng cảnh
    canh_list, t = [], 0.0
    for i, (c, am) in enumerate(zip(kb["canh"], giong)):
        dai_giong = do_dai(am) if am else uoc_luong(c.get("loi") or c.get("chu", ""))
        dai = float(c.get("giay", dai_giong + 0.4))
        if c.get("loai") == "con-so":
            dai = max(dai, 2.2)
        canh = Canh(dung, c, i, t, dai, dai_giong)
        canh.am = am
        canh.dai_giong = dai_giong
        canh.phu_de = PhuDe(dung.chu_nd, c.get("phu_de") or c.get("loi", ""), 0.05, dai_giong,
                            dung.pd_st) if dung.hien_phu_de else None
        canh_list.append(canh)
        t += dai
    tong = t
    tong_khung = int(round(tong * FPS))

    # đường giọng: mỗi cảnh một đoạn, đệm im lặng cho đủ thời lượng cảnh
    doan = []
    for k, canh in enumerate(canh_list):
        ra = tam / f"giong-{k:02d}.wav"
        vao = (["-i", str(canh.am)] if canh.am else ["-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono"])
        chay(["ffmpeg", "-y", "-v", "error", *vao, "-af", f"apad,atrim=0:{canh.dai:.3f}", "-ac", "1", "-ar", str(SR), str(ra)])
        doan.append(ra)
    ds = tam / "giong.txt"
    ds.write_text("".join(f"file '{p.as_posix()}'\n" for p in doan), encoding="utf-8")
    giong_wav = tam / "giong.wav"
    chay(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(ds), "-c", "copy", str(giong_wav)])
    do_to = do_to_tung_khung(giong_wav, tong_khung) if dung.lv else [0.0] * tong_khung

    # vẽ khung hình
    def khung_luc(n):
        tt = n / FPS
        k = 0
        while k + 1 < len(canh_list) and tt >= canh_list[k + 1].bat_dau:
            k += 1
        canh = canh_list[k]
        tc = tt - canh.bat_dau
        img = dung.nen_tinh.copy()
        ve = ImageDraw.Draw(img, "RGBA")
        canh.ve(img, ve, tc)
        dung.ve_linh_vat(img, tt, do_to[min(n, len(do_to) - 1)])
        if canh.phu_de:
            canh.phu_de.ve(img, ve, tc)
        return img

    if a.xem_truoc:
        for canh in canh_list:
            n = int((canh.bat_dau + min(canh.dai * 0.7, canh.dai - 0.1)) * FPS)
            khung_luc(n).convert("RGB").save(xuat / f"xem-truoc-{canh.i + 1:02d}.jpg", quality=85)
        dung.bia().save(xuat / "bia.jpg", quality=92)
        print(f"Đã xuất ảnh xem trước vào {xuat}")
        return

    video_cam = tam / "hinh.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RONG}x{CAO}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", str(video_cam)], stdin=subprocess.PIPE)
    for n in range(tong_khung):
        p.stdin.write(khung_luc(n).convert("RGB").tobytes())
        if n % (FPS * 5) == 0:
            print(f"  khung {n}/{tong_khung}")
    p.stdin.close()
    if p.wait() != 0:
        bao_loi("ffmpeg hỏng khi ghi hình")

    # tiếng: giọng + hiệu ứng + nhạc nền (tự hạ nhạc khi có giọng)
    vao = ["-i", str(giong_wav)]
    loc = []
    nhan_mix = ["[0:a]"]
    so_vao = 1
    if v.get("hieu_ung_am", True):
        hu = tao_hieu_ung(tam / "hieu-ung")
        sk = [(canh.bat_dau + tt, ten_hu, vl) for canh in canh_list for tt, ten_hu, vl in canh.su_kien
              if canh.bat_dau + tt < tong]
        am_luong_hu = float(v.get("am_luong_hieu_ung", 0.6))
        for ten_hu in ("pop", "whoosh", "ding"):
            cua = [s for s in sk if s[1] == ten_hu]
            if not cua:
                continue
            vao += ["-i", str(hu[ten_hu])]
            nhan = [f"[{ten_hu}{j}]" for j in range(len(cua))]
            loc.append(f"[{so_vao}:a]asplit={len(cua)}" + "".join(nhan) if len(cua) > 1 else f"[{so_vao}:a]anull{nhan[0]}")
            for j, (tt, _, vl) in enumerate(cua):
                ms = int(tt * 1000)
                loc.append(f"{nhan[j]}adelay={ms}|{ms},volume={vl * am_luong_hu:.2f}[e{ten_hu}{j}]")
                nhan_mix.append(f"[e{ten_hu}{j}]")
            so_vao += 1
    nhac = duong_dan(goc, v.get("nhac_nen"))
    if nhac and nhac.is_file():
        vao += ["-stream_loop", "-1", "-i", str(nhac)]
        loc.insert(0, "[0:a]asplit=2[g0][gk]")
        nhan_mix[0] = "[g0]"
        loc.append(f"[{so_vao}:a]volume={float(v.get('am_luong_nhac', 0.12)) * 2.5:.2f},aformat=channel_layouts=mono[nh];"
                   f"[nh][gk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[nhac]")
        nhan_mix.append("[nhac]")
    elif v.get("nhac_nen"):
        print(f"Không thấy nhạc nền {nhac}, dựng không nhạc.")
    tieng = tam / "tieng.m4a"
    if len(nhan_mix) > 1:
        loc.append("".join(nhan_mix) + f"amix=inputs={len(nhan_mix)}:duration=first:normalize=0,alimiter=limit=0.95[ra]")
        chay(["ffmpeg", "-y", "-v", "error", *vao, "-filter_complex", ";".join(loc), "-map", "[ra]",
              "-t", f"{tong:.3f}", "-c:a", "aac", "-b:a", "192k", "-ac", "2", str(tieng)])
    else:
        chay(["ffmpeg", "-y", "-v", "error", "-i", str(giong_wav), "-c:a", "aac", "-b:a", "192k", "-ac", "2", str(tieng)])

    ket_qua = xuat / f"{ten}.mp4"
    chay(["ffmpeg", "-y", "-v", "error", "-i", str(video_cam), "-i", str(tieng), "-map", "0:v", "-map", "1:a",
          "-c", "copy", "-shortest", "-movflags", "+faststart", str(ket_qua)])
    dung.bia().save(xuat / "bia.jpg", quality=92)
    shutil.rmtree(tam, ignore_errors=True)
    print(f"Xong: {ket_qua} ({do_dai(ket_qua):.1f}s)")
    print(f"Ảnh bìa: {xuat / 'bia.jpg'}")


if __name__ == "__main__":
    main()
