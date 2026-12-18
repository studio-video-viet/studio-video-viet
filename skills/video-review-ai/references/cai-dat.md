# Cài đặt công cụ

Chạy `python <thư mục skill>/scripts/kiem-tra.py` để biết máy còn thiếu gì. Hướng dẫn người dùng cài từng thứ, mỗi lần một bước, đợi họ báo xong rồi mới sang bước sau.

## Python 3.9 trở lên và Pillow

- Windows: tải ở python.org, khi cài nhớ tích "Add python.exe to PATH".
- macOS: `brew install python`
- Sau đó: `pip install pillow`

## ffmpeg

- Windows: `winget install Gyan.FFmpeg` (mở lại cửa sổ lệnh sau khi cài)
- macOS: `brew install ffmpeg`
- Ubuntu/Debian: `sudo apt install ffmpeg`

## Công cụ chụp ảnh (không bắt buộc)

```
pip install playwright
python -m playwright install chromium
```

Dùng cho `scripts/chup-anh.py`. Không cài thì tự chụp màn hình rồi bỏ ảnh vào thư mục `anh/` của dự án.

## Bộ phong cách

**Skill `phong-cach-video` (có sẵn trong bộ)**: 40 phong cách dựng sẵn (màu, phông chữ có dấu tiếng Việt, kiểu nền, kiểu thẻ, chuyển động, kiểu phụ đề). Đổi phong cách bất cứ lúc nào bằng câu "đổi phong cách", Claude chạy `phong_cach.py ap-dung <mã> --cau-hinh tiktok-studio/cau-hinh.json --kieu tiktok`.

## Phông chữ

Không bắt buộc. Nếu không chọn phông, skill tự tìm phông có dấu tiếng Việt trên máy (Arial trên Windows và macOS, DejaVu trên Linux).

Muốn phông đẹp hơn: tải một phông miễn phí có giấy phép SIL Open Font License từ Google Fonts (ví dụ Be Vietnam Pro, Montserrat, Nunito đều có dấu tiếng Việt), lấy file `.ttf`, rồi ghi đường dẫn vào `hinh.phong_chu`.

## Giọng đọc

Bộ skill đã kèm skill giọng đọc tiếng Việt `giong-doc` (VieNeu-TTS, 25 giọng, chạy offline). Skill đó giúp nghe thử và chọn giọng; lần đầu cài thư viện theo `giong-doc/SKILL.md`. Sau đó đặt trong cấu hình:

```json
"giong": {"kieu": "voice-skill", "ten_giong": "<mã giọng đã chọn>", "toc_do": 1.0}
```

`toc_do` là số (0.9 chậm, 1.0 vừa, 1.1 nhanh). Bộ dựng tự tìm skill `giong-doc` nằm cạnh nó. Dùng bản giọng ở chỗ khác thì thêm `"script": "<đường dẫn tới doc_giong.py>"`.

Muốn dùng công cụ đọc khác thì bỏ `kieu`, ghi một dòng lệnh vào `giong.lenh`, với ba chỗ trống:

- `{van_ban_file}`: đường dẫn file chữ (UTF-8) chứa câu cần đọc
- `{van_ban}`: chính câu cần đọc (chỉ dùng khi công cụ không đọc được từ file)
- `{ra}`: đường dẫn file âm thanh cần ghi ra

Đuôi file ra mặc định là `.wav`. Công cụ ghi ra mp3 thì đặt thêm `"duoi": "mp3"` trong mục `giong`. Ví dụ:

```json
"giong": {
  "loai": "nu",
  "toc_do": "vua",
  "cong_cu": "ten-cong-cu",
  "lenh": "ten-cong-cu --input {van_ban_file} --output {ra}",
  "duoi": "wav"
}
```

Muốn tự đọc: thu âm từng cảnh vào `giong/01.wav`, `giong/02.wav`... trong thư mục dự án, để trống `giong.lenh` và đặt `"giong": {"tu_thu": true}`.

Mỗi giọng có giấy phép riêng. Người dùng phải tự kiểm tra giọng mình chọn có được dùng cho kênh kiếm tiền không. Không dùng giọng nhân bản từ người khác khi chưa được họ đồng ý.

## Nhạc nền

Không bắt buộc. Chỉ dùng nhạc bạn có quyền dùng: nhạc tự làm, nhạc có giấy phép miễn phí bản quyền, hoặc thêm nhạc bằng thư viện nhạc của TikTok lúc đăng. Ghi đường dẫn file vào `video.nhac_nen`.
