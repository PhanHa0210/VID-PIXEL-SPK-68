# Mặt cắt chính diện · cổ tử cung hẹp

**Mặc định cho cảnh mới ngoài chuyển dạ:** dùng lớp RGBA 360×640 `tu-cung-am-dao-nghi`. Đây là **biến thể** từ lớp nguyên gốc Nấm âm đạo V15, không phải bản dựng thay thế V15. Giữ nguyên [PNG V15](../assets/thu-vien/nam-am-dao-v15/mat-cat-tu-cung-am-dao-v15-360x640.png), mã gốc, video lưu và API `nhom("tu-cung-am-dao-v15")` để tái dựng đúng hình cũ.

- [PNG mới](../assets/thu-vien/nam-am-dao-v15/mat-cat-tu-cung-am-dao-nghi-360x640.png) · [neo và SHA](../assets/thu-vien/nam-am-dao-v15/mat-cat-nghi.json) · [mã vẽ chỉnh CTC](../assets/thu-vien/nam-am-dao-v15/mat_cat_tu_cung_am_dao_nghi.py).
- Ngoài chỉnh vùng nhỏ quanh ống cổ tử cung, bản 19/12 bỏ bóng xanh trang trí và cân mép phải vùng nối; giữ màu/lưới, lòng ống, mask và neo. Ống thắt ở lỗ trong và lỗ ngoài; vẫn có khe thông sang lòng âm đạo, **không bít kín**. Lỗ ngoài có thể nhỏ/tròn hoặc có dạng khe, thay đổi theo từng người và tiền sử sinh; độ rộng pixel không chuyển đổi sang thông số cơ thể. Không dùng lớp này để minh họa giãn cổ tử cung, chuyển dạ, góc cắt dọc hoặc mô bệnh học.
- Dùng các neo `lo_trong_co_tu_cung`, `ong_co_tu_cung`, `lo_ngoai_co_tu_cung` cho chú thích có đường chỉ. Hai neo đầu mới; neo lỗ ngoài được đặt đúng mép tiếp giáp âm đạo; các neo của tử cung, âm đạo và phần còn lại giữ nguyên.
- [Mặt nạ lòng âm đạo](../assets/thu-vien/nam-am-dao-v15/mat-na-long-am-dao-v15-360x640.png) không thay đổi và không bao gồm ống CTC. Dùng lớp riêng cho máu, thuốc hoặc dụng cụ. Viên đặt/tampon và đầu ống của đầu dò âm đạo nằm ở dưới CTC, không đưa xuyên lên tử cung bằng phom này.

~~~python
from component_pixel import nhom

ve = nhom("tu-cung-am-dao-nghi")
hinh, meta = ve.mat_cat()  # tài sản 1×, chưa áp camera
cam = dict(zoom=1.65, origin=(180, 406), aim=(162, 315))
canvas.alpha_composite(ve.camera(hinh, **cam))
dau_duong_chi = ve.chieu_neo("lo_ngoai_co_tu_cung", **cam)
# Neo chữ thuộc lớp màn hình; nếu cần đặt hạt trong lòng âm đạo:
# canvas.alpha_composite(ve.camera(ve.gioi_han_long_am_dao(lop_hat), **cam))
~~~

[Giải phẫu cổ tử cung, lỗ trong/lỗ ngoài – NCI](https://www.cancer.gov/publications/dictionaries/cancer-terms/def/endocervical-canal) · [Biến thiên dáng lỗ ngoài – IARC](https://screening.iarc.fr/atlasHPVindex6.php). Không sửa nội dung y khoa của các video lưu.
