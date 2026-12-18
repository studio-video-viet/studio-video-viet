"""Một lệnh ra video TikTok hoạt hình hoàn chỉnh.

    python lam-video.py du-an/<ten> [--phong-cach nha-am] [--bo-giong | --giu-giong] [--nhac vui|em|khong] [--luong 4]

Các bước: giọng đọc (VieNeu, giọng trong kich-ban.json, mặc định 5a Hải Đăng)
→ dựng hình (render.mjs) → nhạc + hiệu ứng (am-thanh.py) → ghép, chuẩn âm lượng -14 LUFS.
Kết quả: du-an/<ten>/xuat/<ten>_<phong-cach>.mp4 (1080x1920, 30 khung/giây).
"""
import argparse, json, os, re, shutil, subprocess, sys
from pathlib import Path

GOC = Path(__file__).resolve().parent
ENV_NUMPY = Path(os.environ.get("PYTHON_NUMPY", sys.executable))  # có numpy sẵn


def chay(*lenh):
    print("›", " ".join(map(str, lenh)), flush=True)
    subprocess.run([str(x) for x in lenh], check=True, cwd=GOC)


def python_co_numpy():
    try:
        import numpy  # noqa
        return sys.executable
    except ImportError:
        if ENV_NUMPY.exists(): return str(ENV_NUMPY)
        sys.exit("Cần numpy: pip install numpy")


def tim_ffmpeg():
    for f in [shutil.which("ffmpeg"), os.environ.get("FFMPEG")]:
        if f and Path(f).exists(): return f
    sys.exit("Không tìm thấy ffmpeg")


def chon_phong_cach(kb):
    """Cùng luật với engine/chon-phong-cach.js"""
    if kb.get("phong_cach") and kb["phong_cach"] != "tu-dong":
        return kb["phong_cach"]
    luat = json.loads((GOC / "phong-cach" / "chon.json").read_text(encoding="utf-8"))
    van = " ".join(x for x in [kb.get("tieu_de"), kb.get("chu_de")] + [v for c in kb["canh"] for v in (c.get("chu"), c.get("loi"))] if x).lower()
    tot = None
    for l in luat["luat"]:
        n = sum(len(re.findall(rf"(?<!\w){re.escape(k)}(?!\w)", van)) for k in l["tu_khoa"])
        if n and (not tot or n > tot[0] or (n == tot[0] and l["diem"] > tot[1])):
            tot = (n, l["diem"], l["phong_cach"])
    return tot[2] if tot else luat["mac_dinh"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("du_an")
    ap.add_argument("--phong-cach")
    ap.add_argument("--bo-giong", action="store_true", help="không sinh giọng (dùng thời lượng ước lượng)")
    ap.add_argument("--giu-giong", action="store_true", help="dùng giọng đã có trong giong/, không sinh lại")
    ap.add_argument("--nhac")
    ap.add_argument("--luong", default="4")
    a = ap.parse_args()
    da = Path(a.du_an).resolve()
    kb = json.loads((da / "kich-ban.json").read_text(encoding="utf-8"))
    pc = a.phong_cach or chon_phong_cach(kb)
    print(f"Phong cách: {pc}", flush=True)

    if not a.bo_giong and not a.giu_giong:
        chay(sys.executable, "giong.py", da)
    lenh = ["node", "render.mjs", "video", da, "--phong-cach", pc, "--luong", a.luong]
    if a.bo_giong: lenh.append("--khong-giong")
    chay(*lenh)
    chay(*(lenh[:2] + ["bia"] + lenh[3:6] + (["--khong-giong"] if a.bo_giong else [])))
    am = [python_co_numpy(), "am-thanh.py", da]
    if a.nhac: am += ["--nhac", a.nhac]
    if a.bo_giong:
        g = da / "giong" / "giong.wav"
        if g.exists(): sys.exit("Đang có giọng cũ trong giong/ nhưng chạy --bo-giong: xoá thư mục giong/ hoặc bỏ --bo-giong")
    chay(*am)
    ra = da / "xuat" / f"{da.name}_{pc}.mp4"
    chay(tim_ffmpeg(), "-y", "-loglevel", "error", "-i", da / "xuat" / "hinh.mp4", "-i", da / "xuat" / "am-thanh.wav",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
         "-shortest", "-movflags", "+faststart", ra)
    # bản nhẹ dưới 9,5 MB để tải lên qua trình duyệt (công cụ tải file giới hạn 10 MB)
    if ra.stat().st_size > 9.5e6:
        sk = json.loads((da / "su-kien.json").read_text(encoding="utf-8"))
        kbps = int(9.0e6 * 8 / 1000 / sk["dur"]) - 160
        nhe = ra.with_name(ra.stem + "_nhe.mp4")
        chay(tim_ffmpeg(), "-y", "-loglevel", "error", "-i", ra, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k",
             "-maxrate", f"{int(kbps * 1.3)}k", "-bufsize", f"{kbps * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
             "-movflags", "+faststart", nhe)
        print(f"Bản nhẹ để đăng: {nhe} ({nhe.stat().st_size / 1e6:.1f} MB)")
    print(f"\nXONG: {ra}")


if __name__ == "__main__":
    main()
