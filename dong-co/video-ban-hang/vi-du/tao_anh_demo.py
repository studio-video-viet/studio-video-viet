"""Vẽ 3 ảnh sản phẩm giả (cốc giữ nhiệt) để chạy thử, không cần ảnh thật."""
from pathlib import Path
from PIL import Image, ImageDraw

RA = Path(__file__).resolve().parent / "demo" / "anh"
RA.mkdir(parents=True, exist_ok=True)
MAU = [("#f4e3c8", "#2f6f8f"), ("#d9ecf2", "#c2493d"), ("#efe6f7", "#3f7d4e")]
for i, (nen, coc) in enumerate(MAU, 1):
    im = Image.new("RGB", (1080, 1080), nen)
    d = ImageDraw.Draw(im)
    d.ellipse((240, 880, 840, 960), fill="#00000022")
    d.rounded_rectangle((330, 260, 750, 900), 60, fill=coc)
    d.rounded_rectangle((350, 200, 730, 300), 30, fill="#e6e6e6")
    d.rounded_rectangle((390, 420, 690, 560), 20, fill="#ffffff55")
    d.rectangle((330, 640, 750, 660), fill="#ffffff66")
    im.save(RA / f"coc-{i}.jpg", quality=88)
print("Đã vẽ ảnh mẫu vào", RA)
