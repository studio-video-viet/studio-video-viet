# Quy trình làm một video

Đọc `tiktok-studio/cau-hinh.json` trước. Mọi lựa chọn về giọng, màu, độ dài, câu mở và câu kết lấy từ đó.

## 1. Chọn công cụ

- Người dùng đưa tên hoặc link: dùng luôn.
- Người dùng nói "tự chọn": đề xuất 3 công cụ hợp `kenh.chu_de` và `kenh.nguoi_xem`, mỗi cái một dòng lý do và link nguồn. Chờ người dùng chọn.
- Kiểm tra trong `tiktok-studio/du-an/` xem công cụ này đã làm chưa, tránh làm trùng.

## 2. Tìm hiểu

Đọc trang chính thức, README hoặc tài liệu (dạng chữ). Ghi ra:

- Nó là gì, một câu.
- Làm được 3 việc gì nổi bật.
- Cách bắt đầu dùng (cài đặt hoặc đăng ký).
- Miễn phí hay trả phí, giới hạn gì.
- Số liệu có thật: số sao GitHub, số người dùng, ngày phát hành. Chỉ ghi số đọc thấy trên trang, không đoán.
- Hợp với ai, không hợp với ai.

## 3. Chụp ảnh bằng chứng

Chụp 2 đến 4 ảnh vào `du-an/<ten>/anh/`: trang chính thức, giao diện khi dùng, phần README có ảnh demo. Dùng công cụ có sẵn:

```
python <thư mục skill>/scripts/chup-anh.py <url> du-an/<ten>/anh/trang-chu.png --tim "26.3k"
```

`--tim` ghi lại vị trí chữ để vẽ khung nhấn mạnh (dùng nhiều lần được). Mặc định chụp khổ 1080x1350 (dọc, vừa khung). `--cuon 800` để cuộn xuống trước khi chụp, `--toi` để chụp giao diện tối. Chụp nhiều trang một lần: `--danh-sach chup.txt --thu-muc du-an/<ten>/anh`.

Trang đòi đăng nhập hoặc chặn máy tự động thì nhờ người dùng tự chụp rồi bỏ vào thư mục.

Ảnh người khác làm (ảnh demo trong README) chỉ dùng để giới thiệu đúng công cụ đó, ghi rõ nguồn bằng link trên màn hình.

## 4. Viết kịch bản

Theo `references/kich-ban.md`. Gợi ý một bố cục (đổi bố cục giữa các video để kênh không nhàm):

1. `mo-dau`: vấn đề hoặc kết quả bất ngờ
2. `noi`: công cụ là gì
3. `anh`: trang chính thức, có link
4. `danh-sach`: 3 việc làm được
5. `anh`: giao diện hoặc demo thật
6. `noi`: hợp với ai, lưu ý gì
7. `ket`: câu kết trong cấu hình hoặc kêu gọi theo dõi

Dùng `ghi_nho.cau_mo_dau` và `ghi_nho.cau_ket` nếu người dùng đã đặt. Tránh mọi từ trong `ghi_nho.tu_tranh`.

Cho người dùng xem kịch bản (bảng ngắn: cảnh, chữ, lời) trước khi dựng, trừ khi họ đã nói "làm luôn".

## 5. Dựng

```
python <thư mục skill>/scripts/dung-video.py tiktok-studio/du-an/<ten>
```

Lỗi giọng đọc: chạy tay `giong.lenh` để xem lỗi, hoặc dựng thử với `--khong-giong`.

## 6. Kiểm tra

Trước khi dựng thật, chạy với `--xem-truoc` để có mỗi cảnh một ảnh trong `xuat/`. Xem chữ có tràn hay che nhau không, khung nhấn mạnh có đúng chỗ không. Sửa kịch bản nếu cần (chữ ngắn lại, tách cảnh) rồi mới dựng.

## 7. Caption

Viết caption tiếng Việt:

- Dòng đầu: lợi ích rõ ràng, dưới 100 ký tự.
- 1 đến 2 dòng nói công cụ là gì, có link chính thức.
- 3 đến 5 hashtag liên quan, cộng `ghi_nho.hashtag_co_dinh`.

Lưu vào `du-an/<ten>/xuat/caption.txt`.

## 8. Giao cho người dùng

Báo: đường dẫn video, ảnh bìa, caption. Mặc định người dùng tự đăng (xem `references/dang-bai.md`).
