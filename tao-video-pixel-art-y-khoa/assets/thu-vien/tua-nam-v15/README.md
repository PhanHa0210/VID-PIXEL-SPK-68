# Tua kiểu Nấm âm đạo V15

Mẫu gốc: [Nấm âm đạo V15](../../../examples/ma-dung-da-luu/nam-am-dao-v15/README.md), tam giác Play pixel trần và vệt tua hai mép chuyển có hướng. Mặc định không thẻ, không thanh chạy, không nhấp nháy giữa hình. Nhóm `tua-nam-v15` gọi lại `candida-v15.pixel_scrub_play` (không sao chép nét hoặc video).

```python
from component_pixel import nhom
tua = nhom('tua-nam-v15')
pixels, meta = tua.layer(.40, variant=1, anchor=(58,115), day=2)
art.alpha_composite(pixels)
# Chữ tùy chọn, ghép bằng font trên master:
# meta["caption"], meta["day_text_anchor"] (neo trái)
```

- `phase=0..1` điều khiển từng cụm vệt; `variant=0..2` chọn cụm ve từ mẫu. Gọi `play()` để giữ glyph tĩnh khi chưa tua, `scrub()` nếu chỉ cần vệt. `phase=None` không vệt. Có `contrast=True` để thêm viền sáng mỏng nếu đặt Play trên mô tối; mặc định nét thô đúng bản gốc.
- Chỉ hiện số ngày khi có một trục thời gian thực sự cần nhắc (phân biệt mốc quan hệ và rụng trứng). Ghép chữ bằng lớp subtitle ở kích thước master; Play không mang thẻ/glyph điều hướng giả. Không đặt ngày sinh học cố định nếu nguồn không có.
- Đây là lớp tái dùng: dùng cue âm quét khi phần hiện tượng thực sự được tua; không tăng tốc mọi nút trong video, không nhấp nháy trên chủ thể hoặc đường chỉ.
