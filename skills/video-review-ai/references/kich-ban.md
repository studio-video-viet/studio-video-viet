# Kịch bản (`kich-ban.json`)

Mỗi video là một thư mục `tiktok-studio/du-an/<ten>/` gồm:

```
kich-ban.json     kịch bản
anh/              ảnh chụp màn hình dùng trong video
giong/            giọng đọc từng cảnh (tự tạo, có bộ nhớ đệm)
xuat/             video và ảnh bìa xuất ra
```

Mẫu: `templates/kich-ban.mau.json`.

## Trường chung

| Trường | Ý nghĩa |
|---|---|
| `ten` | tên file video xuất ra, không dấu, nối bằng gạch ngang |
| `tieu_de` | tiêu đề video, dùng cho cảnh mở đầu và ảnh bìa nếu không ghi riêng |
| `cong_cu`, `link` | tên và link chính thức của công cụ |
| `bia` | ảnh bìa: `chu` (chữ lớn), `nhan` (nhãn nhỏ như "MIỄN PHÍ"), `anh` (ảnh nền, tuỳ chọn) |
| `canh` | danh sách cảnh, theo thứ tự |

## Mỗi cảnh

Mỗi cảnh có `loi` (câu đọc) và `chu` (chữ trên màn hình). Cảnh dài đúng bằng câu đọc, cộng một khoảng nghỉ ngắn.

| `loai` | Dùng cho | Trường thêm |
|---|---|---|
| `mo-dau` | câu mồi 2 đến 3 giây đầu, chữ to nảy ra | `nhan` (nhãn nhỏ phía trên) |
| `noi` | một ý chính trên thẻ lớn trượt lên | |
| `anh` | ảnh chụp màn hình làm bằng chứng, phóng chậm | `anh` (đường dẫn trong thư mục dự án), `link` (nhãn LINK), `khung_chu` hoặc `khung`, `khung_luc` |
| `danh-sach` | 2 đến 4 ý đánh số, từng ý trượt vào | `y`: mảng chữ, hoặc `{"chu": "...", "khi": "chữ khoá"}` |
| `con-so` | một con số lớn đếm lên | `so` (số), `don_vi`, `so_chu` (cách viết số cuối cùng, ví dụ "26,3k") |
| `ket` | kêu gọi theo dõi, nút @tài khoản | |

Ảnh chụp và khung nhấn mạnh:

- `khung_chu`: chữ có thật trên trang, ví dụ `"26.3k"`. Bộ dựng lấy vị trí từ file `<ảnh>.png.json` do `scripts/chup-anh.py --tim "26.3k"` ghi ra, rồi vẽ khung quanh đúng chữ đó và phóng dần về phía nó. Không đoán toạ độ bằng mắt.
- `khung`: `[x, y, rộng, cao]` tính theo điểm ảnh của ảnh, khi muốn tự đặt.
- `khung_luc`: giây trong cảnh lúc khung hiện ra (mặc định 1).

`khi` trong danh sách: chữ khoá trong lời đọc. Ý đó hiện ra khoảng lúc giọng đọc tới chữ ấy (ước lượng theo vị trí chữ trong câu).

Trường tuỳ chọn cho mọi cảnh:

- `tu_nhan`: danh sách từ trong `chu` được tô màu nhấn, ví dụ `["miễn", "phí"]`.

- `phu_de`: chữ phụ đề, khi `loi` phải viết theo cách đọc. Ví dụ `loi` viết "Gít Hấp" cho giọng đọc đúng, còn `phu_de` viết "GitHub".
- `giay`: ép độ dài cảnh (giây), bỏ qua độ dài giọng đọc.

## Viết lời đọc

- 40 đến 60 giây là khoảng 130 đến 200 chữ (tuỳ tốc độ giọng).
- Câu ngắn. Mỗi cảnh một ý.
- Số viết thành chữ nếu công cụ đọc của bạn đọc sai số.
- Tên tiếng Anh viết theo cách đọc trong `loi`, viết đúng trong `chu` và `phu_de`.
- 2 giây đầu dùng **Desire Hook**: kết quả người xem muốn + người giống họ + điều kiện dễ, dưới 15 từ, cho xem thành phẩm trước, chưa nói tên công cụ. Ví dụ:
    - Gửi bạn: "Nếu bạn muốn biến điện thoại cũ thành bảng điều khiển máy tính mà không tốn đồng nào, thử cái này."
    - Bạn có thể?: "Liệu người không biết code có tự làm được app trong một buổi tối không? Mình thử luôn."
    - Nếu tôi: "Nếu bắt đầu dùng AI lại từ số 0, mình sẽ cài đúng 3 công cụ này trước."
    - Về tôi: "Mình vừa làm xong video 8 phút mà không mở phần mềm dựng nào." (chỉ khi bạn thật sự đã làm)
    - Người đó vừa làm: "Một bạn sinh viên vừa [kết quả] chỉ bằng công cụ miễn phí này." (người và số liệu phải có thật)
- Sau hook: một bằng chứng nhanh (ảnh repo có số sao), tối đa 3 bước cách làm, quay lại kết quả ở cuối, một lời kêu gọi theo dõi kèm lời hứa cho video sau.

## Dựng

```
python <thư mục skill>/scripts/dung-video.py tiktok-studio/du-an/<ten>
```

Thêm `--xem-truoc` để chỉ xuất mỗi cảnh một ảnh (nhanh, dùng để kiểm tra bố cục). Thêm `--khong-giong` để dựng khi chưa cài giọng đọc.

Video có sẵn: chữ và thẻ chuyển động, chuyển cảnh, phụ đề karaoke (chữ đang đọc được tô màu nhấn; thời điểm từng chữ là ước lượng theo độ dài chữ), linh vật nhún theo giọng, tiếng hiệu ứng tự tổng hợp (pop, whoosh, ding). Tắt tiếng hiệu ứng bằng `"hieu_ung_am": false` trong mục `video` của cấu hình.
