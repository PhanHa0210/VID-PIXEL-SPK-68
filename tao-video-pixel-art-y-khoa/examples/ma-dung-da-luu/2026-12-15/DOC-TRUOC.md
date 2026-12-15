# Chọn mẫu PIXEL · 2026-12-15

Bản Git lưu mẫu và mã dùng lại đã chọn, không chứa bản nháp, snapshot toàn bộ kho hoặc đầu ra trung gian. Các mẫu khác đã có trong repo vẫn để nguyên.

| Mẫu | Video | Mã / timeline |
|---|---|---|
| Tampon V4 | [MP4](tampon-v4/VID-PX-Tampon-V4-1080p.mp4) | [Mã](tampon-v4/render.py) · [Timeline](tampon-v4/timeline-v4.json) · [Kiểm bản](tampon-v4/QA.md) |
| Căng tức ngực V21 | [MP4](../../../assets/mau-nguc-cang-tuc-khi-co-thai-v21.mp4) | [Mã](nguc-cang-khi-co-thai-art-test/full_v21.py) · [Timeline](../../../assets/mau-nguc-cang-tuc-khi-co-thai-v21-timeline.json) |
| Siêu âm đầu dò V9 | [MP4](sieu-am-dau-do-v9/VID-PX-Sieu-Am-Dau-Do-V9-1080p.mp4) | [Mã](sieu-am-dau-do-v9/render.py) · [Timeline](sieu-am-dau-do-v9/timeline.json) |
| Ngày rụng trứng V13 | [MP4](ngay-rung-trung-vi-sao-v13/VID-PX-Ngay-Rung-Trung-Vi-Sao-V13-1080p.mp4) | [Mã tham chiếu âm lướt](ngay-rung-trung-vi-sao-v13/mix-glide.py) · [Kiểm nhịp](ngay-rung-trung-vi-sao-v13/glide-audit.json) |
| Xét nghiệm máu beta-hCG V9 | [MP4](xet-nghiem-mau-biet-co-thai-v9/VID-PX-Xet-Nghiem-Mau-Biet-Co-Thai-V9-1080p.mp4) | [Mã hình kế thừa](xet-nghiem-mau-biet-co-thai-v9/render-visual.py) · [Mã phối](xet-nghiem-mau-biet-co-thai-v9/mix.py) · [Timeline](xet-nghiem-mau-biet-co-thai-v9/timeline.json) |
| Rút ra ngoài V13 | [Bản lưu độc lập](../rut-ra-ngoai-v13/README.md) | Kèm kiểm hash, stem lossless và AAC |
| Nấm âm đạo V15 | [Bản lưu độc lập](../nam-am-dao-v15/README.md) | Kèm kiểm hash, bảng khung, AAC và dùng chung bốn stem từ Rút ra ngoài V13 |

[Bản phối đã chốt của các mẫu trước](am-thanh-final). Các tham chiếu V21 và đầu dò đổi đầu vào audio từ MP4 tiền nhiệm sang M4A chốt để không phải giữ bản nháp. Trong mẫu beta-hCG, V9 dùng đúng hình V8, nên mã phối thử đọc hình từ MP4 V9 và xuất file khác. Hai stem thực dùng được lưu lossless. Mã hình V8 và code nhịp đề tài cũ là tư liệu đối chiếu; không cam kết tái xuất mọi phiên bản thử.
