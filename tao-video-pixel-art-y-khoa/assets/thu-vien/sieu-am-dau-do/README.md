# Component siêu âm đầu dò
Tách từ lớp vẽ của bài Siêu âm đầu dò V7 theo yêu cầu của Hà. Không lấy từ ảnh người thật, máy thật hay hồ sơ bệnh nhân.
- **Đầu dò**: thân đầy đủ dùng cảnh ngoài; đầu ống thon dùng trong mặt cắt. Không đưa tay cầm vào âm đạo.
- **BCS / bao bọc**: PNG alpha cùng canvas, cùng neo với đầu dò nguyên thân. Ghép lên trên khi cần.
- **Gel**: đặt mốc sinh giọt ở vòi chai; dùng cùng tọa độ neo trong atlas 12 ô để ghép lúc chạm.
- **Màn hình**: hai trạng thái, chờ và rõ; neo ở vị trí túi thai trong ảnh mô phỏng. Không dùng làm ảnh chẩn đoán.
Đọc `danh-muc.json`. Phóng nearest; tái xuất: `python xuat-tai-san.py <thư-mục-sieu-am-dau-do-v7>` trong workspace có bộ nguồn.

**Mã chỉnh được, không cần dự án V7:** ve_thanh_phan.py. Dùng covered_tip / sleeve / distal_tube / gel_bottle / gel_motion / monitor; hoặc xuất lại 8 PNG bằng python ve_thanh_phan.py --out THU_MUC_MOI. Lệnh xuat-tai-san.py ở trên chỉ dùng khi đối chiếu lại từ project dựng ban đầu.
