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

## Thư viện BG

Chọn theo tên nền khi được yêu cầu. Chỉ đổi lớp nền, giữ nguyên mặc định về bảng màu, chữ và các lớp khác.

- [Nền xanh ngọc](../assets/thu-vien/vong-tranh-thai/nen-xanh-ngoc.png) của gói vòng tránh thai.
- **[Nền Template 02](nen-template-02.md)** (`BG 02`, `nen-template-02`): nền xanh bạc hà → kem → hồng phớt, sao pixel và chấm hai bên từ bài “Tại sao phải nhịn tiểu khi siêu âm thai?” V1. Một khung tĩnh, neo góc trái trên (0, 0), dưới mọi lớp hình và chữ. Dùng [PNG gốc 360 × 640](../assets/thu-vien/nen-template-02/Nen-Template-02-360x640.png) hoặc [PNG 1080 × 1920](../assets/thu-vien/nen-template-02/Nen-Template-02-1080x1920.png) phóng nguyên 3×. [Preset](../assets/thu-vien/nen-template-02/preset.json) · [Mã dựng](../assets/thu-vien/nen-template-02/nen_template_02.py).
- **[Nền Template 03: Hồng sữa](nen-template-03.md)** (`BG 03`): Hồng sữa, viền bậc hồng phấn đặt ở hai góc chéo nhau, phần giữa thoáng để đặt hình và chữ. [PNG 360 × 640](../assets/thu-vien/nen-template-03/Nen-Template-03-360x640.png) · [PNG 1080 × 1920](../assets/thu-vien/nen-template-03/Nen-Template-03-1080x1920.png) · [Mã dựng](../assets/thu-vien/nen-template-03/nen_template_03.py).
- **[Nền Template 04: Nắng mơ](nen-template-04.md)** (`BG 04`): Kem ấm, dải ô màu mơ và điểm sao ở hai mép, phần giữa thoáng để đặt hình và chữ. [PNG 360 × 640](../assets/thu-vien/nen-template-04/Nen-Template-04-360x640.png) · [PNG 1080 × 1920](../assets/thu-vien/nen-template-04/Nen-Template-04-1080x1920.png) · [Mã dựng](../assets/thu-vien/nen-template-04/nen_template_04.py).

- **[BG 05 · Hồng kem](nen-template-05.md)** (`bg-05`): Gradient hồng sang kem. [PNG 360 × 640](../assets/thu-vien/nen-template-05/Nen-Template-05-360x640.png) · [PNG 1080 × 1920](../assets/thu-vien/nen-template-05/Nen-Template-05-1080x1920.png) · [Preset](../assets/thu-vien/nen-template-05/preset.json).
- **[BG 06 · Sương ngọc](nen-template-06.md)** (`bg-06`): Gradient xanh sương và xanh ngọc. [PNG 360 × 640](../assets/thu-vien/nen-template-06/Nen-Template-06-360x640.png) · [PNG 1080 × 1920](../assets/thu-vien/nen-template-06/Nen-Template-06-1080x1920.png) · [Preset](../assets/thu-vien/nen-template-06/preset.json).
- **[BG 07 · Mật mơ](nen-template-07.md)** (`bg-07`): Gradient kem vani và mật đào. [PNG 360 × 640](../assets/thu-vien/nen-template-07/Nen-Template-07-360x640.png) · [PNG 1080 × 1920](../assets/thu-vien/nen-template-07/Nen-Template-07-1080x1920.png) · [Preset](../assets/thu-vien/nen-template-07/preset.json).
- **[BG 08 · Hồng sữa + điểm pixel](nen-template-08.md)** (`bg-08`): Bản A: viền hồng sữa, nhiều điểm hơn. [PNG 360 × 640](../assets/thu-vien/nen-template-08/Nen-Template-08-360x640.png) · [PNG 1080 × 1920](../assets/thu-vien/nen-template-08/Nen-Template-08-1080x1920.png) · [Preset](../assets/thu-vien/nen-template-08/preset.json).
- **[BG 04 · Nắng mơ + điểm pixel](nen-template-04.md)** (`bg-04-nhieu-diem`): Bản C: dải ô đào, nhiều điểm hơn. [PNG 360 × 640](../assets/thu-vien/nen-template-04/Nen-Template-04-Nhieu-Diem-360x640.png) · [PNG 1080 × 1920](../assets/thu-vien/nen-template-04/Nen-Template-04-Nhieu-Diem-1080x1920.png) · [Preset](../assets/thu-vien/nen-template-04/preset-nhieu-diem.json).

## Component từ các bản Hà đã duyệt

Dùng lại từng lớp, không bê nguyên khung hoặc áp cứng nhịp của video cũ. Khi đổi góc nhìn, kiểm lại điểm neo và vị trí giải phẫu. Lớp ghi **tái dựng** là tài sản mới làm theo khung đối chiếu, không phải PNG gốc đã duyệt.

| Nhóm | Component có thể gọi lại |
|---|---|
| **Cách tinh trùng gặp trứng V11** | [Gói V11/V9](../assets/thu-vien/tinh-trung-gap-trung-va-ngay-kinh/danh-muc.json): thân tử cung/ống âm đạo, vòi trứng và buồng trứng tách riêng từ mã vẽ dùng chung; dùng lại atlas [tinh trùng sáng](../assets/thu-vien/vong-tranh-thai/tinh-trung-sang.png). Có lớp tái dựng trứng, lòng vòi cận và mặt nạ để giữ đối tượng ở trong ống. |
| **Ngày có kinh V9** | [Gói V11/V9](../assets/thu-vien/tinh-trung-gap-trung-va-ngay-kinh/danh-muc.json): lớp **tái dựng** niêm mạc dày → đang bong → mỏng, mảnh bong, atlas dòng chảy và giọt chạm. Ghép với [tử cung gốc](../assets/thu-vien/vong-tranh-thai/tu-cung-mat-cat.png), không lấy diễn biến của một ví dụ làm quy luật cho mọi người. |
| **Tampon V4** | [Sprite khô](../assets/thu-vien/tampon-v4-va-nguc-v21/tampon-kho.png), [thấm một phần](../assets/thu-vien/tampon-v4-va-nguc-v21/tampon-tham-mot-phan.png), [đã thấm](../assets/thu-vien/tampon-v4-va-nguc-v21/tampon-da-tham.png), kèm dây và neo chung. Ghép với [mặt cắt có sẵn](../assets/thu-vien/vong-tranh-thai/tu-cung-mat-cat.png); tampon ở âm đạo dưới cổ tử cung. |
| **Ngực căng tức khi có thai V21** | [Cận áo tím góc thẳng](../assets/thu-vien/tampon-v4-va-nguc-v21/can-ao-tim-goc-thang.png), [nền mô](../assets/thu-vien/tampon-v4-va-nguc-v21/mat-cat-nen-mo-nguc.png), [ống dẫn và mô tuyến](../assets/thu-vien/tampon-v4-va-nguc-v21/mat-cat-mo-tuyen-ong-dan.png), [lớp mạch](../assets/thu-vien/tampon-v4-va-nguc-v21/lop-mach-ghep-vao-mo-tuyen.png) và [bản đã ghép](../assets/thu-vien/tampon-v4-va-nguc-v21/mat-cat-mo-tuyen-va-mach.png). Không kèm nền, chữ hoặc hiệu ứng camera. |

[Danh mục Tampon V4 / Ngực V21](../assets/thu-vien/tampon-v4-va-nguc-v21/danh-muc.json) có neo và bounding box. [Mã tái xuất từ cảnh gốc](../assets/thu-vien/tampon-v4-va-nguc-v21/xuat-tai-san.py) cần checkout local có hai dự án dựng tương ứng. [Đường tuyến và mạch](../assets/thu-vien/tampon-v4-va-nguc-v21/duong-ve-tuyen-va-mach.json) dùng tọa độ gốc 216 × 177. Giữ nguyên canvas của lớp mạch để khớp lớp mô tuyến.

### Gói dụng cụ siêu âm đầu dò

Bổ sung riêng theo yêu cầu của Hà từ phần hình của V7, không gắn nhãn duyệt cho toàn bộ video. [Danh mục neo và kích thước](../assets/thu-vien/sieu-am-dau-do/danh-muc.json) · [Hướng dẫn](../assets/thu-vien/sieu-am-dau-do/README.md).

- **Đầu dò / BCS:** [nguyên thân](../assets/thu-vien/sieu-am-dau-do/dau-do-nguyen-than.png), [đầu ống mặt cắt](../assets/thu-vien/sieu-am-dau-do/dau-ong-do-mat-cat.png) và [lớp bao trong](../assets/thu-vien/sieu-am-dau-do/bcs-lop-bao-trong.png). Bao khớp neo với nguyên thân. Chỉ phần đầu ống vào âm đạo, tay cầm ở ngoài.
- **Gel:** [chai có vòi](../assets/thu-vien/sieu-am-dau-do/chai-gel-nghieng.png), [giọt rời](../assets/thu-vien/sieu-am-dau-do/giot-gel.png) và [atlas rơi → chạm](../assets/thu-vien/sieu-am-dau-do/giot-gel-cham-atlas.png). Lấy neo vòi cho giọt đầu; tiết tấu linh hoạt theo bài.
- **Màn hình siêu âm:** [chờ](../assets/thu-vien/sieu-am-dau-do/man-hinh-sieu-am-cho.png) và [thấy ảnh](../assets/thu-vien/sieu-am-dau-do/man-hinh-sieu-am.png), cùng neo túi thai để track. Là đồ họa mô phỏng, không phải ảnh chẩn đoán.

- **Giọt máu V9** (Ngày có kinh): [giọt đang rơi](../assets/thu-vien/tinh-trung-gap-trung-va-ngay-kinh/v9-giot-mau-dang-roi.png), [giọt vừa chạm](../assets/thu-vien/tinh-trung-gap-trung-va-ngay-kinh/v9-giot-mau-khi-cham.png), [atlas rơi → chạm](../assets/thu-vien/tinh-trung-gap-trung-va-ngay-kinh/v9-giot-cham.png). Hai PNG rời trích đúng ô 6 và 9 của lớp **tái dựng** theo mẫu. Giữ canvas 56×80, neo điểm chạm (28,62); ô 9 là mốc ghép tiếng «tong». Dùng hoạt ảnh atlas cho cảnh có chuyển động, hai PNG rời cho bố cục hoặc khung tĩnh.

## Mã vẽ dùng lại

Tra [mã gọi component, điểm neo và ví dụ ghép lớp](ma-ve-component.md) trước khi dựng sprite đã có. Điểm vào chung là [component_pixel.py](../scripts/component_pixel.py). Không mở lại toàn bộ dự án cũ nếu chỉ cần chỉnh một trạng thái hoặc xuất một lớp mới. PNG cố định và mã tham số có thể cùng tồn tại; giữ rõ lớp gốc, mã vẽ tham số hóa và lớp tái dựng theo bản duyệt.

Xem thêm [mã dựng và âm thanh đã tối ưu](ma-dung-va-am-thanh-da-toi-uu.md) khi cần giữ lại nhịp cam, timeline, hiệu ứng tiếng hoặc bố cục chữ của một cảnh.

### Mã bài đã duyệt: Rút ra ngoài / Sao vẫn có thai? V13

[Mở thư mục mẫu và hướng dẫn](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/README.md) · [Mã gốc](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/render.py) · [Timeline](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/timeline.json) · [Bản phối duyệt](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/am-thanh-duyet.m4a). Giữ Nền Template 02 và lớp pixel trừu tượng; tra `shield`, `wall_plate`, `liquid`, `swimmer` theo chuyển động cần dùng. Không nhầm với Ngày rụng trứng V13.

- **Video mẫu V13:** [Rút ra ngoài / Sao vẫn có thai? · MP4 1080p](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/VID-PX-Rut-Ra-Ngoai-Sao-Van-Co-Thai-V13-1080p.mp4) đã đối chiếu đúng bản duyệt. [Cách lấy nhạc và tiếng cho bài kế](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/README.md#tham-chiếu-cho-video-tiếp-theo).
- **Bài học beta-hCG V9:** [chữ, nền, camera và nhạc nền đã tối ưu](mau-xet-nghiem-mau-beta-hcg-v9.md).

### Nấm âm đạo V15 đã duyệt

[Component chia lớp và điểm neo](../assets/thu-vien/nam-am-dao-v15/README.md) · [Danh mục](../assets/thu-vien/nam-am-dao-v15/danh-muc.json) · [Mã dựng, MP4 và proof](../examples/ma-dung-da-luu/nam-am-dao-v15/README.md). Gọi `nhom("candida-v15")` để vẽ cổ chồi tách–bật–đáp, fleck bám thành, cụm trắng rời và Play/vệt tua. Không ghép mảng bám và khí hư thành một sprite.

### Phom tử cung – cổ tử cung – âm đạo chính diện

**Cho cảnh mới ngoài chuyển dạ:** [Bản CTC hẹp](mau-mat-cat-tu-cung-am-dao-nghi.md), khóa `tu-cung-am-dao-nghi`. Khe thông hẹp tại hai lỗ, mặt nạ âm đạo giữ nguyên. Bản chính xác V15 bên dưới dành cho phát lại mẫu đã lưu.

[PNG gốc 360×640](../assets/thu-vien/nam-am-dao-v15/mat-cat-tu-cung-am-dao-v15-360x640.png) · [neo và mặt nạ](../assets/thu-vien/nam-am-dao-v15/mat-cat-v15.json) · [cách gọi](../assets/thu-vien/nam-am-dao-v15/README.md). Tái dùng đúng lớp giải phẫu gốc của Nấm âm đạo V15, gồm phần nối cổ tử cung của V15; bỏ mọi mảng nấm và đồ họa bài cũ. Khi tái dựng Nấm âm đạo V15, dùng bản gốc ở đây. Nấm, thuốc, máu và thiết bị đi trên lớp riêng tùy cơ chế.

### Viên đặt âm đạo V16: vỉ/viên, lớp phản ứng và Foley

[API, neo và ví dụ](../assets/thu-vien/vien-dat-am-dao-v16/README.md) · [master/mã/âm thanh](../examples/ma-dung-da-luu/vien-dat-am-dao-v16/README.md). Nhóm `vien-dat-am-dao-v16` có vỉ, viên, lớp ẩm/vụn/hạt/đáp ứng, tua 1–4, Foley khô và nền chàm tím dẫn xuất. Không thay BG02. Với cảnh mới ngoài chuyển dạ, dùng `tu-cung-am-dao-nghi` riêng; không lấy phom cũ trong master kỹ thuật V16.

**Bàn giao V17:** Bản Viên đặt hiện tại đã chuyển toàn bộ mặt cắt sang đúng phom chính diện Nấm âm đạo V15 và giữ lớp thuốc ở dưới cổ tử cung. V16 lưu để tái dùng vỉ, viên, chuyển động và âm thanh; không lấy phom cũ từ V16 và không cần sao chép lại bộ mã đó cho V17.

### Các mẫu V17 bổ sung

- **Mỏ vịt / Khám phụ khoa thế nào?**: [MP4 + mã và nhịp](../examples/ma-dung-da-luu/mo-vit-v17/README.md), [nhựa hai lá–bản lề–tay bóp, bao rách và Foley](../assets/thu-vien/mo-vit-nhua-v17/README.md). Tiếp xúc thật → thử mở nhẹ rồi dừng → thả lỏng rồi mới mở; giới hạn lớp vận động ở thành âm đạo. Chữ chỉ vùng nằm ngoài mặt cắt cả khi zoom.
- **Máu báo thai / Từ đâu ra?**: [MP4 + mã và nhịp 3 POP/3 TONG](../examples/ma-dung-da-luu/mau-bao-thai-v17/README.md), [lớp giọt đỏ tương phản](../assets/thu-vien/giot-mau-v17/README.md). Không dùng thay atlas giọt máu kinh V9; không đồng nhất chảy máu đầu thai kỳ với phôi làm tổ.
- **Viên đặt âm đạo V17**: [MP4 và mã đúng phom Nấm V15](../examples/ma-dung-da-luu/vien-dat-am-dao-v17/README.md), dùng lại timeline, stem và bộ vỉ/viên/tan/tua từ V16; nội dung và lớp nền không thay.

### Vết dịch, mảng nấm và vệt thuốc tan

[Mở bảng nét và 10 PNG alpha](../assets/thu-vien/vet-dich-nam-loang/README.md) · [Bảng xem nhanh](../assets/thu-vien/vet-dich-nam-loang/bang-net-mau.png). Tách trực tiếp từ Nấm âm đạo V15 (dịch trắng vón/mảng bám), Rút ra ngoài V13 (dịch trong) và Viên đặt V17 (mảng trước/sau và năm pha ẩm–rã–loang). Dùng `nhom('vet-dich-nam-loang')` để lấy ảnh, điểm neo và beat; giữ nguyên các nhóm vẽ riêng trước đó.

### Tua kiểu Nấm âm đạo V15

[Lớp Play và vệt hai mép dùng lại](../assets/thu-vien/tua-nam-v15/README.md), gọi `nhom('tua-nam-v15')`. Nét glyph/vệt đúng V15, có neo ghép chữ ngày tùy bài và không dùng thẻ/scan giữa chủ thể làm mặc định.

### Mẫu tua nhanh mặc định

[HUD ⏩ / TUA NHANH, vệt quét và tiếng seek tùy chọn](../assets/thu-vien/tua-nhanh-pixel/README.md), gọi `nhom('tua-nhanh-pixel')`. Dùng cùng một cụm cố định góc trên trái trong vùng social cho cảnh tua có diễn biến thực; nhịp hình/tiếng chỉnh riêng. Giữ mẫu Nấm V15 để tái dựng nguyên bản.

### Vòi trứng V20 đã duyệt
[Lớp có API và bảng nét](../assets/thu-vien/voi-trung-v20/README.md), khóa `nhom('voi-trung-v20')`: hai thành vòi, lông chuyển, viền viêm, thành căng mỏng, khe rách hai mép, tia và vệt rỉ tách lớp; camera giữ neo, cụm 3 soạt dry và đường chỉ ngoài hình. [Mẫu V20](mau-thai-ngoai-tu-cung-v20.md) lưu riêng, không đổi V05, mẫu giọt V17 hoặc vị trí trên-trái của mẫu tua chung.

### Thư viện âm tách lớp
[Nhạc nền](../assets/thu-vien/nhac-nen/README.md) · [Sound effect đã dùng](../assets/thu-vien/sound-effect/README.md) · [Luồng chỉnh/mux mà không dựng hình](luong-am-thanh-vid-px.md).

## Cập nhật đã duyệt 18–21/12

- [Năm mẫu 18/12](../assets/thu-vien/mau-da-duyet-18-12/VID-PX-5-mau-18-12.md) kèm SVG và WAV rời.
- [Mặt cắt nghỉ](mau-mat-cat-tu-cung-am-dao-nghi.md) mặc định: bỏ bóng xanh, sửa mép phải; bản V15 nguyên gốc giữ nguyên.
- [Mosaic V12 bo tròn](../assets/thu-vien/mosaic-v12/README.md), lớp che trừu tượng đã chốt 21/12, không phải mẫu giải phẫu.

### Mã bài đã duyệt: Tinh trùng sống được bao lâu? V8

[Mở archive dựng V8](../examples/ma-dung-da-luu/tinh-trung-song-v8/README.md) · [Mã vẽ](../examples/ma-dung-da-luu/tinh-trung-song-v8/render.py) · [Timeline và cue](../examples/ma-dung-da-luu/tinh-trung-song-v8/timeline.json) · [Dependency SHA](../examples/ma-dung-da-luu/tinh-trung-song-v8/dependencies.json). Tái dùng **phom nghỉ V6 và sprite động V13** của bài, không ghi đè phom/TT mặc định; bản lưu giữ renderer V13 chính xác. Tham khảo hai nhịp nhóm TT đã trong lòng âm đạo, một cú khóa–zoom liên tục, theo từng ID qua CTC. Tách nhãn vị trí, HUD ngày và kết quả; giảm di động lệch nhịp, camera cuối tiến thêm nấc không trả. Dùng nhịp theo hành động riêng; không biến số nhóm, số ngày hay phần trăm phối âm của bài thành quy tắc sinh học/mặc định mọi clip. V8 chỉ minh họa nhiều TT giảm di động sau vài giờ trong âm đạo, có thể sống 3–5 ngày tại đường sinh dục sâu hơn khi điều kiện thuận lợi; không xác định mốc tránh thai.

## Bài mẫu đau bụng kinh V4 (đã duyệt)

[Code thực, công thức co và mã khôi phục](../examples/ma-dung-da-luu/dau-bung-kinh-v4/README.md). Tái dùng đúng V6 TC–CTC–ÂĐ, mask lòng thông, V9 niêm mạc/mảnh/dòng chảy tái dựng, BG03; [manifest SHA](../examples/ma-dung-da-luu/dau-bung-kinh-v4/dependencies.json). Code mô co bảo toàn hai vòi và buồng trứng, tạo xung dịch kinh theo co bên trong lòng; mạch nuôi cơ là lớp riêng có tế bào chuyển động, hẹp và hồi phục (không tắc hay tổn thương). Cam 3 nhịp mở và rung ngắn theo hit, nhãn leader bám đúng mạch f282–329; không đưa hiệu ứng co của bài này vào mẫu giải phẫu nghỉ mặc định. Tách caption, HUD ngày và lời chốt. Tỷ lệ co, lượng vẽ, nhịp và số ngày là minh họa có kiểm chứng y khoa, không phải số đo sinh lý.

## Ví dụ đã duyệt 26/12 — ngón tay bé V11
Tra [source V11](../examples/ma-dung-da-luu/ngon-tay-be-v11/README.md) nếu cần kỹ thuật ngưng tụ/thoái triển mô có mask thật, tay/chi chuyển động nhỏ và neo gốc, HUD scratch density với alpha protection. Đây là mã của bài đã chốt, không nâng phôi/mầm tay hoặc biến thể HUD làm mặc định. Kiểm [asset-first](asset-first-preflight.md) trước bất kỳ component mới.
