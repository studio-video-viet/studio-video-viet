---
name: giong-doc
description: Đọc kịch bản tiếng Việt thành giọng nói offline bằng VieNeu-TTS (25 giọng Bắc/Trung/Nam, Apache-2.0). Dùng khi cần lồng tiếng Việt cho video, khi skill video cần file giọng cho kich-ban.json, hoặc khi người dùng muốn nghe thử/đổi giọng đọc.
---

# giong-doc

Biến lời trong kịch bản thành file .wav, chạy trên máy người dùng (không cần API key).

## Khi nào dùng
- Một skill làm video cần giọng đọc cho `du-an/<ten>/kich-ban.json`.
- Người dùng muốn đọc một câu, nghe thử, hoặc đổi giọng.

## Cách làm
1. Lần đầu: `pip install -r requirements.txt` (cần Python 3.10+, nên có ffmpeg). Lần chạy đầu tải model từ Hugging Face; nếu mạng chặn Hugging Face thì báo người dùng chạy trên máy khác.
2. Chọn giọng: `python scripts/doc_giong.py --danh-sach`. Mặc định `hai-dang`. Nếu người dùng chưa chọn, gợi ý giọng có ⭐ hợp nội dung: tin tức → `mai-anh`/`thuy-dung`/`minh-triet`; kể chuyện → `thien-minh`/`thai-son`/`kim-thanh`; vui, mạng xã hội → `adam-bua`/`truc-ly`; khán giả miền Trung → `quang-son`/`ngoc-tran`; miền Nam → `adam`/`thuy-dung`.
3. Đọc cả dự án:
   ```bash
   python scripts/doc_giong.py du-an/<ten> --giong <mã> --toc-do <0.5–2.0> [--timing]
   ```
   Kết quả: `du-an/<ten>/giong/canh-01.wav`, `canh-02.wav`... (theo vị trí trong `canh`, từ 1) và `ket.wav` (từ `ket.loi` ngoài cùng, hoặc cảnh cuối có `"loai": "ket"`). Bỏ qua cảnh không có `loi` hoặc có `am_thanh`. Chỉ đọc lại câu đã sửa; `--lam-lai` để đọc lại hết.
4. Đọc một câu: `python scripts/doc_giong.py --text "..." --out a.wav --giong <mã>`.

## Cấu hình giọng trong kich-ban.json
`"giong": {"kieu": "voice-skill", "ten_giong": "<mã>", "toc_do": 1.05}` hoặc chỉ `"giong": "<mã>"`. Cờ `--giong`/`--toc-do` ghi đè cấu hình.

## Mẹo đọc đúng
- Viết số, ký hiệu, tên tiếng Anh theo cách đọc nếu máy đọc sai (vd "GitHub" → "Git Hấp"), để chữ hiển thị đúng ở chỗ khác.
- Câu ngắn, có dấu câu, đọc tự nhiên hơn. Có thể chèn `[cười]`, `[thở dài]` (thử nghiệm).

## Giới hạn
- Không giả giọng người thật, không nhân bản giọng khi không có quyền.
- Giấy phép: xem bảng trong README. Không phải tư vấn pháp lý; điều gì chưa rõ thì nói với người dùng, đừng đoán.
