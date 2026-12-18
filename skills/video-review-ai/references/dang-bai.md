# Đăng bài

## Mặc định: người dùng tự đăng (khuyên dùng)

Skill dựng xong video, ảnh bìa và caption. Người dùng tự mở TikTok (app hoặc TikTok Studio trên web), tải video lên, chọn ảnh bìa, dán caption rồi bấm Đăng.

Gợi ý cho người dùng:

- Đăng bằng điện thoại thường dễ chọn ảnh bìa và thêm nhạc từ thư viện TikTok hơn.
- Bật nhãn "nội dung do AI tạo" nếu video có giọng đọc hoặc hình ảnh tạo bằng AI. TikTok yêu cầu gắn nhãn với nội dung AI trông như thật.

## Đăng giúp qua trình duyệt

Chỉ làm khi `dang_bai` trong cấu hình là `"tro-giup"` hoặc `"tu-dong"`, và người dùng có công cụ điều khiển trình duyệt (ví dụ Claude in Chrome).

Nói rõ với người dùng trước khi làm lần đầu:

- Tự động thao tác trên TikTok bằng phần mềm có thể trái điều khoản sử dụng của TikTok. Tài khoản có thể bị hạn chế. Người dùng tự chịu trách nhiệm.
- Claude không đăng nhập thay, không nhập mật khẩu, mã OTP, không giải CAPTCHA. Người dùng tự đăng nhập trước.
- Với `"tro-giup"`, Claude điền sẵn mọi thứ và dừng ở nút Đăng, người dùng tự bấm.

## Đăng qua API

TikTok có Content Posting API, nhưng ứng dụng chưa được TikTok duyệt chỉ đăng được ở chế độ riêng tư. Các dịch vụ đăng bài bên thứ ba thường thu phí. Skill này không cài sẵn cách nào. Người dùng muốn dùng thì tự đăng ký và tự giữ khoá API, không ghi khoá vào file trong dự án.
