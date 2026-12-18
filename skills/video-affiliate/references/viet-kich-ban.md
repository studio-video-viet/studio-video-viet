# Viết kịch bản video affiliate

## Khung 5 nhịp (25–35 giây)

| Nhịp | Thời lượng | Việc cần làm |
|---|---|---|
| Hook | 0–2 giây | Desire Hook (xem mục dưới): kết quả người xem muốn + người giống họ + điều kiện dễ, dưới 15 từ. Hình là sản phẩm đang được dùng. Chữ trên màn hình nhắc lại đúng ý đó. |
| Sản phẩm | 3–7 giây | Cho thấy sản phẩm thật, nói nó là gì trong một câu. |
| Chứng minh | 7–25 giây | 2–3 cảnh, mỗi cảnh một điểm cụ thể nhìn thấy được: thử thật, kích thước, chất liệu, trước và sau. |
| Giá | 1 cảnh | "Giá lúc mình xem tầm ...". Không viết giá chắc chắn. |
| Kêu gọi | cảnh kết | Chỉ chỗ để link (theo `cach_gan_link`). Câu công khai tự hiện ở cảnh kết. |

Video 15–20 giây: bỏ bớt một cảnh chứng minh. Video 40–60 giây: thêm cảnh so sánh hoặc mẹo dùng.

## Desire Hook (câu mở đầu mặc định)

Mở bằng **kết quả người xem muốn**, do **người giống họ** đạt được, với **điều kiện dễ**. Không mở bằng tên sản phẩm, giá hay lời chào. Nỗi khó của người xem để ở giây 2 đến 6, không phải câu đầu. Khung này do Kallaway đặt tên ("desire-based hook", 2026).

| Biến thể | Mẫu | Ví dụ |
|---|---|---|
| Gửi bạn (mặc định) | [Nhóm người] muốn [kết quả] thì chỉ cần [món này] | Dân văn phòng muốn bàn làm việc sáng mà không chói mắt thì chỉ cần thêm món này. |
| Bạn có thể? | Có thể [kết quả] với [điều kiện dễ] không? | Có thể sạc điện thoại 3 ngày bằng một cục pin nhỏ hơn bao thuốc không? |
| Người đó vừa làm | [Số] người đã mua, và đây là điều họ nói về [kết quả] | Hơn 80 nghìn người đã mua, và đây là điều họ nói về những sáng trời rét. |
| Nếu tôi | Nếu phải [tình huống] với [ngân sách], mình sẽ mua đúng món này | Nếu phải dọn góc học cho con chỉ với 200k, mình sẽ mua đúng ba món này. |
| Về tôi | Mình vừa [kết quả] nhờ [cách dễ] | Chỉ dùng khi bạn thật sự đã dùng sản phẩm. |

Năm câu kiểm tra, thiếu một câu thì viết lại: có kết quả người xem muốn không; nhân vật có giống người xem không; có cụm hạ điều kiện ("chỉ một món", "chưa tới [giá]", "không cần lắp") không; trọn trong 2 giây đầu không; kết quả có thật và có ảnh chứng minh không. Số liệu (đã bán, số sao, đánh giá) phải lấy từ trang sản phẩm.

## Lời đọc (`loi`)

- Viết như đang nói với bạn: câu ngắn, dùng "mình", "bạn", có thể thêm "nha", "luôn".
- Mỗi cảnh 1–2 câu. Khoảng 3,5 chữ mỗi giây là vừa.
- Số đọc thành chữ khi dễ đọc sai: "150k" viết là "một trăm năm mươi nghìn".
- Tránh: "tuyệt vời", "không thể bỏ lỡ", "siêu phẩm", "chất lượng vượt trội", và mọi lời hứa về sức khoẻ hay chữa bệnh.

## Chữ trên màn hình (`chu`)

- Tối đa khoảng 6 từ. Bổ sung cho lời đọc, không chép y nguyên.
- Cảnh kết: ghi giá hoặc lý do mua. Nút link vàng đã tự có nếu cấu hình bật `nut-tren-video`.

## Ảnh bìa (`bia`)

- `tieu_de` 3–7 từ, đọc được trong 1 giây, khác hook một chút để người xem tò mò.
- Chọn ảnh sản phẩm rõ nét nhất làm `bia.anh`.

## Chữ đăng bài (`dang_bai`)

- Dùng `[LINK]` ở chỗ cần chèn link. Script thay bằng giá trị `link` của kịch bản.
- YouTube: tiêu đề dưới 70 ký tự, có từ khoá sản phẩm. Facebook: 1–2 dòng mở đầu cuốn, rồi "Link ở bình luận ghim".
- Hashtag 3–5 cái, sát sản phẩm.
- Câu công khai hoa hồng luôn có trong mô tả hoặc bình luận ghim.

## Các trường của `kich-ban.json`

| Trường | Ý nghĩa |
|---|---|
| `ten` | Tên file xuất, không dấu, gạch nối |
| `tieu_de` | Tiêu đề mặc định của ảnh bìa |
| `link` | Link affiliate. Không đưa file này lên kho công khai. |
| `bia` | `anh`, `tieu_de`, `nhan`, `chen_dau_video` (mặc định `true`), `giay_lay_khung` khi ảnh bìa lấy từ clip |
| `canh[]` | `media` (ảnh hoặc clip), `giay`, `chu`, `loi`, tuỳ chọn `bat_dau` (giây bắt đầu cắt clip), `giu_tieng` (giữ tiếng gốc clip), `am_thanh` (file giọng tự thu), `zoom` (độ phóng chậm của ảnh, mặc định 0.06), `nut_link` (hiện nút link ở cảnh này) |
| `ket` | Cảnh kết: `anh`, `chu`, `loi`, `giay` |
| `dang_bai` | `hashtag[]`, `youtube{tieu_de, mo_ta, binh_luan_ghim}`, `facebook{noi_dung, binh_luan_ghim}` |
| `phu_de` | `false` để tắt phụ đề |
| `am_luong_nhac` | Âm lượng nhạc nền, 0.08–0.2 |
| `ghi_de_cau_hinh` | Ghi đè cấu hình riêng cho video này, ví dụ `{"giao_dien": {"mau_chinh": "#DB2777"}}` |

Cảnh có giọng tự kéo dài cho khớp lời đọc.
