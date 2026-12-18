---
name: video-review-ai
description: Xưởng làm video TikTok dọc 9:16 review công cụ AI, skill, tính năng mới. Dùng khi người dùng nói "làm video TikTok", "làm video về <công cụ>", "thiết lập kênh TikTok" hoặc gọi /tiktok-ai-studio. Lần đầu sẽ hỏi vài câu để thiết lập kênh.
---

# Xưởng video TikTok review AI

Skill này giúp làm video TikTok dọc (9:16, chỉ khổ dọc), mỗi video review một công cụ AI, một skill hoặc một tính năng mới. Chỉ dành cho TikTok.

Mọi thương hiệu (tên kênh, linh vật, màu, giọng) đều do người dùng tự đặt qua bộ câu hỏi đầu tiên. Skill không có sẵn nhân vật hay thương hiệu nào.

Nói chuyện với người dùng bằng tiếng Việt, trừ khi họ viết bằng ngôn ngữ khác.

## Bước 0: kiểm tra cấu hình

Tìm file `tiktok-studio/cau-hinh.json` trong thư mục đang làm việc.

- **Chưa có:** làm bước thiết lập (đọc `references/thiet-lap.md`). Hỏi bằng khung chọn có dấu tích (công cụ AskUserQuestion), 4 lượt. Không làm video khi chưa thiết lập xong.
- **Đã có:** đọc file, rồi làm việc người dùng yêu cầu. Người dùng nói "thiết lập lại" hoặc "đổi <mục>" thì quay lại câu hỏi tương ứng trong `references/thiet-lap.md` và chỉ sửa mục đó.

Lần đầu, chạy `python <thư mục skill>/scripts/kiem-tra.py` để xem máy đã có ffmpeg, Python, Pillow, phông chữ và giọng đọc chưa. Thiếu gì thì hướng dẫn cài theo `references/cai-dat.md`, từng bước một.

## Các lệnh người dùng hay nói

| Người dùng nói | Việc cần làm |
|---|---|
| "làm video về <tên công cụ hoặc link>" | Làm trọn quy trình ở `references/quy-trinh.md` |
| "bạn tự chọn công cụ" | Đề xuất 3 công cụ hợp chủ đề kênh, có link nguồn, người dùng chọn 1 |
| "làm lại video <tên>: <ý sửa>" | Sửa `kich-ban.json` của dự án đó rồi dựng lại |
| "viết caption cho video <tên>" | Viết caption + hashtag theo `references/quy-trinh.md` |
| "thiết lập lại" / "đổi giọng" / "đổi màu" | Sửa đúng mục trong cấu hình |
| "đổi phong cách" / "phong cách <tên>" | Dùng skill `phong-cach-video` (có sẵn trong bộ): gợi ý 3 phong cách hợp chủ đề rồi `phong_cach.py ap-dung` (xem `references/thiet-lap.md`, lượt 2) |
| "tạo linh vật mới" | Làm theo `references/linh-vat.md` |

## Quy tắc chung

- Mỗi video chỉ một công cụ. Nói rõ nó là gì, làm được gì, dùng thế nào, hợp với ai.
- Không bịa. Mọi con số (số sao GitHub, giá, tính năng) phải lấy từ trang thật của công cụ, có ảnh chụp làm bằng chứng và link hiện trên màn hình.
- Lời đọc tự nhiên như người thật nói, câu ngắn, tránh văn mẫu.
- Mỗi video có ảnh bìa riêng.
- Mặc định **chỉ dựng video**, người dùng tự bấm đăng. Chỉ tự đăng khi cấu hình có `"dang_bai": "tu-dong"` và đọc kỹ `references/dang-bai.md` trước.
- Không bao giờ nhập mật khẩu, mã OTP hay giải CAPTCHA thay người dùng.
- Không ghi mã bí mật (token, mật khẩu, cookie) vào file trong dự án.

## Tiết kiệm token

- Đọc trang web dưới dạng chữ thay vì chụp màn hình khi chỉ cần thông tin.
- Chỉ chụp ảnh những trang sẽ đưa vào video.
- Một bước hỏng 2 lần liên tiếp thì dừng lại, báo người dùng, không thử mãi.

## Tài liệu trong skill

| File | Nội dung |
|---|---|
| `references/thiet-lap.md` | Bộ câu hỏi lần đầu và cách lưu cấu hình |
| `references/quy-trinh.md` | Các bước làm một video, từ tìm hiểu đến caption |
| `references/kich-ban.md` | Cấu trúc file `kich-ban.json` và các loại cảnh |
| `references/linh-vat.md` | Gợi ý và tạo linh vật mới |
| `references/cai-dat.md` | Cài ffmpeg, Python, phông chữ, giọng đọc |
| `references/dang-bai.md` | Đăng bài: tự tay hoặc tự động, và rủi ro |
| `templates/cau-hinh.mau.json` | Cấu hình mẫu (để trống thương hiệu) |
| `templates/kich-ban.mau.json` | Kịch bản mẫu |
| `scripts/dung-video.py` | Dựng video từ kịch bản: chuyển động, phụ đề karaoke, linh vật, tiếng hiệu ứng, nhạc, ảnh bìa |
| `scripts/chup-anh.py` | Chụp ảnh trang web và ghi vị trí chữ để vẽ khung nhấn mạnh |
| `scripts/kiem-tra.py` | Kiểm tra máy đã đủ công cụ chưa |
