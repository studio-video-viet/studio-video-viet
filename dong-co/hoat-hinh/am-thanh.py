"""Nhạc nền + tiếng hiệu ứng tự tổng hợp (không dùng nhạc của ai, không lo bản quyền), trộn với giọng đọc.

    python am-thanh.py du-an/<ten> [--nhac vui|em|khong] [--bpm 112]

Đọc su-kien.json (do render.mjs ghi) và giong/giong.wav nếu có.
Ghi du-an/<ten>/xuat/am-thanh.wav (44,1 kHz stereo). Cần numpy.
"""
import argparse, json, wave
from pathlib import Path
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def doc_wav(p):
    with wave.open(str(p), "rb") as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    if ch == 2: a = a.reshape(-1, 2).mean(1)
    if sr != SR:
        x = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
        a = np.interp(x, np.arange(len(a)), a)
    return a


def bao(n, tan, tan_dau=0.004):
    t = np.arange(n) / SR
    e = np.exp(-t / tan)
    k = int(tan_dau * SR)
    if k: e[:k] *= np.linspace(0, 1, k)
    return e


def gay(f, dai, tan=0.35, sang=0.5):
    """tiếng gảy dây kiểu ukulele: tổng hài âm tắt dần, hài cao tắt nhanh hơn"""
    n = int(dai * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for h in range(1, 7):
        s += (sang ** (h - 1)) / h * np.sin(2 * np.pi * f * h * t) * np.exp(-t * h * 1.6 / tan)
    return s * bao(n, tan * 1.8, 0.002)


def tan_so(nota):  # số MIDI → Hz
    return 440 * 2 ** ((nota - 69) / 12)


def dat(buf, s, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    s = s[: len(buf) - i]
    buf[i:i + len(s)] += s * g


def nhac_nen(dai, bpm, kieu):
    buf = np.zeros(int(dai * SR) + SR)
    if kieu == "khong": return buf
    nhip = 60 / bpm
    # vòng hợp âm I–V–vi–IV (Đô trưởng) hoặc êm hơn: I–vi–IV–V
    vong = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]] if kieu == "vui" else [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
    goc = [36, 43, 45, 41] if kieu == "vui" else [36, 45, 41, 43]
    mau_gay = [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5] if kieu == "vui" else [0, 1, 2, 3]
    t, k = 0.0, 0
    while t < dai:
        hop = vong[k % 4]
        for j, p in enumerate(mau_gay):
            tt = t + p * nhip
            for m, nota in enumerate(hop):  # rải hợp âm
                dat(buf, gay(tan_so(nota + 12), 0.8, 0.28 if kieu == "vui" else 0.6), tt + m * 0.012, 0.055 if j % 2 == 0 else 0.035)
        for p in (0, 2):  # bass
            n = int(nhip * 1.8 * SR); tb = np.arange(n) / SR
            dat(buf, np.sin(2 * np.pi * tan_so(goc[k % 4]) * tb) * bao(n, 0.5), t + p * nhip, 0.18)
        if kieu == "vui":  # lắc nhẹ
            for p in np.arange(0, 4, 0.5):
                n = int(0.05 * SR); s = rng.standard_normal(n); s = np.diff(s, prepend=0) * bao(n, 0.015)
                dat(buf, s, t + (p + 0.25) * nhip, 0.03)
        # giai điệu chuông ngắn mỗi 2 ô nhịp
        if k % 2 == 1:
            for j, nota in enumerate([hop[2] + 12, hop[1] + 12, hop[0] + 24]):
                n = int(0.6 * SR); tb = np.arange(n) / SR
                s = (np.sin(2 * np.pi * tan_so(nota) * tb) + 0.3 * np.sin(2 * np.pi * tan_so(nota) * 2.76 * tb)) * bao(n, 0.25)
                dat(buf, s, t + (2 + j * 0.5) * nhip, 0.05)
        t += 4 * nhip; k += 1
    return buf


def sfx(loai, dai=1.0):
    if loai == "pop":
        n = int(0.09 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * (500 * t + 4000 * t * t)) * bao(n, 0.03) * 0.6
    if loai == "chuyen":  # whoosh: nhiễu lọc quét
        n = int(0.45 * SR); s = rng.standard_normal(n)
        out = np.zeros(n); a = 0.0; y = 0.0
        coef = np.linspace(0.02, 0.35, n) ** 1.2
        for i in range(n):
            y += coef[i] * (s[i] - y); out[i] = y
        e = np.sin(np.linspace(0, np.pi, n)) ** 2
        return out * e * 0.9
    if loai == "ding":
        n = int(1.2 * SR); t = np.arange(n) / SR
        return sum(g * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, g, d in [(1318.5, 0.5, 3), (2637, 0.25, 5), (3951, 0.12, 7)]) * 0.7
    if loai == "dem":  # tiếng tích tắc đếm số
        n = int(dai * SR); s = np.zeros(n)
        k = int(0.07 * SR); tk = np.arange(k) / SR
        tick = np.sin(2 * np.pi * 2200 * tk) * bao(k, 0.008)
        for i in range(0, n - k, int(0.07 * SR)): s[i:i + k] += tick * 0.35
        return s
    return np.zeros(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("du_an")
    ap.add_argument("--nhac", default=None, choices=["vui", "em", "khong"])
    ap.add_argument("--bpm", type=float, default=None)
    a = ap.parse_args()
    da = Path(a.du_an)
    kb = json.loads((da / "kich-ban.json").read_text(encoding="utf-8"))
    sk = json.loads((da / "su-kien.json").read_text(encoding="utf-8"))
    dai = sk["dur"]
    kieu = a.nhac or kb.get("nhac", "vui")
    nhac = nhac_nen(dai, a.bpm or kb.get("bpm", 112 if kieu == "vui" else 84), kieu)

    n = int(dai * SR) + SR
    giong = np.zeros(n)
    gp = da / "giong" / "giong.wav"
    if gp.exists():
        g = doc_wav(gp); giong[: min(n, len(g))] = g[:n]
    # nén nhạc khi có giọng (ducking)
    k = int(0.05 * SR)
    env = np.sqrt(np.convolve(giong ** 2, np.ones(k) / k, mode="same"))
    co_giong = np.clip(env / 0.02, 0, 1)
    tron = np.convolve(co_giong, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    nhac = nhac[:n] * (1 - 0.6 * tron)

    hu = np.zeros(n)
    for e in sk["ev"]:
        dat(hu, sfx(e["loai"], e.get("dai", 1.0)), e["t"], {"pop": 0.5, "chuyen": 0.35, "ding": 0.5, "dem": 0.4}.get(e["loai"], 0.4))

    L = giong * 1.0 + nhac * 0.9 + hu * 0.8
    R = giong * 1.0 + nhac * 0.9 + np.roll(hu, 200) * 0.8  # lệch nhẹ cho hiệu ứng rộng
    st = np.stack([L, R], 1)[: int(dai * SR)]
    # tắt dần cuối bài
    f = int(0.8 * SR); st[-f:] *= np.linspace(1, 0, f)[:, None]
    pk = np.abs(st).max() or 1
    st = st / pk * 0.89
    ra = da / "xuat"; ra.mkdir(exist_ok=True)
    with wave.open(str(ra / "am-thanh.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print(f"Đã ghi {ra / 'am-thanh.wav'} ({dai:.1f} giây, nhạc {kieu}, {'có' if gp.exists() else 'KHÔNG có'} giọng)")


if __name__ == "__main__":
    main()
