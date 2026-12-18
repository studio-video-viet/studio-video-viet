# Nối một skill video với bộ phong cách

## 1. Áp phong cách vào cấu hình
```bash
python <video-style>/scripts/phong_cach.py ap-dung <mã> --cau-hinh <cau-hinh.json> --kieu tiktok
```
Ghi vào `hinh` (kiểu tiktok) hoặc `giao_dien` (kiểu affiliate):

```json
{
  "phong_cach": "neon-dem",
  "nguon_phong_cach": "video-style-skill",
  "mau": {"nen": "...", "nen2": "...", "chu": "...", "chu_phu": "...", "nhan": "...", "chu_tren_nhan": "...",
          "phu": "...", "chu_tren_phu": "...", "khung": "...", "nut": "...", "chu_tren_nut": "..."},
  "phong_chu": "/đường/dẫn/tuyệt/đối/ChakraPetch-700.ttf",
  "phong_chu_noi_dung": "/đường/dẫn/tuyệt/đối/ChakraPetch-500.ttf",
  "chu_hoa_tieu_de": true,
  "nen": {...}, "the": {...}, "chuyen_dong": {...}, "phu_de": {...}, "bo_cuc": {...}
}
```
Kiểu affiliate còn ghi thêm `giao_dien.mau_chinh` (= `nhan`) và `giao_dien.mau_nut` (= `nut`) cho bộ dựng cũ. Ở cả hai kiểu, `giong_van` (ngoài cùng) là phần `noi_dung` của phong cách. `hinh.linh_vat` được giữ nguyên. Bật/tắt phụ đề (`video.phu_de`) không bị đổi.

Bộ dựng cũ chỉ đọc `mau.nen/chu/nhan/phu/khung` và `phong_chu` vẫn chạy được. Trường mới là thêm vào, không đổi nghĩa trường cũ.

## 2. Vẽ giống ảnh mẫu (tuỳ chọn)
```python
import sys; sys.path.insert(0, "<video-style>/scripts")
from ve import doc_phong_cach, ve_nen, ve_the, ve_phu_de, chu_tren, phong

pc = doc_phong_cach("neon-dem")
anh = ve_nen(pc, 1080, 1920)                    # nền theo nen.kieu
ve_the(anh, pc, (72, 600, 1008, 1200))          # thẻ theo the.*
ve_phu_de(anh, pc, "Cái này miễn phí", tu_dang_doc=1)  # phụ đề, tô từ thứ 2
```
`ve_phu_de` tự thu nhỏ chữ cho vừa khung. `chu_tren(pc, ma_nen)` trả màu chữ đọc rõ trên một nền bất kỳ.

## 3. Gợi ý cách dựng chuyển động
- `vao`: `truot-len` dịch 60 px + hiện dần; `phong-to` từ 85% lên 100% có vọt nhẹ; `nay` vọt 110% rồi về 100%; `go-chu` hiện từng ký tự; `ve-net` hiện dần từ trái sang.
- `chuyen_canh`: `mo-dan` hoà 0.3 s; `lia` trượt ngang có nhoè chuyển động; `xoa` gạt một khối màu `nhan`; `nhap-nhay` 2–3 khung lệch màu; `cat` không hiệu ứng.
- Thời lượng mỗi hiệu ứng theo `nhip`. Ảnh tĩnh có `zoom_anh` thì phóng 100% → 108% suốt cảnh.
