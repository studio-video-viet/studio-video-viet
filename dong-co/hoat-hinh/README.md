# Xưởng hoạt hình

Bộ làm video hoạt hình TikTok (dọc 9:16) **vẽ hoàn toàn bằng code**.
Viết kịch bản JSON → một lệnh ra video có linh vật biết nói, giọng Hải Đăng, phụ đề karaoke, nhạc nền và tiếng hiệu ứng.
Đổi phong cách chỉ bằng một chữ, cùng kịch bản ra 12 kiểu hình khác nhau.

![bảng phong cách](du-an/meo-tiet-kiem-dien/xem-truoc/bang-phong-cach.jpg)

## Chạy

Cài một lần trên máy: Node 20+, `npm install` trong thư mục này rồi `npx playwright install chromium`; ffmpeg; Python 3 (numpy cho nhạc, dùng môi trường cài bằng `cai-dat/install.ps1`).

```
python lam-video.py du-an/meo-tiet-kiem-dien                 # giọng + hình + nhạc + ghép
python lam-video.py du-an/meo-tiet-kiem-dien --phong-cach neon-dem
node render.mjs anh du-an/meo-tiet-kiem-dien 2 8 15        # xem nhanh vài khung
node render.mjs bang-mau du-an/meo-tiet-kiem-dien --canh 2  # cùng 1 cảnh ở cả 12 phong cách
```

Kết quả: `du-an/<ten>/xuat/<ten>_<phong-cach>.mp4`, bản nhẹ `_nhe.mp4` (dưới 10MB để tải lên) và ảnh bìa `bia.jpg`. Hai khung đầu video chính là ảnh bìa nên TikTok tự lấy làm bìa. Tuỳ chỉnh bìa trong kịch bản: `"bia": {"chu", "nhan", "nhan_tu", "bieu_tuong", "tu_the"}` (mặc định lấy `tieu_de`, nhãn "MẸO HAY", tô màu cụm có con số). Xem trực tiếp trong trình duyệt: chạy một máy chủ tĩnh ở thư mục này và mở `index.html?du_an=du-an/<ten>&xem=1`.

## Kịch bản (`du-an/<ten>/kich-ban.json`)

Mỗi cảnh = một câu đọc (`loi`) + chữ trên màn hình (`chu`). Cảnh tự dài đúng bằng câu đọc.

| `loai` | Dùng cho | Trường thêm |
|---|---|---|
| `mo-dau` | câu mồi 2 giây đầu | `nhan_tu` (vị trí từ tô màu), `bieu_tuong`, `phu` |
| `noi` | linh vật nói, bong bóng thoại | `tu_the`, `bieu_tuong` |
| `meo` | thẻ mẹo đánh số | `so`, `bieu_tuong` |
| `con-so` | số lớn đếm lên | `so`, `so_chu`, `don_vi` |
| `so-sanh` | Đừng / Nên | `trai`, `phai` = `{nhan, chu, bieu_tuong, khi}` |
| `danh-sach` | tóm tắt 2–4 ý | `y` = `[{chu, bieu_tuong, khi}]` |
| `ket` | kêu gọi theo dõi | `nut`, `tu_the` |

`khi`: chữ khoá trong lời đọc, ý đó hiện ra đúng lúc giọng đọc tới chữ ấy.
Chung: `phong_cach` (để `tu-dong` thì tự chọn theo nội dung, xem dưới), `giong` (5a mặc định), `nhac` (`vui` / `em` / `khong`), `phu_de` (true/false), `tai_khoan`.

**Tư thế linh vật** (`tu_the`): dung, vay, chi, chi-len, vui, nghi, ngac, gioi-thieu, buon, ok.
**Biểu tượng** (`bieu_tuong`): bong-den, tien, dong-ho, tim, sao, dung, sai, dien, giot, la, nha, dien-thoai, gio-hang, qua, nhiet-ke, may-lanh, quat, o-cam, lua, may-giat, tu-lanh, noi, lich, bieu-do, kinh-lup, canh-bao, tui-tien.

## 12 phong cách (`phong-cach/`)

| Tên | Hợp với |
|---|---|
| `nha-am` Nhà Ấm (mặc định) | mọi mẹo nhà cửa, nhận diện kênh |
| `phan-bang` Bảng Phấn | giảng giải, "cô giáo chỉ cách" |
| `giay-cat` Giấy Cắt Lớp | nội dung nhẹ nhàng, gia đình |
| `but-sap` Bút Sáp Bé Con | mẹ và bé, đồ cho trẻ |
| `so-tay` Sổ Tay Bút Bi | checklist, ghi chú nhanh |
| `mau-nuoc` Màu Nước | sống chậm, cây cối, trang trí |
| `ban-ve` Bản Vẽ Kỹ Thuật | cấu tạo, thông số, so sánh máy |
| `pixel-8bit` Điểm Ảnh 8-bit | đồ công nghệ, chơi game |
| `neon-dem` Neon Đêm | tin giật gân, flash sale |
| `truyen-tranh` Truyện Tranh Pop | "sự thật bất ngờ", deal sốc |
| `son-mai-tet` Sơn Mài Tết | Tết, lễ, sale lớn |
| `phim-cu` Phim Hoạt Hình Xưa | chuyện "ngày xưa vs bây giờ" |

**Tự chọn phong cách** (`"phong_cach": "tu-dong"`): đếm từ khoá trong kịch bản theo `phong-cach/chon.json`, ưu tiên phong cách điểm cao. Tết, lì xì → Sơn Mài Tết. Sốc, sự thật, deal, sale → Truyện Tranh Pop. Em bé, trẻ nhỏ, mẹ bỉm → Bút Sáp. Ngày xưa, ông bà → Phim Xưa. Tự làm, trang trí, quà tặng → Giấy Cắt. Còn lại → Nhà Ấm. Muốn ép một kiểu thì ghi tên phong cách hoặc dùng `--phong-cach`. Sửa từ khoá trong `chon.json`.

Thêm phong cách mới: chép một file trong `phong-cach/`, đổi bảng màu `mau`, phông `phong`, kiểu bút `but` (`to`: phang, sap, gach, phan, cham, mau-nuoc, giay, bong-sang, but-da; `ve`: tron, phan, sap, sang, muc; `rung`/`soi` cho nét vẽ tay), hàm `nen` (nền động) và `lopPhu` (hạt, viền tối...). Linh vật, biểu tượng, bố cục tự theo phong cách mới.

## Cấu trúc

| File | Việc |
|---|---|
| `engine/but.js` | "cây bút": mọi hình vẽ qua đây, đổi cách tô và nét theo phong cách |
| `engine/linh-vat.js` | Bé Nhà: ngôi nhà biết nói, 10 tư thế, chớp mắt, miệng khớp giọng |
| `engine/bieu-tuong.js` | 27 biểu tượng vẽ bằng code, có chuyển động |
| `engine/bo-dung.js` | xếp cảnh theo thời gian giọng, 7 bố cục, 8 kiểu chuyển cảnh, phụ đề |
| `engine/chu.js` | ngắt dòng tiếng Việt, tự co chữ, hiện từng chữ, phụ đề karaoke |
| `giong.py` | gọi `tao-giong.py` (VieNeu), ra timing + độ mở miệng |
| `am-thanh.py` | nhạc nền tự tổng hợp + pop/whoosh/ding, tự hạ nhạc khi có giọng |
| `render.mjs` | Playwright + ffmpeg, render song song nhiều luồng |

## Bản quyền

Toàn bộ code, linh vật, bảng màu và phong cách ở đây viết mới, dùng thương mại được.
Ý tưởng "làm phim bằng code" tham khảo phạm vi tính năng của Lemo-Opuscar (lemomo-ai/lemo-opuscar), nhưng **không chép** code, prompt hay mô tả phong cách nào của dự án đó (mô tả phong cách của họ là CC BY-NC, cấm thương mại).
Phông chữ: SIL OFL (xem `phong-chu/GIAY-PHEP.txt`). Nhạc và tiếng hiệu ứng: tự tổng hợp bằng code, không có mẫu của ai.
Giọng: VieNeu-TTS (Apache-2.0), giọng có sẵn "Hải Đăng".
