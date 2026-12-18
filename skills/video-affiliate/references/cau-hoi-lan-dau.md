# Câu hỏi lần đầu

## Cách hỏi: khung chọn có dấu tích

**Ưu tiên dùng công cụ `AskUserQuestion` của Claude Code.** Người dùng chỉ cần bấm chọn, không phải gõ. Mỗi lượt dưới đây là **một** lần gọi công cụ.

- Mỗi lần gọi tối đa 4 câu, mỗi câu 2–4 lựa chọn. `header` ngắn (≤ 12 ký tự).
- Đặt lựa chọn gợi ý **lên đầu** và thêm "(gợi ý)" vào cuối nhãn.
- Câu ghi **[chọn nhiều]** thì bật `multiSelect: true` (hiện ô tích).
- Công cụ tự thêm ô "Other" để người dùng gõ câu trả lời riêng, nên không cần thêm lựa chọn "Khác".
- Câu ghi **[gõ]** không hợp với ô chọn: hỏi bằng một câu ngắn trong khung chat ngay sau lượt đó.

**Không có công cụ `AskUserQuestion`** (ví dụ chạy trong ứng dụng khác): hỏi bằng tin nhắn, mỗi lượt một tin, dạng ô tích để người dùng chép lại và đánh dấu:

```
Lượt 1/5 · Kênh
1. Bạn muốn đăng video ở đâu? (chọn nhiều)
   ☐ YouTube Shorts (gợi ý)
   ☐ Facebook Reels (gợi ý)
```

Cho phép trả lời gọn kiểu `1: YT, FB · 2: a` hoặc gõ "mặc định" để lấy hết gợi ý của lượt đó. Đừng hỏi lại câu người dùng đã trả lời trước đó.

Trước lượt 1, nói một câu: "Mình hỏi 5 lượt ngắn, bấm chọn là xong, khoảng 2 phút. Trả lời xong mình lưu lại, lần sau không hỏi nữa."

## Lượt 1/5 · Kênh

| # | header | Câu hỏi | Lựa chọn (gợi ý đứng đầu) | Lưu vào |
|---|---|---|---|---|
| 1 | Nền tảng | Bạn muốn đăng video ở đâu? **[chọn nhiều]** | YouTube Shorts (gợi ý) · Facebook Reels (gợi ý) | `kenh.nen_tang` |
| 2 | Kênh YT | Bạn đã có kênh YouTube chưa? *(chỉ hỏi nếu chọn YouTube)* | Đã có · Chưa có, chỉ mình cách tạo | `kenh.da_co_kenh.youtube` |
| 3 | Trang FB | Bạn đã có Trang Facebook (Page) chưa? *(chỉ hỏi nếu chọn Facebook)* | Đã có · Chưa có, chỉ mình cách tạo | `kenh.da_co_kenh.facebook` |
| 4 | Tên kênh | Có hiện tên kênh trên video không? | Có, mình gõ tên (gợi ý) · Không hiện | `kenh.ten_hien_thi` |

- Câu 4 chọn "Có" → **[gõ]** "Tên kênh hiện trên video là gì? Ví dụ `@ten_kenh`."
- Chưa có kênh YouTube: tạo tại https://www.youtube.com/create_channel. Chưa có Trang Facebook: tạo tại https://www.facebook.com/pages/create (nên dùng Trang riêng thay vì trang cá nhân).

## Lượt 2/5 · Shopee Affiliate

| # | header | Câu hỏi | Lựa chọn | Lưu vào |
|---|---|---|---|---|
| 5 | Shopee Aff | Bạn đã tham gia Shopee Affiliate chưa? | Rồi, đã được duyệt · Đang chờ duyệt · Chưa, chỉ mình cách đăng ký | `shopee.da_co_affiliate` |
| 6 | Open API | Bạn có quyền dùng Shopee Affiliate Open API chưa? | Chưa có (gợi ý) · Có rồi · Không biết là gì | `shopee.co_open_api` |
| 7 | Sub_id | Gắn Sub_id để biết đơn đến từ nền tảng nào? | Có, dùng `yt` và `fb` (gợi ý) · Không cần | `shopee.sub_id` |

- Câu 5 chưa tham gia: gửi https://affiliate.shopee.vn và giải thích ngắn: đăng nhập bằng tài khoản Shopee, khai báo các kênh sẽ đăng, chờ duyệt. Được duyệt mới tạo được link có hoa hồng. Vẫn cấu hình tiếp được.
- Câu 6 "Không biết là gì": giải thích một câu: Open API cho phép lấy tên, giá, ảnh sản phẩm chính thức thay vì bạn tự gửi; phải xin quyền riêng với Shopee. Lưu `false`.

## Lượt 3/5 · Sản phẩm và hình ảnh

| # | header | Câu hỏi | Lựa chọn | Lưu vào |
|---|---|---|---|---|
| 8 | Ngành hàng | Bạn định làm ngành hàng nào? **[chọn nhiều]** | Gia dụng, nhà cửa · Làm đẹp · Mẹ và bé · Thời trang | `nganh_hang` |
| 9 | Ảnh SP | Ảnh sản phẩm lấy từ đâu? | Tự chụp, quay khi có hàng (gợi ý) · Ảnh của shop (khi được phép) · Cả hai | `anh_san_pham` |

- Ngành khác (đồ công nghệ, thú cưng, thể thao...) người dùng gõ vào ô "Other".
- Nói rõ sau lượt này: skill không dùng ảnh AI vẽ thay sản phẩm thật.

## Lượt 4/5 · Giọng và giao diện

| # | header | Câu hỏi | Lựa chọn | Lưu vào |
|---|---|---|---|---|
| 10 | Giọng đọc | Video dùng giọng gì? | Giọng AI tiếng Việt (gợi ý) · Tự thu giọng mình · Không lời, chỉ chữ và nhạc | `giong.kieu` |
| 11 | Màu kênh | Màu chủ đạo của kênh? | Xanh dương (gợi ý) · Cam · Hồng · Xanh lá | `giao_dien.mau_chinh` |
| 12 | Độ dài | Mỗi video dài bao nhiêu? | 25–35 giây (gợi ý) · 15–20 giây · 40–60 giây | `do_dai_giay` |

- Mã màu: Xanh dương `#2563EB`, Cam `#EA580C`, Hồng `#DB2777`, Xanh lá `#16A34A`. Người dùng có thể gõ mã màu riêng vào "Other".
- Độ dài lưu số giữa khoảng: 30, 18 hoặc 50.
- Câu 10 chọn giọng AI (`voice-skill`): dùng skill `giong-doc` (có sẵn trong bộ) để giới thiệu danh sách giọng và cho nghe thử, rồi lưu `giong.ten_giong`, `giong.toc_do`. Lần đầu dùng giọng thì cài thư viện theo `giong-doc/SKILL.md`. Tự thu: `tu-thu`. Không lời: `khong`.

## Lượt 5/5 · Link và đăng bài

| # | header | Câu hỏi | Lựa chọn | Lưu vào |
|---|---|---|---|---|
| 13 | Chỗ để link | Để link sản phẩm ở đâu? **[chọn nhiều]** | Nút vàng trên video (gợi ý) · Bình luận ghim (gợi ý) · Mô tả video | `cach_gan_link`, `chu_nut_link` |
| 14 | Đăng bài | Đăng video thế nào? | Skill dựng xong, mình tự bấm đăng (gợi ý) · Claude đăng giúp qua trình duyệt | `dang_bai` |
| 15 | Công khai | Câu công khai hoa hồng ở cuối video? | "Mình có nhận hoa hồng nhỏ nếu bạn mua qua link" (gợi ý) · Mình tự viết | `cong_khai` |

- Câu 13: nói rõ link trong mô tả và bình luận của **YouTube Shorts** thường không bấm được, người xem phải chép link; kênh đủ điều kiện YouTube Shopping thì nên gắn sản phẩm. Facebook Reels thì bình luận ghim vẫn bấm được. Chữ trên nút theo chỗ để link, ví dụ "Link ở bình luận ghim".
- Câu 14 chọn Claude đăng giúp: trước khi lưu, nói rõ việc tự động đăng qua trình duyệt có thể trái điều khoản của YouTube và Facebook, tài khoản có thể bị hạn chế, người dùng tự chịu rủi ro. Claude không nhập mật khẩu hay giải captcha. Hỏi lại một lần để xác nhận. Lưu `tu-dong`, còn lại `tu-bam`.
- Câu 15 "Mình tự viết" → **[gõ]** câu công khai.

## Sau khi hỏi xong

- Ghi `cau-hinh-affiliate.json` vào thư mục làm việc (mẫu: `mau/cau-hinh.mau.json`).
- Tóm tắt lại dạng danh sách đã tích cho người dùng xác nhận, ví dụ:
  ```
  ✅ Đăng: YouTube Shorts, Facebook Reels
  ✅ Tên kênh: @shopcuaminh
  ✅ Shopee Affiliate: đã duyệt · Sub_id: yt, fb
  ✅ Ngành: Gia dụng · Ảnh: tự chụp
  ✅ Giọng: AI (hai-dang, 1.0x) · Màu: xanh dương · 30 giây
  ✅ Link: nút trên video + bình luận ghim · Tự bấm đăng
  ```
- Nếu thư mục làm việc là một kho git, thêm `cau-hinh-affiliate.json` và `du-an/` vào `.gitignore` để không lỡ đưa link affiliate lên mạng.
- Chạy `scripts/kiem_tra_may.py`.
