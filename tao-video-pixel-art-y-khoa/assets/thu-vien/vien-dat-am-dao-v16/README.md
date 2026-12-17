# Viên đặt âm đạo V16: vỉ, viên, tác động tại chỗ và tua

[Mã gọi lớp/Foley](ve_thanh_phan.py) · [bộ dựng / master](../../../examples/ma-dung-da-luu/vien-dat-am-dao-v16/README.md) · [nền tĩnh](nen-cham-tim-ttkc-derived.png) · [nguồn màu nền](nen-cham-tim-ttkc-derived.json).

Gọi trực tiếp nét và chuyển động từ mã V16, không cắt hình từ MP4. Wrapper chỉ tách lớp, gói quanh neo hoặc chỉnh pha. **Phom giải phẫu cho bài mới là Nấm âm đạo V15**, V16 chỉ làm mẫu thủ pháp.

~~~python
from component_pixel import nhom
ve = nhom("vien-dat-am-dao-v16")
vi, neo = ve.blister(0)                              # RGBA, tâm (77,77)
tia, neo_tia = ve.blister(1.64, layer="pop")          # nét POP của vỉ riêng
pose = ve.pop_held_flight(2.85, hold_seconds=.33, bpm=142)
vien, neo_vien = ve.tablet(pose["source_beat"])
doodle, neo_doodle = ve.hero_doodles(3.60)
giot_am, moc = ve.wet_action(16.65, layer="wet")
hat, moc = ve.wet_action(26.40, layer="carrier")
glyph, tua = ve.fast_forward(38.55, layer="hud")
am, thong_so = ve.foley("patch_contact")             # dry stereo float64, 48 kHz
~~~

| Hành động | Lớp và điểm kiểm |
|---|---|
| Vỉ POP | `blister(layer="foil"/"bubble"/"pop"/"all")`: mặt nhôm bật, lớp nhựa trong không vỡ. Vỉ, viên và nét sáng tách được. `tablet()` là viên nén trắng thuôn, không thương hiệu/liều. |
| POP → đứng → vút | `pop_held_flight()` giữ mặc định **0,325 giây**. Gọi viên theo `source_beat` sau khi đổi thời lượng; gán tiếng riêng tại mốc `launch`. Doodle hero không kèm card/nền. |
| Viên tan, tác động tại chỗ | `wet_action(layer="wet"/"dissolve"/"coat"/"carrier"/"reaction")` dùng canvas world 360×640; có neo viên, ba đích thành và điểm chỉ mảng dưới. Khi chuyển sang [phom V15](../nam-am-dao-v15/README.md), dùng mặt nạ của phom để giữ thuốc trong lòng âm đạo, dưới cổ tử cung; không dùng mask lòng ống để che lớp bám thành. |
| Tua và chú thích | `fast_forward(layer="plaques"/"contraction"/"hud")`: zoom lùi liền mạch, nhịp một rồi bốn và coin cuối. `hud` ở screen, không chiếu cam lại. Nhãn “Mảng nấm” ở frame **195–297** (~3,43 giây), trỏ cụm dưới tại world (163,443). |
| Foley và nền | `foley()`: `foil_pop`, `hero_swoosh`, `wet_crumble`, `glide`, `patch_contact`, `reduce_1_4`, `coin`, có mốc/cue; không BGM. `background()` tải đúng nền, `rebuild_background()` dựng lại từ hệ số màu. Nền **dẫn xuất palette TTKC V12**, không đổi BG02. |

Nhịp co cụm, chồi, tua và hiệu ứng là nhịp dựng, không quy ra giờ/ngày hoặc khẳng định hiệu quả điều trị. Chỉ chọn lại các lớp hợp cơ chế bài mới.
