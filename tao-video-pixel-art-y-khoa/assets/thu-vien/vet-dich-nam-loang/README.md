# Vết dịch, mảng nấm và vệt thuốc tan

[Bảng soi nét](bang-net-mau.png) · [Danh mục, tọa độ và SHA từng PNG](danh-muc.json) · [Mã vẽ lại](ve_thanh_phan.py). **10 PNG tách riêng RGBA ở lưới gốc**, không dính nền, mô, chữ hay máy quay, không lấy bằng cách cắt từ video. Bảng dùng cẩm chỉ để dễ soi điểm sáng.

| Nhóm | PNG / nguồn nét gốc |
|---|---|
| Khí hư trắng vón, cụm rời | [Dịch trắng](dich-trang-nam-v15.png), đúng lớp `free_curd` ở [Nấm âm đạo V15](../../../examples/ma-dung-da-luu/nam-am-dao-v15/README.md), trắng lạnh có bóng tím nhạt. |
| Dịch trong, màng mỏng | [Vết dịch trong](dich-trong-rut-ra-v13.png), nguyên lớp `lamp` từ [Rút ra ngoài V13](../../../examples/ma-dung-da-luu/rut-ra-ngoai-v13/README.md), viền mint sáng hơn phần tint. |
| Nấm trên vách | [Mảng V15](nam-bam-thanh-v15.png), ngà ấm/gồ và không phải dịch. [Trước giảm](nam-vien-dat-truoc-v17.png) / [sau giảm](nam-vien-dat-sau-v17.png) của [Viên đặt V17](../../../examples/ma-dung-da-luu/vien-dat-am-dao-v17/README.md), đúng nét và vị trí trước camera, còn vết nhỏ sau khi giảm. |
| Thuốc tan tại chỗ | [Ẩm chạm](vien-dat-am-cham-v17.png) → [vụn rã mép](vien-dat-vun-tan-v17.png) → [loang sát chỗ tan](vien-dat-loang-khoi-diem-v17.png) → [lan dọc vách](vien-dat-loang-lan-v17.png) → [hạt tới mảng](vien-dat-loang-toi-mang-v17.png). Tách từ `moisture/dissolve/local_film/visible_carrier`, có đúng mặt nạ lòng âm đạo của mẫu. |

## Đặt lớp vào cảnh mới

```python
from component_pixel import nhom, gan_neo
M = nhom("vet-dich-nam-loang")
dich, d = M.dich_trang_v15(scale=1, opacity=1)
nam, n = M.nam_bam_v15()
phu, p = M.vet_thuoc_v17("loang-lan", parts=("film", "hat"), scale=1)
gan_neo(canvas_rgba, phu, p["anchor"], (182, 464))
```

- API trả *(ảnh RGBA, metadata)*. Mặc định crop 92×119, gốc thế giới (134,405); `anchor` đã bù crop và scale cho từng lớp. Đổi crop nếu có vùng khác, chỉ scale nguyên với nearest. Với ảnh có mô/tông khác, dùng mẫu gốc để lấy nét/viền, giảm `opacity` nếu cần, so trên nền sáng và tối; không gộp ba vật liệu thành một mảng. Muốn đổi hẳn hình dáng từng cụm, dùng API `candida-v15` sẵn có cho phép chỉnh kích thước/seed; với bài dùng phom khác, dựng các đường lan mới và clip theo mask cảnh đó, không bê nguyên tọa độ V17. Dùng lớp bán trong của Rút ra ngoài độc lập hoặc blend theo cách `paste(...,layer)` của nguồn nếu cần khớp hiệu ứng nguồn.
- `vet_thuoc_v17` có thể chỉnh `beat`, `parts` giữa `am`, `vun`, `film`, `hat`, giữ thứ tự hợp lý: vụn phát sinh từ mép viên, lớp loang ở dưới mảng nấm, hạt đi trong vùng có thể thấy. Đây là tham chiếu **thẩm mỹ/diễn tiến hình** chứ không phải tốc độ hay thời gian thật. Không dùng nét/vị trí/màu làm tiêu chí chẩn đoán.
- Không lưu trùng phom TC/AD, BG, vỉ thuốc hay toàn cảnh. Thư mục cũ `nam-am-dao-v15` vẫn giữ các lệnh vẽ từng cụm nấm/khí hư; `vien-dat-am-dao-v16` vẫn giữ thuốc riêng, vỉ và Foley. Kho mới tạo điểm vào nhanh cho lớp dịch/vết bám/vệt thuốc đã yêu cầu.

Kiểm từ thư mục skill: `python -B assets/thu-vien/vet-dich-nam-loang/xuat_kiem_lop.py`. Script đối chiếu pixel của lớp alpha với mã nguồn rồi kiểm cả 10 PNG/manifest; chỉ ghi ảnh thiếu nếu có `--write`.
