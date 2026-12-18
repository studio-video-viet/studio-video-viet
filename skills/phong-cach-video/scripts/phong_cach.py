"""Chọn, xem và áp phong cách video vào cấu hình của skill làm video.

    python scripts/phong_cach.py danh-sach [--nhom cong-nghe]
    python scripts/phong_cach.py xem <mã>
    python scripts/phong_cach.py goi-y "review nồi chiên không dầu"
    python scripts/phong_cach.py ap-dung <mã> --cau-hinh đường/dẫn/cau-hinh.json [--kieu tiktok|affiliate] [--chep-phong]
    python scripts/phong_cach.py kiem-tra
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ve import THU_MUC_PHONG_CHU, doc_phong_cach, tat_ca_phong_cach, tuong_phan  # noqa: E402

NHOM = {
    "toi-gian": "Tối giản, sạch",
    "cong-nghe": "Công nghệ",
    "nang-luong": "Năng lượng, bán hàng",
    "doi-song": "Đời sống, ấm áp",
    "sang-trong": "Sang trọng",
    "hoai-co": "Hoài cổ, văn hoá",
    "chu-de": "Theo chủ đề",
}
KIEU_NEN = {"tron", "chuyen-mau", "luoi", "dong-ke", "soc-cheo", "ca-ro", "tia", "song", "may", "la",
            "mau-nuoc", "cau-vong", "giay", "hat-phim", "bang"}
KIEU_VAO = {"truot-len", "truot-ngang", "hien-dan", "phong-to", "nay", "go-chu", "ve-net"}
KIEU_CHUYEN = {"cat", "mo-dan", "lia", "xoa", "nhap-nhay", "phong-to"}
KIEU_PHU_DE = {"hop", "vien", "karaoke", "noi-tu", "toi-gian", "bang-dinh"}
KIEU_BONG = {"khong", "mem", "cung", "phat-sang"}
MAU_BAT_BUOC = ["nen", "nen2", "chu", "chu_phu", "nhan", "chu_tren_nhan", "phu", "chu_tren_phu", "khung", "nut", "chu_tren_nut"]


def bo_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower()).replace("đ", "d")
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


# ---------- lệnh ----------

def lenh_danh_sach(a):
    ds = tat_ca_phong_cach()
    for nhom, ten_nhom in NHOM.items():
        if a.nhom and a.nhom != nhom:
            continue
        trong = [p for p in ds if p["nhom"] == nhom]
        if not trong:
            continue
        print(f"\n## {ten_nhom} ({nhom})")
        for p in trong:
            print(f"  {p['id']:22s} {p['ten']:24s} {', '.join(p['hop_voi'][:4])}")
    print(f"\nTổng: {len(ds)} phong cách. Ảnh xem trước: xem-truoc/<mã>.jpg, bảng tổng: xem-truoc/bang-tong.jpg")


def lenh_xem(a):
    print(json.dumps(doc_phong_cach(a.ma), ensure_ascii=False, indent=2))


def diem(p: dict, cau: str) -> float:
    c = bo_dau(cau)
    d = 0.0
    for tu in p["hop_voi"]:
        t = bo_dau(tu)
        if t in c:
            d += 3 + len(t) / 10
        else:
            d += sum(0.6 for w in t.split() if len(w) > 2 and w in c.split())
    for tu in p.get("khong_hop", []):
        if bo_dau(tu) in c:
            d -= 5
    d += sum(0.3 for w in bo_dau(p["mo_ta"]).split() if len(w) > 3 and w in c.split())
    return d


def lenh_goi_y(a):
    ds = sorted(tat_ca_phong_cach(), key=lambda p: diem(p, a.chu_de), reverse=True)
    tot = [p for p in ds if diem(p, a.chu_de) > 0][: a.so] or [doc_phong_cach("toi-gian-sang")]
    for i, p in enumerate(tot, 1):
        print(f"{i}. {p['id']} — {p['ten']}: {p['mo_ta']}")
    if not any(diem(p, a.chu_de) > 0 for p in ds):
        print("(không khớp từ khoá nào, gợi ý mặc định)")


def doan_kieu(ch: dict) -> str:
    if "giao_dien" in ch:
        return "affiliate"
    return "tiktok"


def lenh_ap_dung(a):
    p = doc_phong_cach(a.ma)
    file_ch = Path(a.cau_hinh)
    ch = json.loads(file_ch.read_text(encoding="utf-8")) if file_ch.is_file() else {}
    kieu = a.kieu or doan_kieu(ch)

    phong_td = THU_MUC_PHONG_CHU / p["phong_chu"]["tieu_de"]
    phong_nd = THU_MUC_PHONG_CHU / p["phong_chu"]["noi_dung"]
    if a.chep_phong:
        dich = file_ch.parent / "phong-chu"
        dich.mkdir(parents=True, exist_ok=True)
        for f in {phong_td, phong_nd}:
            shutil.copy2(f, dich / f.name)
        phong_td, phong_nd = dich / phong_td.name, dich / phong_nd.name
    phan_chung = {
        "phong_cach": p["id"],
        "nguon_phong_cach": "video-style-skill",
        "mau": dict(p["mau"]),
        "phong_chu": str(phong_td.resolve()),
        "phong_chu_noi_dung": str(phong_nd.resolve()),
        "chu_hoa_tieu_de": p["phong_chu"]["chu_hoa_tieu_de"],
        "nen": p["nen"],
        "the": p["the"],
        "chuyen_dong": p["chuyen_dong"],
        "phu_de": p["phu_de"],
        "bo_cuc": p["bo_cuc"],
    }
    if kieu == "tiktok":
        hinh = ch.setdefault("hinh", {})
        linh_vat = hinh.get("linh_vat")
        hinh.update(phan_chung)
        if linh_vat is not None:
            hinh["linh_vat"] = linh_vat
    else:
        gd = ch.setdefault("giao_dien", {})
        gd.update(phan_chung)
        gd["mau_chinh"] = p["mau"]["nhan"]
        gd["mau_nut"] = p["mau"]["nut"]
    ch["giong_van"] = p["noi_dung"]
    file_ch.parent.mkdir(parents=True, exist_ok=True)
    file_ch.write_text(json.dumps(ch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã áp phong cách '{p['ten']}' ({p['id']}) vào {file_ch} (kiểu {kieu}).")


def kiem_mot(p: dict) -> list[str]:
    loi = []
    m = p.get("mau", {})
    for k in MAU_BAT_BUOC:
        if k not in m:
            loi.append(f"thiếu mau.{k}")
    if loi:
        return loi
    for ten, f in p["phong_chu"].items():
        if ten != "chu_hoa_tieu_de" and not (THU_MUC_PHONG_CHU / f).is_file():
            loi.append(f"không có phông {f}")
    if p["nhom"] not in NHOM:
        loi.append(f"nhóm lạ {p['nhom']}")
    for gia_tri, hop_le, ten in ((p["nen"]["kieu"], KIEU_NEN, "nen.kieu"), (p["chuyen_dong"]["vao"], KIEU_VAO, "chuyen_dong.vao"),
                                 (p["chuyen_dong"]["chuyen_canh"], KIEU_CHUYEN, "chuyen_dong.chuyen_canh"),
                                 (p["phu_de"]["kieu"], KIEU_PHU_DE, "phu_de.kieu"), (p["the"]["bong"], KIEU_BONG, "the.bong")):
        if gia_tri not in hop_le:
            loi.append(f"{ten} = {gia_tri} không hợp lệ")
    # chữ trên nhãn số và nút luôn to, đậm: dùng ngưỡng chữ lớn của WCAG (3.0)
    can = [("chu", "nen", 4.5), ("chu", "nen2", 4.5), ("chu_tren_nhan", "nhan", 3.0),
           ("chu_tren_phu", "phu", 4.5), ("chu_tren_nut", "nut", 3.0)]
    for a_, b_, nguong in can:
        tp = tuong_phan(m[a_], m[b_])
        if tp < nguong:
            loi.append(f"tương phản {a_}/{b_} = {tp:.1f} < {nguong}")
    pd = p["phu_de"]
    # hop/karaoke/bang-dinh: chữ nằm trên hộp màu pd.nen; vien/noi-tu: chữ có viền dày màu pd.nen;
    # toi-gian: chữ nằm thẳng trên nền video
    nen_pd = m["nen"] if pd["kieu"] == "toi-gian" else pd["nen"]
    if tuong_phan(pd["chu"], nen_pd) < 4.5:
        loi.append(f"phụ đề khó đọc ({tuong_phan(pd['chu'], nen_pd):.1f})")
    # từ đang đọc: karaoke = chữ màu pd.nen trên ô màu pd.to; kiểu khác = chữ màu pd.to
    tp_to = tuong_phan(pd["to"], pd["nen"] if pd["kieu"] != "toi-gian" else m["nen"])
    if tp_to < 3.0:
        loi.append(f"màu tô từ đang đọc khó thấy ({tp_to:.1f})")
    return loi


def lenh_kiem_tra(a):
    ds = tat_ca_phong_cach()
    ma = [p["id"] for p in ds]
    tong_loi = 0
    if len(ma) != len(set(ma)):
        print("Trùng mã phong cách!")
        tong_loi += 1
    for p in ds:
        for l in kiem_mot(p):
            print(f"{p['id']}: {l}")
            tong_loi += 1
    print(f"{len(ds)} phong cách, {tong_loi} lỗi.")
    sys.exit(1 if tong_loi else 0)


def main():
    ap = argparse.ArgumentParser(description="Bộ phong cách video dùng chung")
    sp = ap.add_subparsers(dest="lenh", required=True)
    x = sp.add_parser("danh-sach"); x.add_argument("--nhom"); x.set_defaults(fn=lenh_danh_sach)
    x = sp.add_parser("xem"); x.add_argument("ma"); x.set_defaults(fn=lenh_xem)
    x = sp.add_parser("goi-y"); x.add_argument("chu_de"); x.add_argument("--so", type=int, default=3); x.set_defaults(fn=lenh_goi_y)
    x = sp.add_parser("ap-dung"); x.add_argument("ma"); x.add_argument("--cau-hinh", required=True)
    x.add_argument("--kieu", choices=["tiktok", "affiliate"]); x.add_argument("--chep-phong", action="store_true")
    x.set_defaults(fn=lenh_ap_dung)
    x = sp.add_parser("kiem-tra"); x.set_defaults(fn=lenh_kiem_tra)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
