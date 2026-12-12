# Dùng preset trong renderer hiện tại

## Một bảng khung cho hình và âm

[Shot list V8](../examples/sieu-am-v08/shot-list.json) là ví dụ đầy đủ. Mỗi cảnh khai báo `in` gồm khung đầu và `out` loại trừ khung cuối. Các cảnh nối tiếp nhau. `move` trỏ đến ID của preset. `hits` ghi các khung thay đổi có thể nghe hoặc thấy. `markers` nhận số khung hoặc một object có `beat` tính từ 0 và tùy chọn `offset_frames`. Đặt pha nhạc vào `music.offset_s` sau khi cắt điểm đầu BGM. `engine` lưu tùy chọn renderer và tên các mốc dùng chung.

```powershell
python -B scripts/tao-timeline.py examples/sieu-am-v08/shot-list.json timeline.json
python -B scripts/kiem-tra-ban-xuat.py ban-xuat.mp4 timeline.json proof.jpg --guides
```

Renderer Python có thể đọc timeline JSON cùng công cụ phối âm. Với bản giải thích không có nhạc, dùng mốc khung trực tiếp. Đặt các sự kiện trực tiếp vào plan sfx-tool theo `at: "260f"` hoặc xuất mốc từ timeline. Chạy `sfx-tool mix` theo quy trình âm thanh đang dùng của dự án.

## Áp dụng vào lớp ảnh Pillow

Thêm thư mục `scripts` của skill vào đường dẫn import. Mọi điểm camera dùng pixel của lưới gốc. `anchor` là điểm camera mong chủ thể xuất hiện trên lưới đầu ra gốc. Phóng thiết kế gốc 2× lúc lấy mẫu nếu cần lia mượt hơn. Ảnh ngoài vùng camera cần có lề vẽ thật hoặc nền phù hợp.

```python
from PIL import Image
from camera_motion import ArcPath, View, load_presets, sample_view, pixel_affine

presets = load_presets()
path = ArcPath([(48, 147), (31, 169), (36, 194), (63, 203), (111, 202)])
view = sample_view(presets["tracking"], progress, path=path, zoom=1.9)
picture = overscanned_layer.transform(
    (432, 768),
    Image.Transform.AFFINE,
    pixel_affine(view, anchor=(105, 166), origin=(112, 112), density=2),
    Image.Resampling.NEAREST,
)
```

- Với `push-in`, `pull-out`, `macro-zoom` và `pan`, truyền `start=View(x,y,scale)` và `end=View(...)` vào `sample_view`. Dùng `zoom` trong JSON làm điểm bắt đầu chọn tỉ lệ. Với pan, hai tỉ lệ giống nhau. Với `locked` chỉ cần `start`.
- Với `reveal`, dùng `frame_progress` và `reveal_box` để cắt ảnh xong dán đúng gốc. Với `parallax`, dùng `parallax_view(rest, active, depth)` cho từng nhóm lớp rồi lấy mẫu và ghép sau. Với `match-cut`, dùng `matched_view(world_anchor, screen_anchor, scale, camera_anchor)` để canh trước khung cắt. Nếu hai cảnh khác tỷ lệ, đối chiếu bề rộng của một mốc thật và phóng cùng tỷ lệ trên hai trục.
- Giữ chữ ở lớp sau cùng. Ghép ảnh bằng nearest-neighbor và xuất theo thông số của engine dự án. Có thể sử dụng FFmpeg cục bộ của dự án bằng `--ffmpeg <đường-dẫn>`. Việc tạo timeline và tính camera dùng thư viện chuẩn Python. Tool làm bảng khung cần Pillow và FFmpeg.

## Kiểm bản xuất

Tool kiểm tra giải mã video thật, định dạng 9:16, kích thước, fps, số khung và audio khi timeline có nhạc. Bảng khung hiện ID cảnh, số khung và giây. Dùng `--frames` để soi từng khung vào, đúng điểm chạm, kết thúc và hai bên đường cắt. `--guides` vẽ vùng xem dự kiến cho social. Tự đối chiếu hình trong bảng với mốc đích, khớp của nhân vật và thứ tự che khuất. Xem lại tốc độ thật để kiểm độ tự nhiên và điểm rơi âm thanh.
