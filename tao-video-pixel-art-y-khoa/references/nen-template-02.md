# Nền Template 02

Dùng khi yêu cầu “Nền Template 02” hoặc nền sáng của bài “Tại sao phải nhịn tiểu khi siêu âm thai?” V1. Đây chỉ là lớp nền, không đổi chữ, chủ thể, hiệu ứng hay nhạc.

- [Nền gốc 360 × 640](../assets/thu-vien/nen-template-02/Nen-Template-02-360x640.png) và [bản 1080 × 1920](../assets/thu-vien/nen-template-02/Nen-Template-02-1080x1920.png).
- [Hàm dựng độc lập](../assets/thu-vien/nen-template-02/nen_template_02.py), [preset](../assets/thu-vien/nen-template-02/preset.json) và [cách dùng](../assets/thu-vien/nen-template-02/README.md).

Thêm `assets/thu-vien/nen-template-02` vào đường dẫn import, dùng `from nen_template_02 import background` và tạo `BG = background()`. Ghép lớp tiền cảnh trên `BG.copy()`. Giữ cố định seed 921 và phóng nguyên 3× bằng nearest-neighbor.
