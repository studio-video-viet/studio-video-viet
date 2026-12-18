---
name: phong-cach-video
description: Bộ 40 phong cách video dùng chung (bảng màu, phông tiếng Việt, nền, thẻ, chuyển động, kiểu phụ đề, bố cục, giọng văn) kèm ảnh xem trước. Dùng khi skill làm video cần chọn hoặc đổi giao diện, khi người dùng nói "phong cách <tên>", "đổi giao diện", "gợi ý phong cách cho video về ...".
---

# video-style

Kho phong cách để các skill làm video (TikTok, affiliate...) dùng chung, giống như `giong-doc` là kho giọng đọc. Mỗi phong cách là một file `phong-cach/<mã>.json`, có ảnh mẫu `xem-truoc/<mã>.jpg`. Cả bộ xem nhanh ở `xem-truoc/bang-tong.jpg`.

## Khi nào dùng
- Lần thiết lập đầu của một skill video, ở câu hỏi về giao diện.
- Người dùng nói "phong cách <tên/mã>", "đổi giao diện", "cho mình xem các phong cách".
- Trước khi dựng một video có chủ đề khác hẳn thường lệ (sale, Tết, mẹ và bé...).

## Cách làm
1. Lần đầu: `pip install -r requirements.txt` (chỉ cần Pillow; phông đã có sẵn trong `phong-chu/`).
2. Gợi ý theo chủ đề video:
   ```bash
   python scripts/phong_cach.py goi-y "review nồi chiên không dầu"
   ```
   Đưa 3 gợi ý cho người dùng chọn (kèm ảnh `xem-truoc/<mã>.jpg`), đề xuất cái đầu tiên. Muốn xem hết: `python scripts/phong_cach.py danh-sach [--nhom <nhóm>]`.
3. Áp vào cấu hình của skill video:
   ```bash
   python scripts/phong_cach.py ap-dung <mã> --cau-hinh <đường dẫn cau-hinh.json> [--kieu tiktok|affiliate] [--chep-phong]
   ```
   Không ghi `--kieu` thì tự đoán (có `giao_dien` → affiliate, còn lại → tiktok). `--chep-phong` chép phông vào cạnh file cấu hình để mang đi máy khác.
4. Khi viết kịch bản, theo `giong_van` trong cấu hình: giọng văn, độ dài câu, có dùng emoji không, câu mở đầu/kết mẫu, và những điều cần tránh. Câu mẫu có chỗ trống `{chu_de}`, `{san_pham}`, `{gia}`... Thay bằng nội dung thật và đừng chép nguyên câu.

## Skill video đọc phong cách thế nào
Xem `references/dinh-dang.md` (từng trường và giá trị hợp lệ) và `references/noi-vao-skill.md` (cách một bộ dựng video dùng các trường đó, có thể import `scripts/ve.py` để vẽ nền, thẻ, phụ đề cho giống ảnh mẫu).

## Thêm phong cách mới
Chép một file trong `phong-cach/`, đổi `id` (trùng tên file) và các giá trị, rồi chạy:
```bash
python scripts/phong_cach.py kiem-tra     # đủ trường, phông có thật, độ tương phản đạt
python scripts/xem_truoc.py <mã>          # vẽ ảnh mẫu
```
Không dùng hoạ tiết chấm lưới (halftone). Không đặt tên, màu hay linh vật của một thương hiệu có thật.

## Giới hạn
- Ảnh mẫu là ảnh tĩnh; chuyển động, chuyển cảnh và phụ đề karaoke là việc của bộ dựng video.
- Phông theo giấy phép SIL OFL 1.1 (Roboto Slab theo Apache 2.0), xem `phong-chu/giay-phep/`. Dùng thương mại được, nhưng không bán riêng file phông.
