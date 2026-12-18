# Studio Video Việt

Bộ công cụ mã nguồn mở để làm **video dọc 9:16 tiếng Việt** (TikTok, Reels, Shorts) bằng máy của bạn, chạy được trên CPU:

- **Video bán hàng / review sản phẩm** từ ảnh chụp trang sản phẩm: kịch bản kể chuyện, giọng đọc, phụ đề, zoom mượt, bìa.
- **Hoạt hình vẽ bằng code** (Playwright + canvas): linh vật, 13 phong cách, nhạc và hiệu ứng tự tổng hợp.
- **Giọng đọc tiếng Việt offline** bằng VieNeu-TTS (Apache-2.0, dùng thương mại được).
- **40 phong cách video** có sẵn phông chữ và ảnh xem trước.
- Bộ **skill cho Claude Code** để bạn chỉ cần nói "làm video bán hàng cho sản phẩm này".

Công cụ chỉ dựng video. Việc đăng bài luôn do bạn tự bấm.

## Bắt đầu nhanh (Windows, khoảng 10 phút)

Cần Windows 10/11 và khoảng 8 GB ổ trống cho model giọng. Không cần card đồ họa.

**Bước 1. Cài công cụ** (mở PowerShell, chạy xong thì đóng và mở lại PowerShell):

```powershell
winget install Git.Git Python.Python.3.11 Gyan.FFmpeg OpenJS.NodeJS.LTS
```

**Bước 2. Tải repo và cài:**

```powershell
git clone https://github.com/studio-video-viet/studio-video-viet.git
cd studio-video-viet
powershell -ExecutionPolicy Bypass -File cai-dat\install.ps1
```

**Bước 3. Dựng video mẫu:**

```powershell
powershell -ExecutionPolicy Bypass -File chay-thu.ps1
```

Lần đầu máy sẽ tải model giọng (vài GB), các lần sau dựng video 10 giây mất khoảng 1 phút trên CPU. Video ra ở `dong-co\video-ban-hang\vi-du\demo\`.

Chép `cau-hinh\brand.example.yaml` thành `cau-hinh\brand.yaml` rồi điền tên kênh, màu, hashtag của bạn (file này không được đưa lên git).

macOS/Linux: chưa có script cài, cài tay Python 3.11, ffmpeg rồi `pip install -r skills/giong-doc/requirements.txt pillow numpy`.

## Làm video của bạn

**Video bán hàng** (xem đầy đủ ở `dong-co/video-ban-hang/HUONG-DAN.md`):

1. Chép thư mục `dong-co\video-ban-hang\vi-du\demo` thành `dong-co\video-ban-hang\du-an\<ten-sp>`.
2. Bỏ ảnh sản phẩm của bạn vào `anh\`, sửa `canh.json` (tên ảnh, vùng cắt `cat`, lời đọc). Mẫu đầy đủ hơn: `vi-du-canh.json`.
3. Chạy:

```powershell
cd dong-co\video-ban-hang
..\..\.venv\Scripts\python.exe lam_video.py du-an\<ten-sp> --buoc tat-ca --doc-giong ..\..\skills\giong-doc\scripts\doc_giong.py
```

**Hoạt hình**: xem `dong-co/hoat-hinh/README.md` (có 3 kịch bản mẫu trong `du-an/`).

**Với Claude Code**: mở thư mục repo, gõ `/plugin marketplace add ./` rồi cài plugin `video-tieng-viet`, sau đó nói "bắt đầu".

## Cấu trúc

```
chay-thu.ps1          dựng video mẫu để kiểm tra máy
cai-dat/              install.ps1
cau-hinh/             brand.example.yaml
dong-co/
  video-ban-hang/     lam_video.py, mẫu canh.json, hướng dẫn quy trình
  hoat-hinh/          xưởng hoạt hình bằng code (Node + Playwright + Python)
skills/
  bat-dau/            kiểm tra máy, hướng dẫn bắt đầu
  giong-doc/          giọng đọc VieNeu-TTS
  phong-cach-video/   40 phong cách + phông chữ
  video-affiliate/    video bán hàng từ link sản phẩm
  video-review-ai/    video review công cụ AI
```

## Quy tắc nội dung nên giữ

- Chỉ dùng ảnh thật của sản phẩm, không bịa công dụng hay số liệu. Câu quảng cáo của hãng thì nói rõ "hãng ghi là…".
- Giá luôn ghi "lúc mình xem", vì giá đổi theo giờ.
- Ghi rõ nội dung có link tiếp thị hoặc có dùng AI khi nền tảng yêu cầu.

## Giấy phép

Code: MIT (xem `LICENSE`). Phông chữ, model giọng và công cụ bên ngoài giữ giấy phép riêng: xem `THIRD_PARTY.md`. Một số model giọng tiếng Việt khác (F5-TTS, viXTTS, VietTTS, VieNeu 0.3B) là **phi thương mại**, repo không dùng chúng.

Dự án cung cấp "như hiện có", không bảo đảm doanh thu hay lượt xem.
