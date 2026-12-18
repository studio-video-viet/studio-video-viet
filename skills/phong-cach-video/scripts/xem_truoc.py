"""Vẽ ảnh xem trước cho từng phong cách và một bảng tổng.

    python scripts/xem_truoc.py                 # vẽ tất cả -> xem-truoc/<id>.jpg + xem-truoc/bang-tong.jpg
    python scripts/xem_truoc.py am-cung neon-dem  # chỉ vẽ vài phong cách
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ve import (GOC, chu_tren, ngat_dong, phong, rgb, tat_ca_phong_cach, doc_phong_cach,  # noqa: E402
                ve_nen, ve_phu_de, ve_the)

RONG, CAO = 720, 1280
K = RONG / 1080
RA = GOC / "xem-truoc"

TIEU_DE = "3 công cụ giúp bạn tiết kiệm 2 giờ mỗi ngày"
MUC = ["Tự viết ghi chú cuộc họp", "Dọn hộp thư trong 5 phút", "Tóm tắt tài liệu dài"]
PHU_DE = "Cái thứ hai mình dùng mỗi sáng"


def ve_mot(pc: dict) -> Image.Image:
    m = pc["mau"]
    f_td, f_nd = pc["phong_chu"]["tieu_de"], pc["phong_chu"]["noi_dung"]
    anh = ve_nen(pc, RONG, CAO)
    d = ImageDraw.Draw(anh)
    le = int(pc["bo_cuc"]["le"] * K)
    can_trai = pc["bo_cuc"]["can"] == "trai"

    # tên kênh mẫu
    d.text((le, int(70 * K)), "@ten_kenh_cua_ban", font=phong(f_nd, int(34 * K)), fill=rgb(m["chu_phu"]))

    # tiêu đề
    td = TIEU_DE.upper() if pc["phong_chu"]["chu_hoa_tieu_de"] else TIEU_DE
    co = int(96 * K)
    while co > 40:
        f = phong(f_td, co)
        dong = ngat_dong(td, f, RONG - 2 * le)
        if len(dong) <= 4:
            break
        co -= 4
    y = int(170 * K)
    for i, dg in enumerate(dong):
        x = le if can_trai else (RONG - f.getlength(dg)) / 2
        mau = rgb(m["nhan"]) if i == len(dong) - 1 and m["nhan"] != m["nen"] else rgb(m["chu"])
        d.text((x, y), dg, font=f, fill=mau)
        y += int(co * 1.18)

    # thẻ danh sách
    y0 = y + int(40 * K)
    hop = (le, y0, RONG - le, y0 + int(560 * K))
    ve_the(anh, pc, hop, k=K)
    d = ImageDraw.Draw(anh)
    f_muc = phong(f_nd, int(44 * K))
    f_so = phong(f_td, int(44 * K))
    chu_tren_the = rgb(chu_tren(pc, m["phu"]))
    for i, muc in enumerate(MUC):
        cy = y0 + int((110 + i * 170) * K)
        r = int(42 * K)
        cx = le + int(80 * K)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb(m["nhan"]))
        d.text((cx, cy), str(i + 1), font=f_so, fill=rgb(m["chu_tren_nhan"]), anchor="mm")
        dong = ngat_dong(muc, f_muc, RONG - 2 * le - int(190 * K))
        for j, dg in enumerate(dong[:2]):
            d.text((cx + int(80 * K), cy + (j - (len(dong[:2]) - 1) / 2) * int(52 * K)), dg, font=f_muc, fill=chu_tren_the, anchor="lm")

    # nút
    f_nut = phong(f_td, int(40 * K))
    chu_nut = "Link ở mô tả"
    w = f_nut.getlength(chu_nut) + int(80 * K)
    nx = le if can_trai else (RONG - w) / 2
    ny = hop[3] + int(50 * K)
    d.rounded_rectangle([nx, ny, nx + w, ny + int(84 * K)], radius=min(int(42 * K), int(pc["the"]["bo_goc"] * K) + 4),
                        fill=rgb(m["nut"]))
    d.text((nx + w / 2, ny + int(42 * K)), chu_nut, font=f_nut, fill=rgb(m["chu_tren_nut"]), anchor="mm")

    # phụ đề mẫu (tô từ thứ 3)
    ve_phu_de(anh, pc, PHU_DE, tu_dang_doc=2, k=K,
              y_giua=CAO * (0.88 if pc["phu_de"]["vi_tri"] == "duoi" else 0.885))
    return anh


def chu_thich(pc: dict, anh: Image.Image) -> Image.Image:
    """Thêm dải chú thích (tên, mã, bảng màu, chuyển động) dưới ảnh."""
    cao_dai = 190
    ra = Image.new("RGB", (RONG, CAO + cao_dai), (250, 250, 250))
    ra.paste(anh, (0, 0))
    d = ImageDraw.Draw(ra)
    f1 = phong("BeVietnamPro-800.ttf", 40)
    f2 = phong("BeVietnamPro-500.ttf", 24)
    d.text((28, CAO + 22), pc["ten"], font=f1, fill=(17, 17, 17))
    d.text((28, CAO + 76), f"mã: {pc['id']}   ·   phông: {pc['phong_chu']['tieu_de'].rsplit('-', 1)[0]}", font=f2, fill=(80, 80, 80))
    cd = pc["chuyen_dong"]
    d.text((28, CAO + 110), f"{cd['vao']} · {cd['chuyen_canh']} · nhịp {cd['nhip']} · phụ đề {pc['phu_de']['kieu']}",
           font=f2, fill=(80, 80, 80))
    x = 28
    for ten in ("nen", "chu", "nhan", "phu", "khung", "nut"):
        d.rounded_rectangle([x, CAO + 146, x + 70, CAO + 176], radius=8, fill=rgb(pc["mau"][ten]), outline=(200, 200, 200))
        x += 82
    return ra


def bang_tong(ds: list[dict]):
    cot = 8
    w, h = 270, 480
    hang = (len(ds) + cot - 1) // cot
    nhan_h = 56
    tong = Image.new("RGB", (cot * w + (cot + 1) * 16, hang * (h + nhan_h) + (hang + 1) * 16 + 90), (245, 245, 245))
    d = ImageDraw.Draw(tong)
    d.text((16, 24), f"{len(ds)} phong cách video · video-style-skill", font=phong("BeVietnamPro-800.ttf", 44), fill=(17, 17, 17))
    for i, pc in enumerate(ds):
        r, c = divmod(i, cot)
        x = 16 + c * (w + 16)
        y = 90 + 16 + r * (h + nhan_h + 16)
        nho = Image.open(RA / f"{pc['id']}.jpg").crop((0, 0, RONG, CAO)).resize((w, h), Image.LANCZOS)
        tong.paste(nho, (x, y))
        d.text((x, y + h + 6), pc["ten"], font=phong("BeVietnamPro-800.ttf", 22), fill=(17, 17, 17))
        d.text((x, y + h + 32), pc["id"], font=phong("BeVietnamPro-500.ttf", 17), fill=(110, 110, 110))
    tong.save(RA / "bang-tong.jpg", quality=85, optimize=True)


def main():
    RA.mkdir(exist_ok=True)
    chon = sys.argv[1:]
    ds = [doc_phong_cach(x) for x in chon] if chon else tat_ca_phong_cach()
    for pc in ds:
        chu_thich(pc, ve_mot(pc)).save(RA / f"{pc['id']}.jpg", quality=86, optimize=True)
        print("đã vẽ", pc["id"])
    if not chon:
        bang_tong(ds)
        print("đã vẽ bang-tong.jpg")


if __name__ == "__main__":
    main()
