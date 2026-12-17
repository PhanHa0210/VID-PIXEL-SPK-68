# Mỏ vịt nhựa — từ bản V17

Mẫu cách điệu trung tính, không nhận là một nhãn hàng. Hai lá tròn nhựa trong, bản lề, tay cầm cố định và tay ép xoay; bóp hai tay cầm lại thì hai lá mở. `pouch` là bao màng có chữ nhỏ và rách từ góc phải xuống; tránh trình bày như một công cụ phẫu thuật, mô tả thao tác mạnh hoặc cấu hình chốt của một sản phẩm khác.

```python
from PIL import Image
from component_pixel import nhom
art = nhom('mo-vit-nhua-v17')
canvas = Image.new('RGBA', (360, 640))
points = art.instrument(canvas, (105, 290), q=.16, yaw=1.5707963268, sz=1.0, kind=0,
                        lock=.36, return_blade_mask=True)
# points['near'], ['far'], ['pin'], ['lock'], ['rear_grip'], ['fixed_grip'], ['blade_mask']
cover = Image.new('RGBA', canvas.size)
art.pouch(cover, zipq=.55, xq=0, t=1.3)
art.pouch(cover, zipq=.55, xq=0, t=1.3, front=True) # lớp mép/màng trước, có thể ghép sau dụng cụ
```

- `q` là độ mở dạng lá, theo hệ nét gốc; `lock` là tiến độ tay cầm 0–1. Khi mô phỏng cơ chế thường, dùng chúng có liên hệ; giữ độ mở rất nhỏ và nhả lại ở lần không mở, không tiến dụng cụ sâu. Hai điểm neo tay cầm dành cho FX quanh đúng bộ phận.
- `nhom('mo-vit-nhip-v17')`: `position(t)`, `state(t)`, `lock_state(t)`, `second_attempt(t)`, `lens_params(t)` dùng mốc **beat** của V17. Không dùng các thời lượng như hướng dẫn khám thật. `nhom('mo-vit-foley-v17').nhip_mo_bi_vuong(k,noise,pitch)` là đúng cụm swish–nhựa khựng–nhả trong nguồn, dùng lại với bộ hàm synth của dự án.
- [Bản mẫu và mã dựng](../../../examples/ma-dung-da-luu/mo-vit-v17/README.md). Nguồn đối chiếu [cơ chế tay bóp](https://www.accessdata.fda.gov/cdrh_docs/pdf6/K061339.pdf#page=2), [khám và xem cổ tử cung](https://www.nhs.uk/tests-and-treatments/cervical-screening/what-happens/).
