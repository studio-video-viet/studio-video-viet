# Hướng dẫn: làm video review sản phẩm TikTok Shop (cho tác tử AI: Claude Code, Codex…)

Đọc hết file này một lần trước khi làm. Đây là quy trình đã dùng thực tế để làm video review từ ảnh chụp màn hình trang sản phẩm.

## 0. Luật cứng (không được phá)
1. **KHÔNG đăng** lên TikTok, Facebook, YouTube hay bất kỳ đâu. Người dùng tự đăng. Việc của bạn chỉ là giao mp4, bìa và caption.
2. **Chỉ dùng ảnh thật** do người dùng gửi (ảnh chụp màn hình trang sản phẩm TikTok Shop). Không vẽ minh họa, không dùng AI tạo ảnh sản phẩm.
3. **Không bịa.** Mọi con số và công dụng phải có trong ảnh hoặc tiêu đề sản phẩm. Câu quảng cáo của hãng thì nói "hãng ghi là…", "shop bảo…". Không được nói như mình đã dùng thử ("mình dùng rồi", "sờ thấy mềm"), vì mình chưa dùng.
4. Giá lấy từ ảnh và luôn nói "**lúc mình xem**". Gặp flash sale thì nhắc trong caption là giá đổi theo giờ.
5. Giọng đọc chỉ dùng **VieNeu-TTS** (Apache-2.0, được dùng thương mại). Không dùng edge-tts/HoaiMy cho bản đăng. Không dùng F5-TTS, viXTTS, VietTTS (giấy phép phi thương mại).
6. Không nhập mật khẩu, không bấm CAPTCHA.

## 1. Đầu vào
- Người dùng gửi 5–10 ảnh chụp màn hình điện thoại, khổ 1080x2340:
  - Ảnh xem ảnh sản phẩm (có "1/7", "2/7"… và nút "Tìm sản phẩm tương tự"). Ảnh sản phẩm là **ô vuông 1080x1080 nằm ở y = 609…1689**, nên `"cat": [0, 609, 1080, 1689]`.
  - Một ảnh trang sản phẩm có giá, % giảm, sao, đánh giá, "Đã bán". Cắt dải giá + tiêu đề + sao, ví dụ `[0, 1040, 1080, 1790]` hoặc `[0, 1170, 1080, 1850]`. Mở ảnh ra đo lại cho đúng vùng.
- Ghi lại từ ảnh: tên sản phẩm, quy cách (số tờ/kg/kích thước), chất liệu, công dụng hãng ghi, giá hiện tại, giá gốc, khuyến mãi (mua X tặng Y), sao, số đánh giá, số đã bán.

## 2. Thư mục
```
dong-co/video-ban-hang/
  lam_video.py          # công cụ dựng (đừng sửa nếu không cần)
  vi-du-canh.json       # mẫu canh.json (video nước giặt)
  du-an\<ten-sp>\       # mỗi sản phẩm 1 thư mục, tên không dấu, gạch ngang
    anh\                # ảnh người dùng gửi, giữ nguyên tên
    canh.json           # bạn viết
    kich-ban.json       # lam_video.py tự sinh cho bước giọng
    giong\              # canh-01.wav … ket.wav, timing.json
    <ten>-review.mp4    # video
    <ten>-bia.jpg       # bìa
    caption.txt         # bạn viết
```

## 3. Kịch bản: kể chuyện, không đọc thông số khô khan
Người xem chê bản đọc thông số là "khô khan". Video phải đi theo mạch **người thật, chuyện thật**:

| Cảnh | Vai trò | Ví dụ (nước giặt) |
|---|---|---|
| 1 | **Desire Hook** (bắt buộc) | "Gửi ai giặt máy mà muốn quần áo vừa sạch vừa thơm lâu, chỉ cần đổi đúng loại nước giặt." |
| 2 | **Nỗi khổ** quen thuộc, có câu hỏi kéo người xem vào | "Áo dính cà phê, nước sốt, giặt xong vẫn còn vệt mờ, phơi trời nồm thì ám mùi. Khó chịu lắm đúng không?" |
| 3–6 | **Lý do nên mua**, mỗi cảnh một ý, gắn với đời sống | "Lau miệng cho con cũng yên tâm", "Máy cửa trước thì lấy can oải hương" |
| 7 | **Giá trị/khuyến mãi**, quy về số dễ hiểu | "tính ra chưa tới mười nghìn một bịch" |
| cuối | **Bằng chứng + CTA** | "Hơn 450 nghìn lượt bán rồi đó. Bấm giỏ hàng bên dưới, xem còn giá này không nha." |

**Luật Desire Hook** (áp cho mọi video của dự án):
- 1–2 câu đầu dưới 15 chữ: **ai đó quen thuộc** ("Gửi ai hay vào bếp", "Gửi ai giặt máy") + **điều họ mong muốn** ("bếp gọn hẳn", "sạch vừa thơm lâu") + **điều kiện dễ dàng** ("chỉ cần dán một cái móc", "chỉ cần đổi đúng nước giặt").
- KHÔNG mở đầu bằng tên sản phẩm, giá hay câu chào.
- Ảnh cảnh 1 phải là ảnh đẹp nhất cho thấy kết quả (sản phẩm đang dùng, đang treo…).

Giọng văn: nói như người thật kể cho bạn, câu ngắn, có "nha", "đó", "đúng không". Mỗi cảnh 1–2 câu. Tổng **28–35 giây**, tối đa 60 giây. Kịch bản khoảng 8 cảnh, 90–110 chữ.

### Chữ đọc và chữ hiện (quan trọng)
- `loi` = phụ đề trên video, **dùng số** ("368 tờ", "166 nghìn").
- `doc` = câu cho TTS đọc. Nếu khác `loi` thì **viết số bằng chữ** ("ba trăm sáu mươi tám") và **phiên âm tên nước ngoài** ("Ma tíc", "Iu ni li vơ"). Tránh từ tiếng Anh như "flash sale", hãy nói "giảm giá". Không có `doc` thì TTS đọc `loi`.

## 4. canh.json
Xem mẫu `vi-du-canh.json`. Các trường:
```json
{
 "ten": "nuoc-giat-mau",
 "giong": "hai-dang", "toc_do": 1.1,
 "nhac_nen": "nhac-nen/nhac-cua-ban.mp3",
 "canh": [
  {"anh": "a.jpg", "cat": [0,609,1080,1689],
   "tieu_de": "Đồ giặt sạch, thơm lâu",      // chữ to trên cùng, tối đa ~20 ký tự cho 1 dòng
   "phu_de": "chỉ cần đổi đúng nước giặt",   // nhãn đỏ, tối đa ~28 ký tự
   "loi": "câu phụ đề có số",
   "doc": "câu đọc, số viết bằng chữ (không bắt buộc)",
   "mau_chu": "#5a2d0c"}                     // không bắt buộc
 ],
 "bia": {"dong_1": "ĐỒ SẠCH, THƠM LÂU", "dong_2": "chỉ cần đổi nước giặt",
         "nhan_do": "Nước giặt · can gần 3 ký", "nhan_duoi": "Đang giảm từ 166K",
         "mau_chu": "#0d2a6b"}
}
```
- Cảnh cuối là cảnh `ket` (CTA). Số cảnh = số file giọng.
- Màu chữ hợp với tông ảnh: nâu `#5a2d0c` cho ảnh màu kem, xanh navy `#0d2a6b` cho ảnh đỏ hoặc xanh.
- Bìa: dòng 1 viết HOA, là kết quả người xem muốn; dòng 2 là điều kiện dễ; nhãn đỏ là quy cách nổi bật; nhãn dưới là giá trị/giá.

## 5. Giọng đọc (VieNeu-TTS, chạy CPU trên PC)
- **Chỉ một giọng: Hải Đăng** (`hai-dang`), tốc độ **1.1**. Muốn đổi giọng thì sửa `giong` trong canh.json theo danh sách ở `skills/giong-doc/giong.json`.
- Script đọc: `skills/giong-doc/scripts/doc_giong.py`.
- Python của env VieNeu: Python 3.11 trong môi trường ảo cài bằng `cai-dat/install.ps1` (có vieneu + Pillow).
- Nếu VieNeu lỗi thì DỪNG và báo lỗi. Không âm thầm chuyển sang edge-tts.
## 6. Lệnh chạy
```powershell
cd dong-co\video-ban-hang
# python của env VieNeu (có Pillow); cần ffmpeg + ffprobe trong PATH
..\..\.venv\Scripts\python.exe lam_video.py du-an\<ten> --buoc tat-ca --doc-giong ..\..\skills\giong-doc\scripts\doc_giong.py
# chạy lại từng bước:
python lam_video.py du-an\<ten> --buoc giong --doc-giong ...   # chỉ đọc lại giọng
python lam_video.py du-an\<ten> --buoc dung                    # chỉ dựng lại video
python lam_video.py du-an\<ten> --buoc bia                     # chỉ làm lại bìa
```
Thiếu Pillow thì `pip install pillow`. Dựng mất khoảng 1 phút trên CPU.

### Video được dựng thế nào (đừng đổi nếu người dùng không yêu cầu)
- 1080x1920, 30 fps, H.264 CRF 19, AAC 160k.
- Nền là chính ảnh đó phóng to, làm mờ, sáng lên. Ảnh sản phẩm rộng 1000 px đặt giữa vùng y 470–1540. Tiêu đề ở trên, phụ đề hộp đen mờ ở y 1560.
- **Zoom mượt**: mỗi cảnh ảnh to dần đúng **4%**, nhanh dần rồi chậm dần, dùng biến đổi affine BICUBIC dưới mức điểm ảnh, nên **không rung, không lắc**. Mắt không nhận ra là đang zoom nhưng nền tảng vẫn thấy là video. Kiểu zoompan cũ bị chê cũ vì lắc lư. **Không** dùng `zoompan` của ffmpeg. **Không** fade đen giữa các cảnh (cắt thẳng).
- Mỗi cảnh dài bằng câu đọc + 0,3 giây.
- Nhạc nền là nhạc của bạn (trường `nhac_nen`) ở âm lượng 0,12, fade ra 1,5 giây; cả bài chuẩn hóa về **-14 LUFS**.

## 7. Kiểm tra chất lượng (bắt buộc trước khi giao)
```powershell
ffprobe -v error -show_entries format=duration,size:stream=width,height -of compact du-an\<ten>\<ten>-review.mp4
ffmpeg -i du-an\<ten>\<ten>-review.mp4 -af ebur128 -f null - 2>&1 | Select-String "I:" | Select -Last 1
```
Đạt khi: 1080x1920; thời lượng dưới 60 giây (lý tưởng 28–35); file dưới 15 MB; âm lượng khoảng -14 LUFS (±1); có đủ 8 file giọng Hải Đăng (đọc `giong\timing.json` thấy `"giong": "hai-dang"`); có file bìa.
Rồi trích 4 khung hình (0,4s, giữa đoạn 1, giữa đoạn 2, cuối) và tự xem: chữ không tràn mép, không che sản phẩm, phụ đề khớp lời đọc.
```powershell
foreach ($t in 0.4,6,15,30) { ffmpeg -v error -y -ss $t -i <video> -frames:v 1 -vf scale=360:-1 khung_$t.jpg }
```

## 8. Caption (caption.txt)
```
<Câu hook, giống cảnh 1> <1 emoji>

<2–3 câu kể nỗi khổ + lý do mua, có số liệu thật>
• <biến thể/phân loại nếu có>

Lúc mình xem giá <giá>đ (<ghi chú khuyến mãi>).
👉 Bấm giỏ hàng bên dưới xem giá hôm nay nha.

#<5–8 hashtag tiếng Việt không dấu theo sản phẩm> #tenkenhcuaban
```
Đọc lại cho tự nhiên như người thật viết: không dùng câu sáo kiểu AI ("trải nghiệm tuyệt vời", "nâng tầm"), không dùng gạch ngang dài.

## 9. Giao cho người dùng
Gửi 3 file: `<ten>-review.mp4`, `<ten>-bia.jpg`, `caption.txt`, kèm 2–3 dòng tóm tắt hook, độ dài và giá đã dùng. Không đăng.

## 10. Khi người dùng nhắn yêu cầu sửa
- "làm lại giọng X" → đổi `giong` trong canh.json, chạy `--buoc giong` rồi `--buoc dung`.
- "nói khô khan / chưa cuốn" → viết lại theo bảng ở mục 3, thêm nỗi khổ cụ thể và câu hỏi.
- "khung lắc / zoom lộ" → giảm `ZOOM` trong lam_video.py (0.03), không đổi cách nội suy.
- Ảnh mới cho sản phẩm khác → tạo thư mục du-an mới, đừng ghi đè dự án cũ.
