# Thư viện tài sản dùng lại

Tra ở bước thiết kế và dựng. Bộ đầu tiên được tách từ [Vòng tránh thai hoạt động thế nào?](mau-vong-tranh-thai.md). Các hình và hoạt ảnh nằm trong [`assets/thu-vien/`](../assets/thu-vien), trên lưới pixel gốc để ghép vào cảnh mới.

## Gói vòng tránh thai

| Tài sản | Cách ghép vào cảnh mới |
|---|---|
| [Mặt cắt tử cung](../assets/thu-vien/vong-tranh-thai/tu-cung-mat-cat.png) | Lớp PNG trong suốt 360 × 640 gồm tử cung, cổ tử cung, vòi trứng và buồng trứng. Dùng cho lát cắt cùng góc và kiểm lại chi tiết giải phẫu theo đề tài. |
| [Nền xanh ngọc](../assets/thu-vien/vong-tranh-thai/nen-xanh-ngoc.png), [chất nhầy](../assets/thu-vien/vong-tranh-thai/lop-chat-nhay.png), [vòng nội tiết](../assets/thu-vien/vong-tranh-thai/lop-vong-noi-tiet.png) | Ba lớp rời dùng chung tọa độ với tử cung. Ghép nền → giải phẫu → chất nhầy → vòng. Chọn lớp theo cấu trúc cần thấy. |
| Tinh trùng [bản sáng](../assets/thu-vien/vong-tranh-thai/tinh-trung-sang.png) và [bản dịu](../assets/thu-vien/vong-tranh-thai/tinh-trung-diu.png) | Hai dải bơi lặp, mỗi bản 12 khung 32 × 40. Đầu hướng lên, neo tại (16, 8) trong từng ô. Đổi pha đuôi giữa các cá thể. Tính đường bơi và tốc độ theo cảnh mới. |
| [Pop](../assets/thu-vien/vong-tranh-thai/pop.png) và [hạt bung sáng](../assets/thu-vien/vong-tranh-thai/hat-bung-sang.png) | Dải pop 8 khung gắn tại mốc xuất hiện hoặc chạm. Dải hạt 21 khung cho một nhấn tại nguồn phát. Trong bài vòng tránh thai, hạt sáng biểu thị hormone. Đặt tên ký hiệu theo cơ chế của bài mới. |

[Danh mục JSON](../assets/thu-vien/vong-tranh-thai/danh-muc.json) ghi tọa độ neo giải phẫu, kích cỡ mỗi ô, số cột và điểm đặt hiệu ứng. Các ô trong atlas đi từ trái sang phải rồi xuống hàng. Khi cắt ô, đặt điểm neo của ô lên tọa độ vật, rồi ghép ở 1×. Phóng hình bằng nearest-neighbor.

## Dựng chuyển động từ mã nguồn

Thêm thư mục `tao-video-pixel-art-y-khoa/scripts` vào đường dẫn import. Ví dụ dưới đây ghép tử cung cơ bản, vẽ một tư thế bơi và đặt tiếng hoặc hiệu ứng vào mốc `swim_in` của timeline mới.

```python
from PIL import ImageDraw
from tai_san_vong_tranh_thai import background, sperm_arrival, uterus_plate

canvas = background().convert("RGBA")
canvas.alpha_composite(uterus_plate())
age = frame - markers["swim_in"]
if age >= 0:
    phase = age * 27 / fps
    accent = max(0, 1 - age / 7)
    sperm_arrival(ImageDraw.Draw(canvas), x, y, phase, accent)
```

Trong renderer, `frame`, `fps`, `markers`, `x`, `y` đến từ timeline và đường bơi của bài mới. Dùng `sperm()` cho các tư thế bơi ở vị trí hoặc tỷ lệ khác, `release_particles()` để hạt nở từ điểm phát đã chọn và `corner_frame()` để bám điểm cần zoom. [Mã vẽ đang dùng](../scripts/tai_san_vong_tranh_thai.py) · [Lệnh tái xuất PNG](../scripts/xuat-tai-san-vong-tranh-thai.py)

Tái xuất gói gốc bằng `python scripts/xuat-tai-san-vong-tranh-thai.py` từ thư mục skill. Dùng `--out` khi cần xuất bản thử vào chỗ riêng.

## Tài sản đã có trong bộ skill

- **Tua và cao trào trong cùng mặt cắt.** [Thai lớn lên khi vòng hết hạn V7](mau-vong-het-han-v7.md) có ví dụ camera khóa khung, nhịp tua 2–3–5 và cú lùi để theo đường máu.

- **Nhân vật.** Dùng thư viện góc nhìn, tư thế và biểu cảm khi cảnh có người. [Character Design](../../character-design-pixel-art-y-khoa/SKILL.md)
- **Chữ và màu.** Dùng preset Nunito, các vai trò bìa và chú thích, và bảng màu cùng chuẩn hình. [Preset vòng tránh thai](../assets/vong-tranh-thai-style.json) · [Mã dựng chữ](../scripts/chu_pixel.py)
- **Camera và nhịp.** Dùng các mốc xuất hiện theo cụm, hai ô cùng tỷ lệ và khoanh → đường chỉ → chữ → zoom. Đặt lại mốc hình, âm và đích máy từ hoạt động cần thấy. [Timeline mẫu](../assets/mau-vong-tranh-thai-timeline.json) · [Cách dựng theo nhịp](../../camera-shot-direction-pixel-art/references/hoat-anh-theo-nhip.md)
- **Âm thanh.** Tra nhóm âm và công thức nhịp theo hành động. [Kho pattern](../../rhythmic-sfx-pixel-art/assets/patterns.json) · [Cách phối](../../rhythmic-sfx-pixel-art/references/quy-trinh.md)

## Thêm tài sản mới

Khi một hình hay hoạt ảnh được chọn để dùng lại, lưu tệp gốc hoặc lớp PNG, mã dựng nếu có, và khung hoặc video nguồn. Ghi kích cỡ gốc, điểm neo, thứ tự lớp và số khung. Với mẫu camera hoặc âm thanh, ghi marker cùng đoạn xem đối chiếu. Đặt gói mới trong `assets/thu-vien/<ten-goi>` và thêm một dòng ở danh mục này để video sau tìm được.
