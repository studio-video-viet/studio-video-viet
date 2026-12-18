---
name: video-affiliate
description: Làm video ngắn tiếp thị liên kết (Shopee Affiliate) cho YouTube Shorts và Facebook Reels từ ảnh sản phẩm thật. Dùng khi người dùng nói "làm video affiliate", "làm video bán hàng", "làm video cho sản phẩm này", gửi link Shopee kèm ảnh, hoặc muốn sửa cấu hình kênh.
---

# Video affiliate (YouTube Shorts, Facebook Reels)

Skill này giúp người dùng làm video dọc 9:16 giới thiệu sản phẩm, có ảnh bìa riêng, giọng đọc, phụ đề và chữ đăng bài dán sẵn. Phần dựng video do script chạy trên máy (không tốn token). Bạn (Claude) chỉ hỏi, viết kịch bản ngắn và gọi script.

`SKILL_DIR` dưới đây là thư mục chứa file SKILL.md này.

## Bước 0. Cấu hình lần đầu

Tìm file `cau-hinh-affiliate.json` trong thư mục làm việc hiện tại (hoặc thư mục cha).

- **Chưa có:** đọc [references/cau-hoi-lan-dau.md](references/cau-hoi-lan-dau.md) và hỏi người dùng theo đúng 5 lượt trong đó. Mỗi lượt là một lần gọi công cụ `AskUserQuestion` (khung chọn có dấu tích, lựa chọn gợi ý đứng đầu). Không có công cụ đó thì hỏi bằng danh sách ô tích ☐ như file hướng dẫn. Xong thì ghi file theo mẫu [mau/cau-hinh.mau.json](mau/cau-hinh.mau.json) vào thư mục làm việc, đọc lại tóm tắt cho người dùng xác nhận.
- **Đã có:** đọc và dùng luôn, không hỏi lại. Người dùng nói "sửa cấu hình" hoặc "đổi giọng/màu/kênh" thì chỉ hỏi lại phần đó.

## Bước 1. Kiểm tra máy (lần đầu, hoặc khi script báo lỗi)

```bash
python "SKILL_DIR/scripts/kiem_tra_may.py"
```

Thiếu gì thì đưa người dùng đúng lệnh cài mà script in ra. Không tự cài phần mềm khi chưa được đồng ý.

## Bước 2. Nhận sản phẩm

Mỗi sản phẩm cần:

1. **3 đến 5 ảnh hoặc clip thật** của sản phẩm. Ảnh tự chụp là tốt nhất. Ảnh của shop chỉ dùng khi người dùng xác nhận được phép. Không dùng ảnh AI vẽ thay cho sản phẩm thật.
2. **Link affiliate** (link rút gọn `s.shopee.vn/...` tạo trong trang Shopee Affiliate). Nếu cấu hình có `sub_id` thì nhắc người dùng tạo link riêng cho từng nền tảng.
3. Tên sản phẩm, giá lúc xem, 2 đến 3 điểm đáng nói (người dùng gõ, hoặc lấy từ Shopee Affiliate Open API nếu cấu hình có `co_open_api: true`).

Quy tắc với Shopee: **không** tự cào trang Shopee bằng code hay trình duyệt tự động. Shopee chặn bằng captcha. Gặp captcha, trang xác minh hay trang đăng nhập thì dừng và nhờ người dùng tự làm. Không bao giờ nhập mật khẩu hay giải captcha thay người dùng.

Tạo thư mục `du-an/<ten-khong-dau>/` trong thư mục làm việc và chép ảnh vào đó.

## Bước 3. Viết kịch bản

Đọc [references/viet-kich-ban.md](references/viet-kich-ban.md), viết `du-an/<ten>/kich-ban.json` theo mẫu [mau/kich-ban.mau.json](mau/kich-ban.mau.json). Độ dài theo `do_dai_giay` trong cấu hình. Mọi chữ hiện ra công khai (lời đọc, tiêu đề, mô tả, bình luận) phải đọc tự nhiên như người thật nói, không sáo rỗng; nếu có skill humanizer thì chạy qua nó.

Cho người dùng xem kịch bản (hook, lời từng cảnh, tiêu đề bìa) trước khi dựng, trừ khi cấu hình ghi `duyet_kich_ban: false`.

## Bước 4. Giọng đọc

Theo `giong.kieu` trong cấu hình:

- `voice-skill`: dùng skill `giong-doc` có sẵn trong bộ (thư mục `SKILL_DIR/../giong-doc`). Từ thư mục đó chạy:
  ```bash
  python scripts/doc_giong.py <duong-dan-toi>/du-an/<ten> --giong <giong.ten_giong> --toc-do <giong.toc_do>
  ```
  Lệnh này đọc `loi` của từng cảnh và cảnh kết, ghi ra `du-an/<ten>/giong/canh-01.wav`, `canh-02.wav`, ... và `giong/ket.wav`. Chưa cài skill giọng thì hướng dẫn người dùng cài (xem README), trong lúc chờ có thể dựng bản xem thử với `--khong-giong`.
- `tu-thu`: nhờ người dùng tự thu từng câu và đặt đúng tên file như trên.
- `edge-tts`: script tự đọc bằng edge-tts (cần mạng). Nhắc người dùng đây là dịch vụ của Microsoft, tự kiểm tra điều khoản nếu kiếm tiền.
- `khong`: video không lời, chỉ chữ và nhạc.

## Bước 5. Dựng

```bash
python "SKILL_DIR/scripts/dung_video.py" du-an/<ten>
```

Nhiều sản phẩm: `python "SKILL_DIR/scripts/dung_video.py" du-an/sp1 du-an/sp2`. Muốn xem nhanh không giọng: thêm `--khong-giong`.

Kết quả trong `du-an/<ten>/xuat/`: `<ten>.mp4`, `<ten>-bia.jpg` (ảnh bìa, cũng được chèn 0,4 giây ở đầu video để chọn làm khung bìa), `dang-bai.txt`.

## Bước 6. Tự kiểm tra trước khi giao

Trích 2 khung hình để xem, đừng xem cả video (tốn token):

```bash
ffmpeg -loglevel error -y -ss 2 -i du-an/<ten>/xuat/<ten>.mp4 -frames:v 1 -vf scale=360:-1 du-an/<ten>/xuat/xem-1.jpg
```

Kiểm tra: chữ không tràn, ảnh sản phẩm rõ, có ảnh bìa, có câu công khai hoa hồng ở cảnh kết, giá ghi "tầm" và không hứa hẹn quá đà, `dang-bai.txt` đã có link thật (không còn `[DÁN LINK AFFILIATE]`).

## Bước 7. Đăng

Đọc [references/dang-bai.md](references/dang-bai.md). Mặc định (`dang_bai: "tu-bam"`): đưa người dùng file video, ảnh bìa và chữ trong `dang-bai.txt`, người dùng tự đăng. Chỉ hỗ trợ đăng tự động khi cấu hình ghi `"tu-dong"` và người dùng đã đọc cảnh báo rủi ro.

## Lệnh ngắn người dùng có thể nói

| Câu nói | Việc làm |
|---|---|
| "làm video affiliate" + link + ảnh | Bước 2 đến 7 |
| "làm video cho mấy sản phẩm này" | Làm lần lượt, dựng một lượt cuối |
| "làm lại video <ten>: <ý sửa>" | Sửa `kich-ban.json`, dựng lại |
| "sửa cấu hình" / "đổi giọng" | Hỏi lại phần đó trong Bước 0 |
| "kiểm tra máy" | Bước 1 |

## Nguyên tắc

- Chỉ dùng ảnh, clip thật của sản phẩm. Mỗi video đều có ảnh bìa riêng.
- Luôn công khai có nhận hoa hồng. Không bịa công dụng, không hứa chữa bệnh, không so sánh hạ thấp thương hiệu khác.
- Giá chỉ là "giá lúc mình xem", vì giá Shopee đổi liên tục.
- Không lưu mật khẩu, mã đăng nhập hay link affiliate vào file sẽ đưa lên GitHub công khai.
- Tiết kiệm token: không chụp màn hình liên tục, không đọc lại cả video, lỗi một bước hai lần thì dừng và báo người dùng.
