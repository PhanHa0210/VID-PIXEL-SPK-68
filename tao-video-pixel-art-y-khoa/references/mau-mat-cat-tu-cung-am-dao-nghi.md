# Mặt cắt chính diện · cổ tử cung hẹp

**Mặc định cho cảnh mới ngoài chuyển dạ:** V6 đã duyệt, khóa `tu-cung-am-dao-nghi`. Đây là lớp chính diện 360×640 giữ dáng V3 của bài Bao cao su mắc lại, thu nhẹ lỗ ngoài CTC, thêm gờ ngang **trên thành âm đạo**. Lỗ vẫn thông; độ rộng pixel không biểu thị kích thước cơ thể. Không dùng cho giãn CTC, chuyển dạ hoặc góc cắt khác. Không bóng xanh trang trí.

- [PNG V6 trên đường dẫn ổn định](../assets/thu-vien/nam-am-dao-v15/mat-cat-tu-cung-am-dao-nghi-360x640.png) · [lớp/mask/neo và SHA](../assets/thu-vien/nam-am-dao-v15/mat-cat-nghi.json) · [proof V3–V6](../assets/thu-vien/nam-am-dao-v15/mat-cat-nghi-v6/doi-chieu-v3-v6.png) · [mã nguồn dựng V6](../assets/thu-vien/nam-am-dao-v15/mat-cat-nghi-v6/nguon-editable-v6.zip).
- Giữ đúng [Nấm V15 gốc](../assets/thu-vien/nam-am-dao-v15/mat-cat-tu-cung-am-dao-v15-360x640.png) và khóa riêng `tu-cung-am-dao-v15` để tái dựng. [Bản nghỉ 19/12](../assets/thu-vien/nam-am-dao-v15/luu-tru/mat-cat-nghi-20261219/README.md) chỉ là bản lưu, không được registry gọi.
- Lớp mô, lòng, nếp tách riêng. Mặc định `scope="am_dao"` không gồm kênh CTC: dùng cho bao, viên đặt, tampon, đầu dò. Chỉ khi đúng cơ chế (ví dụ tinh trùng) mới dùng `scope="thong_ctc_ad"`. Không tăng độ rộng lỗ để vừa biểu tượng: dùng cùng neo và camera, rồi đổi cỡ ký hiệu hoặc góc nhìn. Đặt chữ/leader sau camera.

~~~python
from component_pixel import nhom

ve = nhom("tu-cung-am-dao-nghi")
hinh, meta = ve.mat_cat()  # tài sản 1×, chưa áp camera
cam = dict(zoom=1.65, origin=(180, 406), aim=(162, 315))
canvas.alpha_composite(ve.camera(hinh, **cam))
dau_duong_chi = ve.chieu_neo("lo_ngoai_co_tu_cung", **cam)
# Neo chữ thuộc lớp màn hình; nếu cần đặt hạt trong lòng âm đạo:
# canvas.alpha_composite(ve.camera(ve.gioi_han_long_am_dao(lop_hat), **cam))
# Chỉ khi có chuyển động qua CTC: ve.mat_na(scope="thong_ctc_ad")
~~~

[Giải phẫu cổ tử cung, lỗ trong/lỗ ngoài – NCI](https://www.cancer.gov/publications/dictionaries/cancer-terms/def/endocervical-canal) · [Biến thiên dáng lỗ ngoài – IARC](https://screening.iarc.fr/atlasHPVindex6.php). [Nếp ngang thành âm đạo – OpenStax](https://openstax.org/books/anatomy-and-physiology-2e/pages/27-2-anatomy-and-physiology-of-the-ovarian-reproductive-system). Không sửa các video lưu.
