# Nền Template 02

Nền dọc 9:16 của video “Tại sao phải nhịn tiểu khi siêu âm thai?” bản V1. Nền chuyển từ xanh bạc hà sang kem rồi phớt hồng, có sao pixel và cụm chấm ở hai bên. Không kèm chữ, nhân vật hay thiết bị.

- **CapCut / Premiere:** dùng `Nen-Template-02-1080x1920.png` ở lớp dưới cùng, giữ tỉ lệ 100% và kéo dài bằng thời lượng cảnh.
- **Dựng pixel:** dùng `Nen-Template-02-360x640.png` làm nền của cảnh gốc. Phóng nguyên 3× bằng nearest-neighbor, không làm mịn.
- **Dùng lại bằng Python:** đặt `nen_template_02.py` cạnh mã dựng, cài Pillow và gọi `from nen_template_02 import background`. Tạo `BG = background()` một lần, sau đó dùng `frame = BG.copy()` cho từng khung. Dùng `background(3)` nếu ghép trực tiếp trên khung 1080 × 1920.
- `preset.json` ghi mã màu, seed và mã kiểm tra từng bản PNG theo dữ liệu RGB gốc.
