# Gọi mã vẽ từ thư viện PIXEL

Chọn **PNG** khi cần một tư thế cố định. Chọn **hàm vẽ** khi cần đổi góc, trạng thái, độ thấm, điểm bám hoặc dựng thành hoạt ảnh. Cả hai dùng lưới gốc trước khi phóng nearest-neighbor. Không cần mở lại dự án video cũ để chạy các hàm bên dưới. Danh mục ghi nguồn, alpha và điểm neo. Nhạc, camera và thời gian nằm ở timeline, không nằm trong sprite.

## Ví dụ chạy nhanh

Từ thư mục tao-video-pixel-art-y-khoa (có Pillow, NumPy và SciPy):

~~~python
import sys
sys.path.insert(0, "scripts")
from component_pixel import nhom, gan_neo, giot_mau_v9

canvas = nhom("bg-02").background().convert("RGBA")
ve = nhom("tampon-nguc")
tampon, neo = ve.tampon_sprite(absorb=0.45, scale=1.4, phase=0.2)
gan_neo(canvas, tampon, neo["center"], (180, 445))
canvas.save("tampon-xem-thu.png")

giot, neo = giot_mau_v9(9)
assert neo["contact"]       # gán tiếng tong ở timeline của bài
nguc, neo = ve.breast_section(gland=0.8, vascular=0.6, flow=0.42)
nguc.save("mo-tuyen-va-mach-xem-thu.png")
~~~

## Mã và thông số

| Nhóm | Dùng hàm nào | Điều cần giữ đúng |
|---|---|---|
| [Tampon V4 / Ngực V21](../assets/thu-vien/tampon-v4-va-nguc-v21/ve_thanh_phan.py) | tampon_sprite(absorb=0, scale=1.4, cord=True, phase=0), breast_base(), breast_section(gland=1, vascular=0, flow=None), torso_reveal(lift=0) | Tỷ lệ thấm, tuyến và mạch chuẩn hóa 0–1; phase là thời điểm lấy tư thế dây, không phải nhịp nhạc. Tampon nằm ở âm đạo, dưới cổ tử cung. Nền mô ngực và tampon khớp pixel với PNG gốc tại các trạng thái nghiệm thu; hàm tuyến/mạch tham số hóa theo đường gốc, không thay thế bản V21 đã duyệt. Cận áo dùng lại lớp pixel gốc, không tự sinh dáng người mới. |
| [Gặp trứng V11 / Ngày có kinh V9](../assets/thu-vien/tinh-trung-gap-trung-va-ngay-kinh/xuat_lop.py) | nhom("v11-v9").split(), egg(small=False), lumen(), lining(level), flow(k), giot_mau_v9(frame) | Tách lớp tử cung từ hàm gốc, ghép lại khớp pixel. Trứng cận, lòng vòi, niêm mạc và giọt là lớp tái dựng theo bản duyệt. Mức niêm mạc 0–1; khung dòng 0–11; khung giọt 0–17, điểm chạm 9, neo (28, 62). |
| [Nền BG 02](../assets/thu-vien/nen-template-02/nen_template_02.py) | nhom("bg-02").background(scale=1) | Nền riêng; scale 1 = 360×640, scale 3 = 1080×1920 nearest. Neo (0,0). Không ghép lại nhân vật hoặc khung của video mẫu. |
| [Dụng cụ siêu âm](../assets/thu-vien/sieu-am-dau-do/ve_thanh_phan.py) | covered_tip(im, tip, angle, k), sleeve(im, tip, angle, k, progress, pulse), distal_tube(im, tip), gel_bottle(im, nozzle, squeeze), gel_motion(im, nozzle, target, progress), monitor(im, xy, w, clarity) | angle tính bằng radian. Progress bao 0–1; giọt 0–1 rơi, 1–2 lan. Dùng chung neo đầu ống cho đầu dò và lớp bao; vòi chai là nguồn giọt, neo túi thai là đích camera. Trong mặt cắt chỉ lấy distal_tube; không đưa tay cầm vào. Màn hình là ảnh mô phỏng. |
| [BG 05 · Hồng kem](../assets/thu-vien/nen-template-05/README.md) | `nhom("bg-05").background(scale=1)` | Mã vẽ lại đốm viền từ seed và nền gốc, `scale=3` cho 1080 × 1920. |
| [BG 06 · Sương ngọc](../assets/thu-vien/nen-template-06/README.md) | `nhom("bg-06").background(scale=1)` | Mã vẽ lại đốm viền từ seed và nền gốc, `scale=3` cho 1080 × 1920. |
| [BG 07 · Mật mơ](../assets/thu-vien/nen-template-07/README.md) | `nhom("bg-07").background(scale=1)` | Mã vẽ lại đốm viền từ seed và nền gốc, `scale=3` cho 1080 × 1920. |
| [BG 08 · Hồng sữa + điểm pixel](../assets/thu-vien/nen-template-08/README.md) | `nhom("bg-08").background(scale=1)` | Mã vẽ lại đốm viền từ seed và nền gốc, `scale=3` cho 1080 × 1920. |
| [BG 04 · Nắng mơ + điểm pixel](../assets/thu-vien/nen-template-04/README-NHIEU-DIEM.md) | `nhom("bg-04-nhieu-diem").background(scale=1)` | Mã vẽ lại đốm viền từ seed và nền gốc, `scale=3` cho 1080 × 1920. |

### Ghép đầu dò, bao và gel

~~~python
sa = nhom("sieu-am-dau-do")
im = sa.canvas()
tip = (77, 305)
neo = sa.covered_tip(im, tip, angle=0.25, k=1.1)
rim = sa.sleeve(im, tip, angle=0.25, k=1.1, progress=0.65, pulse=0.2)
nozzle = sa.gel_bottle(im, (140, 264), squeeze=0.35)
sa.gel_motion(im, nozzle, neo["gel"], progress=0.6)
sac = sa.monitor(im, (224, 201), w=84, clarity=0.7)
im.save("dau-do-bao-va-gel.png")
~~~

Dùng neo đầu dò để chọn điểm tracking, neo vòi và điểm gel chạm để chấm hiệu ứng, neo túi thai để gắn nhãn và tiến cam. Giữ hình và âm chung sự kiện trong timeline của bài mới.

### Xác minh khi sửa

- Hàm vẽ không tự chạy video, nhạc, Git hoặc mạng; xuất RGBA ở lưới native, không dính nền hoặc chữ.
- Đối chiếu PNG tham chiếu ở đúng tham số và phiên bản. Nếu là lớp tái dựng theo video, ghi điều đó trong danh mục; không nhận là khớp pixel với tài sản gốc.
- Thử ít nhất trạng thái đầu, giữa, cuối; rà neo khi đổi góc/scale và khi ghép lên RGBA. Chấm tiếng chạm vào đúng trạng thái, không cố định BPM trong sprite.
- Siêu âm: chạy python assets/thu-vien/sieu-am-dau-do/ve_thanh_phan.py --out THU_MUC_MOI để xuất 8 PNG gốc. Gói Tampon/Ngực có hàm vẽ nguyên bản và các tham số đã ghi rõ; ảnh chốt V21 nằm riêng.

### Nấm âm đạo V15: bốn lớp gọi riêng

`nhom("candida-v15").yeast_bud_detach(phase)`, `wall_mottled_patch(radius, seed=...)`, `free_curdy_discharge(width, height)`, `pixel_scrub_play(phase, reveal=0)`. Đầu ra RGBA và neo; lấy [ví dụ gọi, nguồn và bảng pha](../assets/thu-vien/nam-am-dao-v15/README.md). Tách mốc âm riêng ở pha tiếp xúc; pha không phải thời gian lâm sàng.

### Mặt cắt tử cung – cổ tử cung – âm đạo

Cảnh mới ngoài chuyển dạ: [`nhom("tu-cung-am-dao-nghi").mat_cat(scale=1)`](mau-mat-cat-tu-cung-am-dao-nghi.md) trả RGBA và neo lỗ trong/ngoài. Bản lưu nguyên gốc tiếp tục gọi `nhom("tu-cung-am-dao-v15").mat_cat(scale=1)`. Cùng gọi `camera` cho lớp foreground và `chieu_neo` cho đầu đường chỉ. `gioi_han_long_am_dao` cắt lớp thuốc/hạt bên trong ống nhưng không thay đổi phom. [PNG, neo, và ví dụ đầy đủ](../assets/thu-vien/nam-am-dao-v15/README.md).

### Viên đặt âm đạo V16

`nhom("vien-dat-am-dao-v16")` mở được vỉ, viên, POP–nghỉ–vút, các lớp ẩm/vụn/hạt/đáp ứng, tua và Foley dry. [API và điểm neo](../assets/thu-vien/vien-dat-am-dao-v16/README.md). Các phom chính diện `tu-cung-am-dao-nghi` và `tu-cung-am-dao-v15` vẫn tách riêng.

### Mỏ vịt nhựa và giọt máu V17

- [Mỏ vịt](../assets/thu-vien/mo-vit-nhua-v17/README.md): `mo-vit-nhua-v17` để vẽ dụng cụ/bao với điểm neo, `mo-vit-nhip-v17` cho chuyển động mẫu và `mo-vit-foley-v17` cho nhịp mở bị vướng. Ghép với mặt cắt chuẩn khi cần, không vẽ lại CTC.
- [Giọt máu](../assets/thu-vien/giot-mau-v17/README.md): `giot-mau-v17` cho tụ/rơi/chạm với palette có khối; nhịp/cam đi theo nguồn mẫu, không ràng buộc API tô giọt.

### Vết dịch / vết nấm / vệt loang

[`vet-dich-nam-loang`](../assets/thu-vien/vet-dich-nam-loang/README.md) trả sprite trong suốt và điểm neo: `dich_trang_v15`, `dich_trong_v13`, `nam_bam_v15`, `nam_vien_dat_v17`, `vet_thuoc_v17`. Chọn vệt thuốc theo lớp và pha thay vì chụp lại khung video; giữ mảng nấm bám và khí hư rời là hai chất liệu.

**Vòi trứng V20:** `nhom("voi-trung-v20")` lấy [lớp RGBA, zoom/foley và leader](../assets/thu-vien/voi-trung-v20/README.md). Giữ nền và chữ ngoài camera; phom và mốc thời gian chỉ là sơ đồ sản xuất.
