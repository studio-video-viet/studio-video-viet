# Đăng video

## Mặc định: người dùng tự đăng (`dang_bai: "tu-bam"`)

Đưa người dùng 3 thứ trong `du-an/<ten>/xuat/`: video `.mp4`, ảnh bìa `-bia.jpg`, và `dang-bai.txt`. Hướng dẫn ngắn theo nền tảng họ chọn:

**YouTube Shorts**
1. Mở YouTube Studio (máy tính) hoặc app YouTube (điện thoại), tải video lên. Video dọc dưới 3 phút được tính là Shorts.
2. Dán tiêu đề và mô tả từ `dang-bai.txt`.
3. Chọn ảnh bìa: trên app YouTube, chọn khung hình đầu tiên (chính là ảnh bìa đã chèn 0,4 giây ở đầu video).
4. Đăng xong, dán bình luận và ghim lại.
5. Lưu ý: link trong mô tả và bình luận của Shorts thường không bấm được. Nếu kênh đủ điều kiện YouTube Shopping và đã liên kết Shopee, gắn sản phẩm thay vì chỉ để link.

**Facebook Reels**
1. Trên Trang (Page), chọn tạo thước phim (Reel), tải video lên.
2. Chọn ảnh bìa: tải lên file `-bia.jpg`.
3. Dán nội dung từ `dang-bai.txt`, đăng.
4. Bình luận link rồi ghim bình luận đó.

Nhắc người dùng dùng link có Sub_id riêng cho từng nền tảng nếu cấu hình có `sub_id`.

## Tuỳ chọn: Claude đăng giúp (`dang_bai: "tu-dong"`)

Chỉ làm khi người dùng đã chọn trong cấu hình và đã đọc cảnh báo:

- Tự động đăng qua trình duyệt có thể trái điều khoản của YouTube và Facebook. Tài khoản có thể bị hạn chế. Người dùng tự chịu rủi ro.
- Cần một công cụ điều khiển trình duyệt (ví dụ Claude in Chrome) đã đăng nhập sẵn tài khoản của người dùng.
- Claude **không** nhập mật khẩu, mã xác minh hay giải captcha. Gặp những thứ đó thì dừng, nhờ người dùng làm.
- Điền thông tin bằng cách đọc nội dung trang và điền trường, hạn chế chụp màn hình (tốn token). Chụp một ảnh cuối để xác nhận đã đăng.
- Bước bấm "Đăng" cuối cùng: hỏi người dùng một lần trước khi bấm, trừ khi họ đã nói rõ được đăng luôn.
- Lỗi một bước hai lần thì dừng và báo lại.

## Sau khi đăng

Ghi lại link bài đăng vào `du-an/<ten>/xuat/da-dang.txt` (ngày, nền tảng, link) để sau này xem lại video nào ra đơn.
