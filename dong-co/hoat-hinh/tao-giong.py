"""Cầu nối giọng cho xưởng hoạt hình: synthesize(giong, viec, toc_do).

Chỉ dùng một giọng: Hải Đăng (VieNeu-TTS). Mã cũ "5a" hoặc bất kỳ mã nào cũng quy về hai-dang.
Chạy bằng Python có cài vieneu.
"""
import os, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "giong-doc" / "scripts"))
import doc_giong  # noqa: E402

_doc = None


def synthesize(giong, viec, toc_do=None):
    """viec = [(câu, đường dẫn wav ra), ...]"""
    global _doc
    if _doc is None:
        _doc = doc_giong.Doc()
    g = doc_giong.tim_giong("hai-dang")
    td = toc_do or 1.1
    for cau, ra in viec:
        fd, ten = tempfile.mkstemp(suffix=".wav")
        os.close(fd)  # Windows: đóng fd để doi_toc_do xoá được file tạm
        tmp = Path(ten)
        _doc.doc(cau, g, tmp)
        doc_giong.doi_toc_do(tmp, ra, td)
        print(f"  ✓ {Path(ra).name}", flush=True)
