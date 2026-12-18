"""Đọc kịch bản tiếng Việt thành giọng nói bằng VieNeu-TTS (chạy offline, CPU được).

Cách dùng:
  python scripts/doc_giong.py --danh-sach
  python scripts/doc_giong.py du-an/<ten> [--giong hai-dang] [--toc-do 1.05] [--lam-lai] [--timing]
  python scripts/doc_giong.py --text "Xin chào cả nhà" --out chao.wav [--giong truc-ly]

Với một dự án, script đọc du-an/<ten>/kich-ban.json:
  - kb["canh"][i]["loi"]  → giong/canh-01.wav, canh-02.wav ... (đánh số theo vị trí cảnh, bắt đầu từ 1)
  - kb["ket"]["loi"]      → giong/ket.wav (nếu có mục "ket" ở ngoài cùng)
  - cảnh cuối có "loai"/"type" = "ket" cũng được ghi thêm thành giong/ket.wav
  - bỏ qua cảnh không có "loi" hoặc đã có "am_thanh" (bản thu của chính bạn)
Giọng lấy theo thứ tự: --giong, kb["giong"] (chuỗi hoặc {"ten_giong": ...}), mặc định trong giong.json.
Chỉ sinh lại câu đã đổi (nhớ trong giong/.cau.json). --timing ghi thêm giong/timing.json (độ dài từng file).
--toc-do khác 1 cần ffmpeg trong PATH.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time, unicodedata, wave
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
DANH_MUC = json.loads((GOC / "giong.json").read_text(encoding="utf-8"))


def bo_dau(s):
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower().replace(" ", "-")


def tim_giong(ma):
    """Nhận mã (truc-ly), tên có dấu (Trúc Ly) hoặc không dấu → mục trong giong.json."""
    ma = ma or DANH_MUC["mac_dinh"]
    k = bo_dau(ma.strip())
    for g in DANH_MUC["giong"]:
        if k in (g["ma"], bo_dau(g["ten"])):
            return g
    sys.exit(f"Không có giọng '{ma}'. Xem: python scripts/doc_giong.py --danh-sach")


def danh_sach():
    print(f"{'mã':14} {'tên':14} {'giới':5} {'vùng':6} kiểu")
    for g in DANH_MUC["giong"]:
        sao = " *" if g["goi_y"] else ""
        md = " (mặc định)" if g["ma"] == DANH_MUC["mac_dinh"] else ""
        print(f"{g['ma']:14} {g['ten']:14} {g['gioi']:5} {g['vung']:6} {g['kieu']}{sao}{md}")
    print("* = đã nghe thử, khuyên dùng")


class Doc:
    """Nạp model một lần, đọc nhiều câu."""

    def __init__(self):
        try:
            from vieneu import Vieneu
        except ImportError:
            sys.exit("Chưa cài VieNeu-TTS. Chạy: pip install -r requirements.txt")
        print("Đang nạp VieNeu-TTS (lần đầu sẽ tải model từ Hugging Face)...", flush=True)
        self.tts = Vieneu()
        self._preset = {}

    def _voice(self, ten):
        if ten not in self._preset:
            self._preset[ten] = None
            try:
                ds = self.tts.list_preset_voices()
                for nhan, vid in ds:
                    if ten.lower() in (str(nhan).lower(), str(vid).lower()) or str(nhan).lower().startswith(ten.lower()):
                        self._preset[ten] = self.tts.get_preset_voice(vid)
                        break
            except Exception:
                pass
        return self._preset[ten]

    def doc(self, text, giong, out_wav):
        try:
            audio = self.tts.infer(text, voice=giong["ten"])
        except Exception:
            v = self._voice(giong["ten"])
            if v is None:
                raise SystemExit(f"Bản vieneu đang cài không có giọng '{giong['ten']}'. Hãy nâng cấp: pip install -U vieneu")
            audio = self.tts.infer(text=text, voice=v)
        self.tts.save(audio, str(out_wav))


def doi_toc_do(src, dst, toc_do):
    """Chuẩn hoá về wav 16-bit mono, đổi tốc độ nếu cần."""
    ff = shutil.which("ffmpeg")
    if not ff:
        if abs(toc_do - 1) > 1e-3:
            print("! Không có ffmpeg: giữ tốc độ gốc.", file=sys.stderr)
        shutil.move(src, dst)
        return
    af = f"atempo={toc_do}" if abs(toc_do - 1) > 1e-3 else "anull"
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(src), "-af", af, "-ac", "1", "-c:a", "pcm_s16le", str(dst)], check=True)
    os.remove(src)


def do_dai(p):
    with wave.open(str(p), "rb") as w:
        return w.getnframes() / w.getframerate()


def viec_cua_du_an(kb):
    """[(tên file, lời)] theo hợp đồng canh-NN.wav + ket.wav."""
    viec = []
    canh = kb.get("canh") or []
    for i, c in enumerate(canh, 1):
        loi = (c.get("loi") or "").strip()
        if not loi or c.get("am_thanh"):
            continue
        viec.append((f"canh-{i:02d}.wav", loi))
    ket = kb.get("ket")
    if isinstance(ket, dict) and (ket.get("loi") or "").strip() and not ket.get("am_thanh"):
        viec.append(("ket.wav", ket["loi"].strip()))
    elif canh and (canh[-1].get("loai") == "ket" or canh[-1].get("type") == "ket") and viec and viec[-1][0] == f"canh-{len(canh):02d}.wav":
        viec.append(("ket.wav", viec[-1][1]))
    return viec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("du_an", nargs="?", help="thư mục dự án có kich-ban.json")
    ap.add_argument("--giong", help="mã giọng, vd hai-dang, truc-ly (xem --danh-sach)")
    ap.add_argument("--toc-do", type=float, help="tốc độ 0.5–2.0 (mặc định theo giọng)")
    ap.add_argument("--danh-sach", action="store_true", help="liệt kê các giọng")
    ap.add_argument("--text", help="đọc một câu lẻ (dùng cùng --out)")
    ap.add_argument("--out", help="file .wav đầu ra cho --text")
    ap.add_argument("--lam-lai", action="store_true", help="sinh lại cả câu đã có")
    ap.add_argument("--timing", action="store_true", help="ghi thêm giong/timing.json")
    a = ap.parse_args()

    if a.danh_sach:
        return danh_sach()
    if a.text:
        if not a.out:
            sys.exit("--text cần --out")
        g = tim_giong(a.giong)
        toc = a.toc_do or g["toc_do"]
        d = Doc()
        fd, ten_tam = tempfile.mkstemp(suffix=".wav")
        os.close(fd)  # Windows: phải đóng trước khi ghi/xoá
        tmp = Path(ten_tam)
        d.doc(a.text, g, tmp)
        Path(a.out).resolve().parent.mkdir(parents=True, exist_ok=True)
        doi_toc_do(tmp, Path(a.out), toc)
        print(f"Đã lưu {a.out} (giọng {g['ten']}, tốc độ {toc})")
        return
    if not a.du_an:
        ap.error("cần thư mục dự án, --text hoặc --danh-sach")

    da = Path(a.du_an)
    kb = json.loads((da / "kich-ban.json").read_text(encoding="utf-8-sig"))
    cfg = kb.get("giong")
    if isinstance(cfg, dict):
        ma_kb, toc_kb = cfg.get("ten_giong"), cfg.get("toc_do")
    else:
        ma_kb, toc_kb = cfg, None
    g = tim_giong(a.giong or ma_kb)
    toc = float(a.toc_do or toc_kb or g["toc_do"])
    if not 0.5 <= toc <= 2.0:
        sys.exit("--toc-do phải trong khoảng 0.5–2.0")

    ra = da / "giong"
    ra.mkdir(exist_ok=True)
    nho_p = ra / ".cau.json"
    nho = json.loads(nho_p.read_text(encoding="utf-8")) if nho_p.exists() else {}
    viec = viec_cua_du_an(kb)
    can = [(f, loi) for f, loi in viec if a.lam_lai or not (ra / f).exists() or nho.get(f) != f"{g['ma']}|{toc}|{loi}"]

    if can:
        print(f"Đọc {len(can)}/{len(viec)} câu bằng giọng {g['ten']} ({g['gioi']} {g['vung']}), tốc độ {toc}", flush=True)
        d = Doc()
        t0 = time.time()
        for f, loi in can:
            tmp = ra / f".tam-{f}"
            d.doc(loi, g, tmp)
            doi_toc_do(tmp, ra / f, toc)
            nho[f] = f"{g['ma']}|{toc}|{loi}"
            print(f"  {f}", flush=True)
        nho_p.write_text(json.dumps(nho, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Xong trong {time.time() - t0:.0f} giây.")
    else:
        print("Không có câu nào đổi, giữ giọng cũ.")

    if a.timing:
        tm = {f: round(do_dai(ra / f), 3) for f, _ in viec if (ra / f).exists()}
        (ra / "timing.json").write_text(json.dumps({"giong": g["ma"], "toc_do": toc, "do_dai": tm}, indent=1), encoding="utf-8")
    print(f"Giọng nằm trong {ra}")


if __name__ == "__main__":
    main()
