# Component gốc từ Nấm âm đạo V15

[Mã Pillow RGBA](ve_thanh_phan.py) · [PNG mẫu các trạng thái, nền trong suốt](mau-lop-trong-suot.png) · [Danh mục](danh-muc.json) · [Bản dựng V15 đã duyệt](../../../examples/ma-dung-da-luu/nam-am-dao-v15/README.md).

Lấy thuật toán hình dạng/màu và lõi vị trí từ mã gốc V15. Wrapper pha chuẩn hóa và bố cục ảnh thử mới, không phải ảnh cắt từ MP4. Độ đậm/đường cong theo lưới pixel; chỉ đổi góc cạnh/camera sau khi ghép mẫu.

~~~python
from component_pixel import nhom, gan_neo

ve = nhom("candida-v15")
sprite, neo = ve.yeast_bud_detach(0.55)  # mốc tách trong pha dựng
gan_neo(canvas, sprite, neo["mother_anchor"], (148, 355))

v, neo = ve.wall_mottled_patch(radius=7.2, seed=16)
gan_neo(canvas, v, neo["surface_anchor"], (166, 447))
v, neo = ve.free_curdy_discharge(width=9.1, height=5.9)
gan_neo(canvas, v, neo["center_anchor"], (182, 469))

edge, neo = ve.pixel_scrub_play(0.57, reveal=2)
canvas.alpha_composite(edge)
~~~

Thêm `scripts/` của skill vào `sys.path` trước khi import. `canvas` là một ảnh RGBA. Đổi `travel` có dấu để lật hướng của chồi; `surface(x)` là đường neo mép mô trong hệ tọa độ sprite. Mốc pha 0.55 là tiếp xúc tách; 0.88 là chạm nếp, không biểu thị thời gian bệnh phát triển. Các giá trị mặc định và dấu neo có trong danh mục. Không lấy mảng bám hoặc khí hư của hình dựng để tự chẩn đoán; đây chỉ là tài sản minh họa. `scale` phóng ảnh bằng nearest-neighbor và cập nhật neo. Không có chữ, nhạc, nền, hoạt động Git hoặc vận hành mạng trong mã component.

## Mặt cắt tử cung – cổ tử cung – âm đạo chính diện (V15)

- [PNG RGBA 360×640](mat-cat-tu-cung-am-dao-v15-360x640.png) · [mặt nạ lòng âm đạo](mat-na-long-am-dao-v15-360x640.png) · [mã dựng và chiếu neo](mat_cat_tu_cung_am_dao.py) · [danh mục điểm neo](mat-cat-v15.json).
- Chính xác lớp `AN` trong V15 đã duyệt: `uterus_base()` gốc **cộng** nét nối 9 px của V15 tại cổ tử cung. Không có nấm, khí hư, vệt tua, thiết bị, chữ, ánh sáng, nền hay camera. Không sửa PNG/mã gốc của gói vòng tránh thai.
- Dùng phom gốc ở đây khi tái dựng đúng V15. **Cảnh mới ngoài chuyển dạ:** dùng [biến thể CTC hẹp](../../../references/mau-mat-cat-tu-cung-am-dao-nghi.md), khóa `tu-cung-am-dao-nghi`, giữ nguyên phần còn lại. Chủ đề cần góc khác hoặc chi tiết lâm sàng khác vẫn dùng tài liệu và góc phù hợp.

~~~python
ve = nhom("tu-cung-am-dao-v15")
hinh, meta = ve.mat_cat()
cam = dict(zoom=1.55, origin=(180, 460), aim=(166, 300))
canvas.alpha_composite(ve.camera(hinh, **cam))
dich_nhan = ve.chieu_neo("co_tu_cung", **cam)
# Với lớp hoạt ảnh đặt trong lòng ống ở tọa độ world 1×:
# canvas.alpha_composite(ve.camera(ve.gioi_han_long_am_dao(lop_hieu_ung), **cam))
~~~

Neo và mặt nạ chỉ dùng để dựng hình. Với viên đặt, tampon và phần đầu dò trong mặt cắt này, giữ hình nằm trong **âm đạo, dưới cổ tử cung**. Mặt nạ là vùng lõi đã chừa lề cho các hiệu ứng trong lòng ống; không dùng để cắt các lớp bám đúng trên thành hoặc phần thiết bị đang ở ngoài. Ghép nền tĩnh → giải phẫu → lớp riêng → chữ; chỉ chiếu camera lên các lớp foreground. Xuất 3× nearest-neighbor sau khi ghép.

`tu-cung-am-dao-nghi` hiện gọi [V6 mặc định](../../../references/mau-mat-cat-tu-cung-am-dao-nghi.md). PNG mặc định, metadata, neo và mask dùng chung một bản V6. Bản nghỉ trước V6 chuyển vào [lưu trữ](luu-tru/mat-cat-nghi-20261219/README.md), không tự động gọi. Các file/video Nấm V15 lịch sử giữ nguyên.
