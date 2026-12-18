"""Thư viện vẽ dùng chung cho các phong cách (Pillow).

Skill video nào cũng có thể import file này để vẽ đúng nền, thẻ và phụ đề
của một phong cách, thay vì tự viết lại:

    import sys; sys.path.insert(0, "<đường dẫn>/video-style-skill/scripts")
    from ve import doc_phong_cach, ve_nen, ve_the, ve_phu_de, phong

Mọi kích thước tính theo khung 1080 px chiều ngang rồi nhân tỉ lệ, nên dùng
được cho cả khung dọc 1080x1920 lẫn khung ngang 1920x1080.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

GOC = Path(__file__).resolve().parent.parent
THU_MUC_PHONG_CACH = GOC / "phong-cach"
THU_MUC_PHONG_CHU = GOC / "phong-chu"


# ---------- đọc dữ liệu ----------

def doc_phong_cach(ma: str) -> dict:
    p = THU_MUC_PHONG_CACH / f"{ma}.json"
    if not p.is_file():
        raise FileNotFoundError(f"không có phong cách '{ma}' trong {THU_MUC_PHONG_CACH}")
    return json.loads(p.read_text(encoding="utf-8"))


def tat_ca_phong_cach() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(THU_MUC_PHONG_CACH.glob("*.json"))]


def duong_dan_phong(ten_file: str) -> Path:
    return THU_MUC_PHONG_CHU / ten_file


_bo_nho_phong: dict = {}


def phong(ten_file: str, co: int) -> ImageFont.FreeTypeFont:
    k = (ten_file, co)
    if k not in _bo_nho_phong:
        _bo_nho_phong[k] = ImageFont.truetype(str(duong_dan_phong(ten_file)), co)
    return _bo_nho_phong[k]


def rgb(ma: str) -> tuple:
    ma = ma.lstrip("#")
    if len(ma) == 3:
        ma = "".join(c * 2 for c in ma)
    return tuple(int(ma[i:i + 2], 16) for i in (0, 2, 4))


def tron_mau(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def do_sang(c):
    def kenh(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (kenh(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def tuong_phan(a, b) -> float:
    """Tỉ lệ tương phản WCAG giữa hai màu (1 đến 21)."""
    la, lb = sorted((do_sang(rgb(a) if isinstance(a, str) else a), do_sang(rgb(b) if isinstance(b, str) else b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def chu_tren(pc: dict, ma_nen: str) -> str:
    """Màu chữ đọc rõ trên một nền: ưu tiên mau.chu, nếu tương phản < 4.5 thì lấy màu tốt hơn."""
    m = pc["mau"]
    ung_vien = [m["chu"], m.get("chu_tren_phu") or m["chu"], m["nen"], "#111111", "#FFFFFF"]
    if tuong_phan(ung_vien[1], ma_nen) >= 4.5:
        return ung_vien[1]
    return max(ung_vien, key=lambda c: tuong_phan(c, ma_nen))


# ---------- nền ----------

def ve_nen(pc: dict, rong: int, cao: int, hat_giong: int = 7) -> Image.Image:
    """Vẽ nền theo pc['nen']['kieu']. Không bao giờ dùng chấm lưới (halftone)."""
    m = pc["mau"]
    nen, nen2 = rgb(m["nen"]), rgb(m.get("nen2") or m["nen"])
    khung = rgb(m["khung"])
    k = rong / 1080
    kieu = pc["nen"]["kieu"]
    rd = random.Random(hat_giong)

    anh = Image.new("RGB", (rong, cao), nen)
    d = ImageDraw.Draw(anh)

    def doc_chuyen_mau(a, b):
        for y in range(cao):
            d.line([(0, y), (rong, y)], fill=tron_mau(a, b, y / max(1, cao - 1)))

    def lop(alpha_mau, ve_fn, mo=0):
        lop_ = Image.new("RGBA", (rong, cao), (0, 0, 0, 0))
        ve_fn(ImageDraw.Draw(lop_), alpha_mau)
        if mo:
            lop_ = lop_.filter(ImageFilter.GaussianBlur(mo))
        anh.paste(lop_, (0, 0), lop_)

    if kieu in ("chuyen-mau", "song", "may", "tia", "cau-vong", "la", "mau-nuoc"):
        doc_chuyen_mau(nen, nen2)

    if kieu == "luoi":
        buoc = int(60 * k)
        def f(dd, c):
            for x in range(0, rong, buoc):
                dd.line([(x, 0), (x, cao)], fill=c, width=max(1, int(2 * k)))
            for y in range(0, cao, buoc):
                dd.line([(0, y), (rong, y)], fill=c, width=max(1, int(2 * k)))
        lop(khung + (40,), f)
    elif kieu == "dong-ke":
        buoc = int(64 * k)
        def f(dd, c):
            for y in range(buoc * 2, cao, buoc):
                dd.line([(0, y), (rong, y)], fill=c, width=max(1, int(2 * k)))
            dd.line([(int(110 * k), 0), (int(110 * k), cao)], fill=rgb(pc["mau"]["nhan"]) + (90,), width=max(1, int(3 * k)))
        lop(khung + (110,), f)
    elif kieu == "soc-cheo":
        buoc = int(90 * k)
        def f(dd, c):
            for x in range(-cao, rong, buoc):
                dd.polygon([(x, cao), (x + buoc // 2, cao), (x + buoc // 2 + cao, 0), (x + cao, 0)], fill=c)
        lop(khung + (28,), f)
    elif kieu == "ca-ro":
        buoc = int(120 * k)
        def f(dd, c):
            for x in range(0, rong, buoc * 2):
                dd.rectangle([x, 0, x + buoc, cao], fill=c)
            for y in range(0, cao, buoc * 2):
                dd.rectangle([0, y, rong, y + buoc], fill=c)
        lop(rgb(pc["mau"]["nhan"]) + (22,), f)
    elif kieu == "tia":
        cx, cy = rong // 2, int(cao * 0.42)
        def f(dd, c):
            n = 24
            for i in range(0, n, 2):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                r = max(rong, cao) * 1.5
                dd.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * math.cos(a1), cy + r * math.sin(a1))], fill=c)
        lop(khung + (34,), f)
    elif kieu == "song":
        def f(dd, c):
            for j in range(4):
                y0 = cao * (0.70 + j * 0.08)
                pts = [(x, y0 + math.sin(x / rong * 2 * math.pi * 1.5 + j) * 40 * k) for x in range(0, rong + 10, 10)]
                dd.polygon(pts + [(rong, cao), (0, cao)], fill=c)
        lop(khung + (60,), f)
    elif kieu == "may":
        def f(dd, c):
            for _ in range(7):
                x, y, r = rd.randint(0, rong), rd.randint(0, cao), int(rd.randint(80, 170) * k)
                for dx in (-r, 0, r):
                    dd.ellipse([x + dx - r, y - r // 1.4, x + dx + r, y + r // 1.4], fill=c)
        lop((255, 255, 255, 70), f, mo=int(6 * k))
    elif kieu == "la":
        def f(dd, c):
            for _ in range(9):
                x, y, r = rd.randint(0, rong), rd.randint(0, cao), int(rd.randint(60, 140) * k)
                dd.ellipse([x - r, y - r // 2.6, x + r, y + r // 2.6], fill=c)
        lop(rgb(pc["mau"]["nhan"]) + (34,), f, mo=int(2 * k))
    elif kieu == "mau-nuoc":
        def f(dd, c):
            for mau_ in (pc["mau"]["nhan"], pc["mau"]["nut"], pc["mau"]["khung"]):
                for _ in range(3):
                    x, y, r = rd.randint(0, rong), rd.randint(0, cao), int(rd.randint(150, 320) * k)
                    dd.ellipse([x - r, y - r, x + r, y + r], fill=rgb(mau_) + (40,))
        lop(None, f, mo=int(40 * k))
    elif kieu == "cau-vong":
        def f(dd, c):
            mau_ = [pc["mau"]["nhan"], pc["mau"]["nut"], pc["mau"]["khung"], pc["mau"]["chu_phu"]]
            cx, cy = rong // 2, cao + int(150 * k)
            for i, mm in enumerate(mau_):
                r = int((900 - i * 90) * k)
                dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb(mm) + (150,))
            r = int(540 * k)
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=nen + (255,))
        lop(None, f)
    elif kieu == "giay" or kieu == "hat-phim" or kieu == "bang":
        manh = {"giay": 10, "hat-phim": 22, "bang": 14}[kieu]
        nhieu = Image.effect_noise((rong // 2, cao // 2), manh).resize((rong, cao)).convert("L")
        lop_ = Image.new("RGBA", (rong, cao), (255, 255, 255, 0))
        trang = Image.new("RGBA", (rong, cao), (255, 255, 255, 255) if kieu != "giay" else (0, 0, 0, 255))
        mat_na = nhieu.point(lambda v: max(0, v - 128) // (3 if kieu == "giay" else 4))
        anh.paste(trang, (0, 0), mat_na)
        if kieu == "hat-phim":
            dd = ImageDraw.Draw(anh)
            w = int(70 * k)
            dd.rectangle([0, 0, w, cao], fill=(10, 8, 6))
            dd.rectangle([rong - w, 0, rong, cao], fill=(10, 8, 6))
            for y in range(int(20 * k), cao, int(90 * k)):
                for x in (int(18 * k), rong - w + int(18 * k)):
                    dd.rounded_rectangle([x, y, x + int(34 * k), y + int(46 * k)], radius=int(6 * k), fill=nen2)
    return anh


# ---------- thẻ ----------

def ve_the(anh: Image.Image, pc: dict, hop, mau_nen=None, k: float = 1.0):
    """Vẽ thẻ (card) theo pc['the']: bo góc, viền, bóng mem/cung/phat-sang/khong."""
    the = pc["the"]
    m = pc["mau"]
    x0, y0, x1, y1 = [int(v) for v in hop]
    bo = int(the["bo_goc"] * k)
    vien = int(the["vien"] * k)
    nen_the = rgb(mau_nen or m["phu"])
    bong = the["bong"]
    if bong == "cung":
        lech = int(14 * k)
        ImageDraw.Draw(anh).rounded_rectangle([x0 + lech, y0 + lech, x1 + lech, y1 + lech], radius=bo, fill=rgb(m["khung"]))
    elif bong in ("mem", "phat-sang"):
        lop = Image.new("RGBA", anh.size, (0, 0, 0, 0))
        mau_bong = (0, 0, 0, 70) if bong == "mem" else rgb(m["khung"]) + (170,)
        lech = int(12 * k) if bong == "mem" else 0
        ImageDraw.Draw(lop).rounded_rectangle([x0, y0 + lech, x1, y1 + lech], radius=bo, fill=mau_bong)
        lop = lop.filter(ImageFilter.GaussianBlur(int(22 * k)))
        anh.paste(lop, (0, 0), lop)
    d = ImageDraw.Draw(anh)
    d.rounded_rectangle([x0, y0, x1, y1], radius=bo, fill=nen_the,
                        outline=rgb(m["khung"]) if vien else None, width=vien or 0)


# ---------- chữ ----------

def ngat_dong(chu: str, f, rong: int) -> list[str]:
    dong, cur = [], ""
    for tu in chu.split():
        thu = f"{cur} {tu}".strip()
        if f.getlength(thu) <= rong or not cur:
            cur = thu
        else:
            dong.append(cur)
            cur = tu
    if cur:
        dong.append(cur)
    return dong


def ve_phu_de(anh: Image.Image, pc: dict, chu: str, tu_dang_doc: int = -1, k: float = 1.0, y_giua=None):
    """Vẽ một dòng phụ đề theo pc['phu_de'].

    tu_dang_doc: vị trí từ đang đọc (đếm từ 0) để tô màu kiểu karaoke/noi-tu; -1 = không tô.
    Kiểu: hop (hộp nền), vien (chữ viền dày), karaoke (tô từ đang đọc),
    noi-tu (từ đang đọc phóng to + màu), toi-gian (chữ có bóng mờ), bang-dinh (dải băng dính).
    """
    pd = pc["phu_de"]
    rong, cao = anh.size
    if pd["chu_hoa"]:
        chu = chu.upper()
    tu = chu.split()
    co = int(64 * k)
    toi_da = rong - int(120 * k)
    while True:
        f = phong(pc["phong_chu"]["tieu_de"], co)
        f_to = phong(pc["phong_chu"]["tieu_de"], int(co * 1.18))
        if f_to.getlength(chu) + f.getlength(" ") <= toi_da or co <= 24:
            break
        co -= 2
    if y_giua is None:
        y_giua = {"duoi": cao * 0.80, "giua": cao * 0.58, "tren": cao * 0.18}[pd["vi_tri"]]
    cach = f.getlength(" ")
    do_rong = [((f_to if (pd["kieu"] == "noi-tu" and i == tu_dang_doc) else f).getlength(w)) for i, w in enumerate(tu)]
    tong = sum(do_rong) + cach * (len(tu) - 1)
    x = (rong - tong) / 2
    d = ImageDraw.Draw(anh)
    nen, mau_chu, mau_to = rgb(pd["nen"]), rgb(pd["chu"]), rgb(pd["to"])
    dem = int(26 * k)
    if pd["kieu"] in ("hop", "karaoke"):
        d.rounded_rectangle([x - dem, y_giua - co * 0.75, x + tong + dem, y_giua + co * 0.75], radius=int(22 * k), fill=nen)
    elif pd["kieu"] == "bang-dinh":
        lop = Image.new("RGBA", anh.size, (0, 0, 0, 0))
        ImageDraw.Draw(lop).polygon([(x - dem * 1.4, y_giua - co * 0.7), (x + tong + dem * 1.6, y_giua - co * 0.82),
                                     (x + tong + dem * 1.2, y_giua + co * 0.72), (x - dem, y_giua + co * 0.82)], fill=nen + (225,))
        anh.paste(lop, (0, 0), lop)
    elif pd["kieu"] == "toi-gian":
        lop = Image.new("RGBA", anh.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(lop)
        xx = x
        for i, w in enumerate(tu):
            dl.text((xx + 3 * k, y_giua + 4 * k), w, font=f, fill=nen + (200,), anchor="lm")
            xx += do_rong[i] + cach
        lop = lop.filter(ImageFilter.GaussianBlur(int(6 * k)))
        anh.paste(lop, (0, 0), lop)
    for i, w in enumerate(tu):
        dang = i == tu_dang_doc
        ff = f_to if (pd["kieu"] == "noi-tu" and dang) else f
        mau = mau_to if dang and pd["kieu"] in ("karaoke", "noi-tu", "vien", "toi-gian", "bang-dinh") else mau_chu
        if pd["kieu"] == "karaoke" and dang:
            d.rounded_rectangle([x - 8 * k, y_giua - co * 0.62, x + do_rong[i] + 8 * k, y_giua + co * 0.62], radius=int(12 * k), fill=mau_to)
            mau = nen
        vien = int(7 * k) if pd["kieu"] in ("vien", "noi-tu") else 0
        d.text((x, y_giua), w, font=ff, fill=mau, anchor="lm", stroke_width=vien, stroke_fill=nen)
        x += do_rong[i] + cach
