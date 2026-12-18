# Định dạng một phong cách (phien_ban 1)

Mỗi phong cách là `phong-cach/<id>.json`. Kích thước (px) tính theo khung rộng 1080; khung khác thì nhân theo tỉ lệ `rộng / 1080`.

| Trường | Ý nghĩa |
|---|---|
| `id` | Mã, trùng tên file, chữ thường không dấu, nối bằng `-`. |
| `ten`, `mo_ta` | Tên và mô tả tiếng Việt để người dùng chọn. |
| `nhom` | `toi-gian`, `cong-nghe`, `nang-luong`, `doi-song`, `sang-trong`, `hoai-co`, `chu-de`. |
| `hop_voi`, `khong_hop` | Từ khoá chủ đề, dùng cho lệnh `goi-y`. |
| `mau.nen`, `mau.nen2` | Màu nền và màu thứ hai (cuối dải chuyển màu, hoặc bằng `nen`). |
| `mau.chu`, `mau.chu_phu` | Chữ chính (tương phản ≥ 4.5 với `nen` và `nen2`) và chữ phụ (tên kênh, chú thích). |
| `mau.nhan`, `mau.chu_tren_nhan` | Màu nhấn (dòng cuối tiêu đề, số thứ tự, biểu tượng) và chữ đặt trên nó. |
| `mau.phu`, `mau.chu_tren_phu` | Nền thẻ (card) và chữ trong thẻ. |
| `mau.khung` | Viền thẻ, bóng cứng, đường lưới, ánh phát sáng. |
| `mau.nut`, `mau.chu_tren_nut` | Nút/nhãn kêu gọi (link, giá) và chữ trên nút. |
| `phong_chu.tieu_de`, `phong_chu.noi_dung` | Tên file trong `phong-chu/`. Tất cả có đủ dấu tiếng Việt. |
| `phong_chu.chu_hoa_tieu_de` | `true` thì viết hoa toàn bộ tiêu đề. |
| `nen.kieu` | `tron`, `chuyen-mau`, `luoi`, `dong-ke`, `soc-cheo`, `ca-ro`, `tia`, `song`, `may`, `la`, `mau-nuoc`, `cau-vong`, `giay`, `hat-phim`, `bang`. |
| `the.bo_goc`, `the.vien` | Bán kính bo góc và độ dày viền thẻ (0 = không viền). |
| `the.bong` | `khong`, `mem` (bóng mờ), `cung` (bóng lệch đặc màu `khung`), `phat-sang` (quầng sáng màu `khung`). |
| `the.nghieng` | Độ nghiêng (độ) cho thẻ/nhãn, 0 = thẳng. |
| `chuyen_dong.vao` | Cách chữ/thẻ xuất hiện: `truot-len`, `truot-ngang`, `hien-dan`, `phong-to`, `nay` (nảy), `go-chu` (đánh máy), `ve-net` (hiện dần như vẽ). |
| `chuyen_dong.chuyen_canh` | `cat`, `mo-dan`, `lia` (lia nhanh), `xoa` (gạt), `nhap-nhay` (giật hình nhẹ), `phong-to`. |
| `chuyen_dong.nhip` | `cham` (~0.6 s/hiệu ứng), `vua` (~0.4 s), `nhanh` (~0.25 s). |
| `chuyen_dong.zoom_anh` | `true` = ảnh tĩnh phóng chậm (Ken Burns). |
| `chuyen_dong.nay_so` | `true` = con số, giá nảy lên khi xuất hiện. |
| `phu_de.kieu` | `hop` (hộp nền), `vien` (chữ viền dày), `karaoke` (ô màu chạy theo từ đang đọc), `noi-tu` (từ đang đọc to lên, đổi màu), `toi-gian` (chữ trần có bóng mờ), `bang-dinh` (dải băng dính). |
| `phu_de.vi_tri` | `duoi`, `giua`, `tren`. |
| `phu_de.chu_hoa`, `nen`, `chu`, `to` | Viết hoa; màu hộp/viền; màu chữ; màu tô từ đang đọc. |
| `phu_de.so_tu_moi_dong` | Số từ tối đa mỗi lần hiện. |
| `bo_cuc.can`, `bo_cuc.le` | Căn `giua`/`trai`, lề hai bên. |
| `bo_cuc.mau` | Bố cục gợi ý cho cảnh chính: `the-giua`, `tieu-de-to`, `chia-doi`, `o-so-lieu`, `cua-so-lenh`, `so-do`, `gia-to`, `bong-thoai`, `danh-sach`, `khung-anh`, `tem`, `cong-thuc`, `xep-hang`, `ban-tin`. |
| `noi_dung.giong_van`, `nhip_cau`, `emoji` | Giọng văn, độ dài câu (`ngan`/`vua`), có dùng emoji trong caption không. |
| `noi_dung.mo_dau_mau`, `ket_mau` | Câu mẫu có chỗ trống `{...}`. |
| `noi_dung.tranh` | Những điều tránh khi viết. |

`python scripts/phong_cach.py kiem-tra` kiểm tra mọi điều trên, kể cả độ tương phản (chữ thường ≥ 4.5, chữ to trên nút và nhãn ≥ 3.0, theo WCAG).
