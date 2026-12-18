# Thiết lập lần đầu

Mục tiêu: hỏi người dùng vài câu, lưu câu trả lời vào `tiktok-studio/cau-hinh.json`, để những lần sau chỉ cần nói "làm video về...".

## Cách hỏi: dùng khung chọn có dấu tích

Hỏi bằng công cụ **AskUserQuestion** của Claude Code. Công cụ này hiện khung chọn, người dùng chỉ cần bấm, không phải gõ. Mỗi lần gọi tối đa 4 câu, mỗi câu 2 đến 4 lựa chọn. Claude Code tự thêm ô "Khác" để người dùng gõ câu trả lời riêng, nên không cần tự thêm lựa chọn đó.

- Hỏi đúng 4 lượt dưới đây, mỗi lượt một lần gọi AskUserQuestion.
- `header` của mỗi câu là nhãn ngắn (tối đa 12 ký tự), ví dụ "Kênh", "Chủ đề".
- Câu có `multiSelect: true` hiện ô tích, chọn được nhiều. Câu còn lại chọn một.
- Lựa chọn nên dùng nhất đặt đầu tiên và thêm "(gợi ý)" vào cuối nhãn.
- Môi trường không có AskUserQuestion (ví dụ chạy ngoài Claude Code) thì hỏi cùng các câu đó dạng chữ: mỗi lựa chọn một dòng có ô ☐ và số thứ tự, người dùng trả lời bằng số.
- Hỏi xong 4 lượt thì tóm tắt cấu hình trong một bảng ngắn, hỏi "Đúng chưa?" rồi mới lưu.

## Lượt 1: kênh

| header | Câu hỏi | Lựa chọn | Nhiều? |
|---|---|---|---|
| Kênh | Bạn đã có kênh TikTok chưa? | Có rồi / Chưa, mình tạo sau / Chưa, giúp mình đặt tên | không |
| Chủ đề | Kênh nói về chủ đề gì? | Công cụ AI miễn phí cho người mới / AI cho dân văn phòng / AI cho người làm nội dung / Công cụ cho lập trình viên | không |
| Người xem | Người xem chính là ai? | Học sinh, sinh viên / Dân văn phòng / Chủ shop, kinh doanh online / Lập trình viên | có |

Sau lượt này:

- Chọn "Có rồi": hỏi thêm tên kênh và @tài khoản (gõ chữ).
- Chọn "giúp mình đặt tên": đề xuất 5 tên ngắn, dễ đọc, hợp chủ đề, cho chọn bằng AskUserQuestion (4 tên, ô "Khác" để gõ tên riêng). Nhắc người dùng tự kiểm tra tên chưa có ai dùng trên TikTok và chưa trùng thương hiệu đã đăng ký.

## Lượt 2: hình ảnh

| header | Câu hỏi | Lựa chọn | Nhiều? |
|---|---|---|---|
| Màu sắc | Bạn thích kiểu hình nào? | Tối giản sáng (nền trắng, chữ đen) / Công nghệ tối (nền tối, màu nhấn nổi) / Tươi vui (nền màu, chữ to) / Tự chọn màu | không |
| Linh vật | Bạn có muốn linh vật (nhân vật đại diện) không? | Không cần, chỉ chữ và ảnh chụp / Có, mình đã có ảnh PNG / Có, giúp mình nghĩ linh vật mới | không |
| Trên video | Bạn muốn hiện gì trên video? | Phụ đề lời đọc / Tên @tài khoản ở góc trên / Nhãn LINK dưới ảnh chụp / Nhạc nền | có |

Sau lượt này:

- Bộ phong cách `phong-cach-video` có sẵn cạnh skill này (`<video-style>` = thư mục `../phong-cach-video`): thay câu Màu sắc bằng câu "Phong cách hình?". Chạy `python <video-style>/scripts/phong_cach.py goi-y "<chủ đề kênh>" --so 3`, đưa 3 phong cách gợi ý làm 3 lựa chọn (lựa chọn đầu ghi "(gợi ý)"), lựa chọn thứ tư là "Xem cả 40 phong cách" (mở ảnh trong `<video-style>/xem-truoc/`). Chọn xong thì chạy `python <video-style>/scripts/phong_cach.py ap-dung <mã> --cau-hinh tiktok-studio/cau-hinh.json --kieu tiktok`. Lệnh này ghi màu, phông chữ, kiểu thẻ, chuyển động và kiểu phụ đề vào mục `hinh`; bộ dựng tự đọc hết. Không cài thì dùng câu Màu sắc như bảng trên.
- "Tự chọn màu": hỏi mã màu hoặc tên màu. Lưu thành 4 màu `nen`, `chu`, `nhan` (màu nhấn), `phu` (màu nền thẻ), đủ tương phản để đọc trên điện thoại.
- "đã có ảnh PNG": hỏi đường dẫn file (nền trong suốt).
- "giúp mình nghĩ linh vật mới": làm theo `references/linh-vat.md` (hỏi ý, đề xuất 3 ý tưởng, viết câu lệnh tạo ảnh, tách nền). Có thể làm sau, không chặn việc thiết lập.
- "Nhạc nền": hỏi đường dẫn file nhạc người dùng có quyền dùng. Chưa có thì để trống, có thể thêm nhạc từ thư viện TikTok lúc đăng.
- Phông chữ không hỏi. Mặc định dùng phông có dấu tiếng Việt trên máy. Người dùng muốn đổi thì xem `cai-dat.md`.

## Lượt 3: giọng và độ dài

| header | Câu hỏi | Lựa chọn | Nhiều? |
|---|---|---|---|
| Giọng | Giọng đọc thế nào? | Giọng nữ / Giọng nam / Tự thu âm giọng mình / Không đọc, chỉ chữ | không |
| Tốc độ | Đọc nhanh hay chậm? | Vừa (gợi ý) / Nhanh / Chậm | không |
| Độ dài | Mỗi video dài bao lâu? | 30 đến 45 giây / 45 đến 60 giây (gợi ý) / 60 đến 90 giây | không |
| Lịch đăng | Bao lâu đăng một video? | Mỗi ngày 1 video / 3 video một tuần / 1 video một tuần / Khi nào rảnh | không |

Sau lượt này:

- Giọng nữ hoặc nam: skill này không kèm giọng đọc. Skill giọng `giong-doc` có sẵn trong bộ: dùng nó cho người dùng nghe thử và chọn đúng giọng, rồi lưu `giong.kieu = "voice-skill"`, `giong.ten_giong`, `giong.toc_do` (0.9 chậm, 1.0 vừa, 1.1 nhanh). Nếu chưa cài, hướng dẫn theo `cai-dat.md`.
- Tự thu âm: lưu `giong.tu_thu = true`, nói rõ tên file cần thu (`giong/01.wav`, `giong/02.wav`...).
- Không đọc: để trống mục `giong`.
- Lịch đăng chỉ để gợi ý, skill không tự đăng theo lịch.

## Lượt 4: đăng bài và ghi nhớ

| header | Câu hỏi | Lựa chọn | Nhiều? |
|---|---|---|---|
| Đăng bài | Đăng video lên TikTok thế nào? | Mình tự đăng (gợi ý) / Mở trình duyệt giúp, mình bấm Đăng / Tự động hoàn toàn | không |
| Ghi nhớ | Bạn muốn video nào cũng có gì? | Câu chào mở đầu cố định / Câu kết cố định / Hashtag cố định / Không cần | có |

Sau lượt này:

- Chọn cách 2 hoặc 3 (đăng giúp, tự động): đọc `dang-bai.md`, nói rõ rủi ro, hỏi lại bằng AskUserQuestion "Bạn đã hiểu rủi ro và vẫn muốn bật?" (Có / Không, mình tự đăng). Chỉ lưu khi người dùng chọn Có.
- Với mỗi mục đã tích ở câu Ghi nhớ: hỏi nội dung (gõ chữ). Hỏi thêm một câu ngắn: có từ nào không muốn dùng trong video không.

## Lưu cấu hình

Chép `templates/cau-hinh.mau.json` vào `tiktok-studio/cau-hinh.json` trong thư mục đang làm việc, điền câu trả lời. Thư mục dự án video sẽ là `tiktok-studio/du-an/<ten-video>/`.

Lưu xong thì nói ngắn gọn: "Xong rồi. Từ giờ bạn chỉ cần nói: làm video về <tên công cụ>."

Không lưu mật khẩu, token hay cookie vào cấu hình.
