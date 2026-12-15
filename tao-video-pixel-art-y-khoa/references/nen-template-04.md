# Nền Template 04: Nắng mơ

Kem ấm, dải ô màu mơ và điểm sao ở hai mép, phần giữa thoáng để đặt hình và chữ. Đây là nền được anh Hà duyệt, không phải nền mặc định.

- Ảnh sạch [360 × 640](../assets/thu-vien/nen-template-04/Nen-Template-04-360x640.png) và [1080 × 1920](../assets/thu-vien/nen-template-04/Nen-Template-04-1080x1920.png). Đặt neo (0, 0) dưới hình, chữ và hiệu ứng.
- [Preset và SHA-256](../assets/thu-vien/nen-template-04/preset.json) · [Mã dựng](../assets/thu-vien/nen-template-04/nen_template_04.py). Cần Pillow và NumPy. Chạy `python nen_template_04.py --out <thư-mục-mới>` để xuất hai kích cỡ, phóng 3× nearest-neighbor.

### Bản nhiều điểm

[Nắng mơ + điểm pixel](../assets/thu-vien/nen-template-04/README-NHIEU-DIEM.md) là biến thể thêm, không thay BG 04 gốc. Gọi `nhom("bg-04-nhieu-diem").background()`.
