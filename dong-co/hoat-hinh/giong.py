"""Sinh giọng đọc cho kịch bản hoạt hình (chạy bằng Python có VieNeu-TTS).

    python giong.py du-an/<ten> [--giong 5a] [--toc-do 1.05] [--lam-lai]

Đọc `kich-ban.json`, mỗi cảnh một câu (trường "loi"), giọng mặc định 5a = VieNeu "Hải Đăng".
Ghi vào du-an/<ten>/giong/:
  c00.wav, c01.wav...   từng câu
  giong.wav             cả bài, đã chèn nghỉ giữa các cảnh
  timing.json           {tong, cau: [{id, t0, t1}]}  → bộ dựng khớp cảnh theo đây
  bien-do.json          độ to theo từng khung 1/30 giây → miệng linh vật mấp máy theo giọng
Chỉ dùng thư viện chuẩn của Python (không cần numpy).
"""
import argparse, array, importlib.util, json, math, os, sys, wave
from pathlib import Path

TAO_GIONG = Path(os.environ.get("TAO_GIONG", str(Path(__file__).resolve().parent / "tao-giong.py")))
DAU, NGHI, CUOI = 0.45, 0.42, 1.6  # giây lặng: đầu bài, giữa các cảnh, cuối bài
FPS = 30


def doc_wav(p):
    with wave.open(str(p), "rb") as w:
        assert w.getsampwidth() == 2 and w.getnchannels() == 1, f"{p}: cần wav 16-bit mono"
        a = array.array("h"); a.frombytes(w.readframes(w.getnframes()))
        return a, w.getframerate()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("du_an")
    ap.add_argument("--giong", default=None)
    ap.add_argument("--toc-do", type=float, default=None)
    ap.add_argument("--lam-lai", action="store_true", help="sinh lại cả những câu đã có")
    a = ap.parse_args()

    da = Path(a.du_an)
    kb = json.loads((da / "kich-ban.json").read_text(encoding="utf-8"))
    giong = a.giong or kb.get("giong", "5a")
    ra = da / "giong"; ra.mkdir(exist_ok=True)

    # nhớ câu cũ để chỉ sinh lại câu đã đổi
    cu_p = ra / ".cau.json"
    cu = json.loads(cu_p.read_text(encoding="utf-8")) if cu_p.exists() else {}
    viec = []
    for i, c in enumerate(kb["canh"]):
        f = ra / f"c{i:02d}.wav"
        khoa = f"{giong}|{a.toc_do}|{c['loi']}"
        if a.lam_lai or not f.exists() or cu.get(f.name) != khoa:
            viec.append((c["loi"], str(f)))
            cu[f.name] = khoa
    if viec:
        if not TAO_GIONG.exists():
            sys.exit(f"Không thấy {TAO_GIONG}. Đặt biến TAO_GIONG trỏ tới tao-giong.py")
        spec = importlib.util.spec_from_file_location("tao_giong", TAO_GIONG)
        tg = importlib.util.module_from_spec(spec); spec.loader.exec_module(tg)
        print(f"Sinh {len(viec)} câu bằng giọng {giong}...", flush=True)
        tg.synthesize(giong, viec, a.toc_do)
        cu_p.write_text(json.dumps(cu, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        print("Giọng đã có sẵn, không đổi câu nào.")

    # ghép cả bài
    sr = None; tong = array.array("h"); cau = []
    def lang(giay):
        tong.extend([0] * int(round(giay * sr)))
    for i, c in enumerate(kb["canh"]):
        s, r = doc_wav(ra / f"c{i:02d}.wav")
        if sr is None:
            sr = r; lang(DAU)
        elif i:
            lang(NGHI)
        t0 = len(tong) / sr
        tong.extend(s)
        cau.append({"id": i, "t0": round(t0, 3), "t1": round(len(tong) / sr, 3)})
    lang(CUOI)
    with wave.open(str(ra / "giong.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(tong.tobytes())
    tg_ = len(tong) / sr
    (ra / "timing.json").write_text(json.dumps({"tong": round(tg_, 3), "cau": cau}, indent=1), encoding="utf-8")

    # biên độ theo khung hình (chuẩn hoá theo mức 95%)
    n = sr // FPS
    rms = []
    for k in range(0, len(tong), n):
        o = tong[k:k + n]
        rms.append(math.sqrt(sum(x * x for x in o[::4]) / max(1, len(o[::4]))))
    tran = sorted(rms)[int(len(rms) * 0.95)] or 1
    bd = [round(min(1.0, max(0.0, (v / tran - 0.08) / 0.92)), 3) for v in rms]
    (ra / "bien-do.json").write_text(json.dumps(bd), encoding="utf-8")
    print(f"Xong: {len(cau)} câu, {tg_:.1f} giây → {ra}")


if __name__ == "__main__":
    main()
