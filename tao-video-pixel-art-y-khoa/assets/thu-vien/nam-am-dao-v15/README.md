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
