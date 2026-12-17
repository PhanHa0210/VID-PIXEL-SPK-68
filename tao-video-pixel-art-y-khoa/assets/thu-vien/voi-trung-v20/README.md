# Vòi trứng, chạm và đổi áp lực · V20

[Bảng lớp 360 px](mau-lop-voi-trung.png) · [MP4 duyệt, khung, timeline và mix](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/README.md). Bộ này tách trực tiếp hàm vẽ của V20 đã duyệt; phôi, nền, nhãn, nhạc và âm trộn không được nhúng vào các lớp mô. Khung/cỡ/vị trí mô là sơ đồ, không phải số đo lâm sàng.

```python
from component_pixel import nhom  # thêm scripts/ của skill vào PYTHONPATH
v = nhom('voi-trung-v20')
p = v.PAPER_PRESET
z = 1.063 + v.do_tien(frame, p['frames'], p['gains'])
world_to_screen, inverse_affine = v.neo_camera(neo_tren_mo, (166, 317), z)
fiber_mono, preroll_s = v.soat_giay(2)
layers, anchors = v.lop_voi('tach_vo', .44)
for layer in layers.values():
    canvas.alpha_composite(layer)
# Leader line: target in rendered native coordinates, text outline box separately placed.
v.duong_chi(canvas, anchors['khe_ben_ngoai'], bbox_chu_native)
```

- **Lens**: `do_tien` nhận khung, tăng cỡ và tốc độ vào; mỗi nấc giữ, không trả về giữa cụm. Bám cùng điểm thực tại nơi chạm; đặt chữ và BG ở lớp screen-space. Khi dùng mẫu mức zoom, kiểm lại phần hành động, điểm chạm và chữ tại cỡ thu nhỏ dưới UI.
- **Tiếng soạt**: 3 motif sợi giấy/tactile đúng nguồn, mặc định 48 kHz, mono dry, trả thêm phần chạy đà 22 ms trước điểm nhấn. Bản duyệt còn có tiếng trụ/short grain khác, xem `audio.py`; giữ nhịp và phối theo hành động mới.
- **Mô và máu**: chọn `khoe`, `vien_viem`, `cang_mong`, `tach_vo`, `ri_tu_khe` rồi tiến độ 0–1. Trả 3 lớp RGBA **360 × 640 đã lấy góc máy mẫu**, chồng đúng thứ tự: rỉ bên ngoài → tia → hai thành và khe. `anchors` có viền trên/dưới vùng ảnh hưởng và điểm mở; neo khe chỉ có sau rách. Có thể làm lại góc máy bằng cách sửa tham số hoặc hàm vẽ trong mã dựng nguồn. Lớp không ép phải ghép đầy khung, không vẽ lông chuyển như một vật chặn. Tia và rỉ đều từ cùng khe ra phía ngoài; không dùng nguyên trạng thái này cho bài không có biến chứng.
- **Chữ/tua**: đặt hộp chữ đen viền trắng tách mô, dùng `duong_chi` với bbox gồm luôn nét viền. Có thể dùng HUD từ `nhom('tua-nhanh-pixel').hud(position='bottom-left')` nếu trên trái chen vào chủ thể/title; mẫu mặc định vẫn trên trái. Không nhân đôi vệt và tiếng tua.

Kiểm qua entrypoint: `python -B assets/thu-vien/voi-trung-v20/kiem_tra.py /tmp/mau-voi.png`. Xem [bài học duyệt V20](../../../references/mau-thai-ngoai-tu-cung-v20.md) để quyết định có nên dùng lớp này không.
