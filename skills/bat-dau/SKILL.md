---
name: bat-dau
description: Điểm bắt đầu của bộ skill Studio Video Việt. Dùng khi người dùng vừa cài bộ skill, nói "bắt đầu", "cài đặt", "kiểm tra máy", "làm video gì được", "hướng dẫn dùng bộ skill", hoặc khi một skill video báo thiếu phần mềm.
---

# bat-dau

Bộ skill gồm 4 skill nằm cạnh nhau trong cùng thư mục `skills/`:

| Skill | Làm gì | Câu gọi ví dụ |
|---|---|---|
| `video-affiliate` | Video bán hàng 9:16 từ ảnh sản phẩm thật (Shopee, TikTok Shop, Lazada) cho YouTube Shorts, Facebook Reels, TikTok | "làm video affiliate cho sản phẩm này + link" |
| `video-review-ai` | Video review công cụ AI, skill, phần mềm: ảnh chụp màn hình thật, phụ đề karaoke, linh vật | "làm video review công cụ <tên>" |
| `giong-doc` | Giọng đọc tiếng Việt offline (VieNeu-TTS, 25 giọng Bắc/Trung/Nam, dùng thương mại được) | "cho nghe thử giọng", "đổi giọng" |
| `phong-cach-video` | 40 phong cách màu, chữ, chuyển động, phụ đề | "đổi phong cách", "xem 40 phong cách" |

`BAT_DAU` dưới đây là thư mục chứa file này.

## Lần đầu (làm theo thứ tự, nói ngắn gọn với người dùng)

1. Chạy kiểm tra máy:
   ```bash
   python "BAT_DAU/scripts/kiem_tra.py"
   ```
   Trên Windows nếu lệnh `python` không có thì thử `py`.
2. Còn thiếu gì thì đọc dòng lệnh cài mà script in ra. Gói Python: hỏi người dùng rồi chạy `python "BAT_DAU/scripts/kiem_tra.py" --cai`. Python hoặc ffmpeg chưa có: đưa đúng lệnh `winget` / `brew` cho người dùng (cần quyền của họ), nhắc đóng và mở lại Claude Code sau khi cài.
3. Giọng đọc: lần chạy đầu VieNeu tải mô hình từ Hugging Face (1–2 GB). Báo trước để người dùng không tưởng máy bị treo.
4. Chạy lại bước 1 tới khi báo "Máy đã sẵn sàng".
5. Hỏi người dùng muốn làm loại video nào (dùng khung chọn): **Video bán hàng (affiliate)** hoặc **Video review công cụ AI**. Chuyển sang skill tương ứng; skill đó sẽ hỏi vài câu thiết lập kênh ở lần đầu.

## Khi gặp lỗi
- `ffmpeg not found` sau khi vừa cài: đóng hẳn Claude Code và cửa sổ lệnh rồi mở lại (PATH mới chưa được nạp).
- VieNeu báo lỗi tải mô hình: mạng chặn Hugging Face. Thử mạng khác, hoặc tạm làm video không lời (`--khong-giong`) / tự thu giọng.
- Chữ tiếng Việt bị lỗi ô vuông: phông bị thiếu, cài lại bộ skill.
- Máy yếu (RAM < 8 GB): giọng đọc chạy chậm, mỗi câu 5–15 giây là bình thường.

## Quy tắc chung cho mọi video của bộ skill
- Chỉ dùng ảnh/video thật của sản phẩm hoặc ảnh chụp màn hình thật, không vẽ lại sản phẩm bằng AI.
- Câu mở đầu dùng Desire Hook (xem hướng dẫn kịch bản trong từng skill).
- Video có giọng AI thì ghi rõ trong mô tả khi nền tảng yêu cầu. Video có link tiếp thị thì ghi "link tiếp thị".
- Hỗ trợ: mở issue trên repo GitHub của dự án.
