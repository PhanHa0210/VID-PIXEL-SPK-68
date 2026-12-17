# Mẫu tua nhanh PIXEL mặc định

**Khi dùng:** cảnh kể thời gian trôi thật bằng chuyển động/hình thái thay đổi. ⏩ và **TUA NHANH** là một cụm, cùng đường giữa; mặc định chữ 15px native trên nền tím đậm tí hon, không hộp lớn, đứng nguyên ở góc trên trái trong safe area. Bật suốt đoạn tua; cắt tại mốc trở về nhịp thật. Không dùng trên đoạn đứng hình; không hiển thị ngày đoán.

**Chuẩn mặc định:** gốc (54,142) trên lưới 360×640, chuyển thành (162,426) ở 1080×1920, vừa dưới mép trên khung an toàn Reels/TikTok của series. Kiểm vùng che trên bản xuất vì UI thay đổi theo app/máy. Khi có tiêu đề, giữ chỗ cho cụm HUD hoặc lần lượt xuất hiện thay vì đè chữ; không gắn HUD vào camera hay hình giải phẫu.

```python
# scripts/ phải có trong PYTHONPATH (có sẵn khi dùng component_pixel).
from component_pixel import nhom
mau = nhom('tua-nhanh-pixel')
tile, xy, info = mau.hud()                         # 1080 master sprite + vị trí
fx = mau.scrub(elapsed_beats, progress, hud_box=info['native_box'])  # 360×640 RGBA
# Ghép fx ở screen space sau camera (không lia/zoom), upscale nearest.
# Ghép tile tại xy trên bản master. Cả hai cùng bật/tắt theo timeline tua.
# Nếu chưa có hiệu ứng âm tua: stamp mau.seek_pcm() tại mau.seek_cues(start_beat).
```

- `hud(label=..., day=..., anchor=..., safe_box=..., scale=...)`: chỉ chọn `day` khi nội dung có mốc rõ và có căn cứ; mặc định không số. `anchor` là góc trên trái toàn cụm, không phải điểm neo riêng từng chữ.
- `scrub(..., strength=0.86, speed=0.56, acceleration=3.14, body=True, header=True)`: vệt xước ngang đứt nhiều cụm ở hai mép và cạnh HUD, không chớp/cắt màn; `strength=0` tắt vệt. Tùy cảnh có thể chỉnh `side_bands`, `scan_y` và `avoid_boxes` để không che chủ thể. `profile="classic"` ở cả `hud` và `scrub` tái dựng đúng style V14; mặc định `compact` là mẫu cập nhật từ V15.
- `seek_cues(..., enabled=False)` hoặc `seek_pcm(strength=0)` tắt lớp mới để tránh chồng âm. V15 *Thai ngoài tử cung* dùng mẫu compact và vệt xước rõ hơn, giữ nguyên tiếng seek/AAC của V14; không chồng lớp.
- Nét mặt và vệt riêng của [Nấm âm đạo V15](../tua-nam-v15/README.md) vẫn dùng được khi tái dựng đúng mẫu cũ.

[Xem nhanh 3 trạng thái](mau-tua-nhanh.png).

### Thử vị trí khác, không đổi mặc định

Mặc định vẫn góc trái trên. Riêng cảnh thử V16 của *Thai ngoài tử cung* gọi `mau.hud(position='bottom-left')`: cụm liền sát biên dưới-trái của vùng social, chỉ dùng khi không chạm phôi, chú thích hay thanh UI. Không đổi neo giữa chừng đang tua.
