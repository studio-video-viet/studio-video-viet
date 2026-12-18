# Tạo linh vật mới

Dùng khi người dùng chọn "giúp mình nghĩ linh vật mới" lúc thiết lập, hoặc nói "tạo linh vật", "đổi linh vật".

Linh vật trong video là ảnh PNG nền trong suốt. Bộ dựng làm nó nhún nhẹ, nảy theo giọng đọc, và nhép miệng nếu có thêm ảnh miệng mở.

## 1. Hỏi ý (một lượt AskUserQuestion)

| header | Câu hỏi | Lựa chọn | Nhiều? |
|---|---|---|---|
| Kiểu | Linh vật là gì? | Robot hoặc máy móc / Con vật / Đồ vật biết nói (cái cốc, cây bút...) / Nhân vật người hoạt hình | không |
| Tính cách | Tính cách thế nào? | Vui nhộn, lém lỉnh / Hiền, dễ thương / Thông minh, nghiêm túc / Ngầu | có |
| Hình vẽ | Kiểu vẽ? | Phẳng đơn giản, ít chi tiết (gợi ý) / Dễ thương kiểu chibi / Nét vẽ tay / 3D bóng bẩy | không |

## 2. Đề xuất 3 ý tưởng

Dựa vào câu trả lời, chủ đề kênh và bảng màu trong cấu hình, viết 3 ý tưởng. Mỗi ý tưởng gồm:

- Tên ngắn, dễ gọi, dễ nhớ (1 đến 2 tiếng)
- Hình dáng trong một câu, có một chi tiết gắn với chủ đề kênh (ví dụ kênh AI: ăng-ten, màn hình, bóng đèn ý tưởng)
- Màu chính lấy từ `hinh.mau.nhan`, màu phụ từ `hinh.mau.chu` hoặc `hinh.mau.phu`
- Một câu cửa miệng (tuỳ chọn)

Cho người dùng chọn 1 bằng AskUserQuestion. Không lấy nhân vật, tên hay hình dáng đã có của thương hiệu khác.

## 3. Viết câu lệnh tạo ảnh

Viết sẵn câu lệnh (tiếng Anh, vì công cụ tạo ảnh hiểu tốt hơn) để người dùng dán vào công cụ tạo ảnh họ đang dùng. Mẫu:

```
A mascot character for a tech video channel: <mô tả hình dáng>.
<kiểu vẽ> style, clean bold outlines, flat colors, main color <mã màu nhấn>, accent <mã màu phụ>.
Full body, front view, standing, friendly expression, mouth closed.
Plain solid white background, centered, no text, no shadow on the ground.
```

Rồi câu thứ hai, giống hệt nhưng thay `mouth closed` bằng `mouth open as if talking`. Dặn người dùng tạo cùng một lần hoặc dùng tính năng chỉnh sửa ảnh để giữ nguyên dáng, chỉ khác cái miệng.

Nhắc người dùng:

- Kiểm tra điều khoản của công cụ tạo ảnh: có được dùng ảnh cho kênh kiếm tiền không.
- Tránh câu lệnh nhắc tên nhân vật hay thương hiệu có sẵn.
- Tự vẽ hoặc nhờ người vẽ cũng được, miễn là có hai ảnh cùng dáng.

## 4. Tách nền và lưu

Ảnh cần nền trong suốt. Cách tách nền, chọn một:

- `pip install rembg` rồi `rembg i anh.png linh-vat.png` (chạy trên máy, miễn phí)
- Công cụ xoá nền trực tuyến người dùng tin dùng

Lưu vào `tiktok-studio/linh-vat.png` (miệng đóng) và `tiktok-studio/linh-vat-mieng-mo.png` (miệng mở). Hai ảnh nên cùng kích thước. Cập nhật cấu hình:

```json
"linh_vat": {
  "co": true,
  "ten": "<tên>",
  "anh": "linh-vat.png",
  "anh_mieng_mo": "linh-vat-mieng-mo.png",
  "mo_ta": "<mô tả một câu>"
}
```

Đường dẫn tính từ thư mục chứa `cau-hinh.json`. Không có ảnh miệng mở thì linh vật vẫn nhún theo giọng, chỉ không nhép miệng.

## 5. Kiểm tra

Chạy `dung-video.py <dự án> --xem-truoc` và xem ảnh trong `xuat/`: linh vật không che chữ, không bị răng cưa ở viền, màu hợp nền. Viền trắng lem thì tách nền lại.
