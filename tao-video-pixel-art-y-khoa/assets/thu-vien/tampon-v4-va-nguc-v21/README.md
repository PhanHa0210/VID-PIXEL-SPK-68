# Tampon V4 và Ngực căng tức khi có thai V21
Hai bộ hình tách từ hàm vẽ của đúng bản video đã chốt. PNG giữ lưới gốc và nền trong suốt. Xem `danh-muc.json` để đặt điểm neo; phóng nearest-neighbor nếu xuất video.
- Ba trạng thái tampon cùng neo (60, 58); dây nằm trong canvas. Mặt cắt tử cung dùng lại gói Vòng tránh thai, pixels trùng nhau, đặt tampon trong âm đạo dưới cổ tử cung.
- Cận áo: (207, 330) là điểm bám gợi ý ở một bên. Không kèm khung, chữ, hiệu ứng, nền hay tư thế xoay bị loại.
- Các lớp mô ngực cùng canvas 216 × 177, neo (108, 88). Lớp mạch ghép trên `mat-cat-mo-tuyen-ong-dan.png` cho đúng pixel của `mat-cat-mo-tuyen-va-mach.png`. Bản đã ghép dùng được trực tiếp. Đây là các trạng thái minh họa, không phải tốc độ thay đổi thật.
- `duong-ve-tuyen-va-mach.json` giữ các tuyến và mạch ở tọa độ gốc cho hoạt ảnh tùy bài.
- Tái xuất trong môi trường còn hai thư mục dựng gốc: `python xuat-tai-san.py <thư-mục-VID-PX>`.

## Mã dùng trực tiếp, không cần dự án video cũ

Mở ve_thanh_phan.py hoặc gọi qua scripts/component_pixel.py với khóa tampon-nguc. Hàm tampon_sprite(absorb, scale, cord, phase) giữ nguyên hàm vẽ gốc V4. Hàm breast_base() giữ nguyên pixel nền mô V21. Hàm breast_section(gland, vascular, flow) dùng đường nét V21 và ba tham số 0–1 để dựng mức phát triển, độ nổi và điểm chạy của mạch trong cảnh mới. Đây là hàm tham số hóa, không phải bản render V21 theo từng khung. Hàm torso_reveal(lift) đặt sprite cận áo gốc; ở 0 thì khớp PNG, không phát sinh dáng áo mới.
