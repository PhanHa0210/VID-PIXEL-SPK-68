# Cách tinh trùng gặp trứng V11 và Ngày có kinh V9

Lưới 360 × 640, 30 hình/giây. Các lớp hình rời là PNG RGBA, gốc tọa độ ở góc trên trái. [Danh mục](danh-muc.json) có kích cỡ, điểm neo, cách xếp lớp, nguồn và mốc khung ở hai video đã duyệt.

## Lớp gốc dùng chung

- Dùng lại [mặt cắt tử cung](../vong-tranh-thai/tu-cung-mat-cat.png), [tinh trùng sáng](../vong-tranh-thai/tinh-trung-sang.png), [tinh trùng dịu](../vong-tranh-thai/tinh-trung-diu.png) và [pop](../vong-tranh-thai/pop.png) trong gói vòng tránh thai. Không sao chép thêm các tệp này. Với tinh trùng, mỗi ô 32 × 40, đầu neo (16, 8), 12 hình lặp theo 6 cột. Khi cần tư thế bơi thay đổi liên tục, dùng hàm `sperm_arrival` trong [mã gốc](../../../scripts/tai_san_vong_tranh_thai.py).
- Ba lớp [vòi trứng](voi-trung.png), [buồng trứng](buong-trung.png), [thân tử cung, cổ tử cung và âm đạo](than-tu-cung-va-ong-am-dao.png) được tách trực tiếp từ lệnh vẽ của `uterus_base()`. Ghép theo thứ tự này tại (0, 0) trên nền trong suốt cho kết quả RGBA khớp từng pixel với mặt cắt dùng chung.

## Lớp tái dựng theo bản duyệt

Không có hai mã dựng riêng của V11 và V9 trong kho. Các lớp dưới đây là **lớp tái dựng theo bản duyệt**, không phải bản gốc trùng từng pixel. Hình được dựng lại theo các khung đối chiếu, không cắt ảnh có chữ từ video.

- [V11](../../mau-tinh-trung-gap-trung-v11.mp4), khung 435 và 550: [trứng toàn cảnh](v11-trung-toan.png) 20 × 20, [trứng cận](v11-trung-can.png) 72 × 72, neo tâm. Đặt [thành vòi cận](v11-thanh-voi-can.png) trên nền tím sẫm `#29213A`, tâm trứng tại (180, 321). Chỉ dùng **kênh alpha** của [mặt nạ lòng vòi](v11-mat-na-long-voi.png) để giới hạn lớp tinh trùng trong lòng ống, không ghép phần trắng lên hình.
- [V9](../../mau-ngay-co-kinh-v9.mp4), khung 0, 114, 205 và 372: đặt một trong ba lớp niêm mạc [dày](v9-niem-mac-day.png), [đang bong](v9-niem-mac-dang-bong.png), [mỏng](v9-niem-mac-mong.png) tại (0, 0) trên mặt cắt gốc. Lớp màu được giới hạn trong lòng tử cung bằng mặt nạ của chính bản gốc.
- Đọc dải hoạt ảnh từ trái sang phải, từ trên xuống. [Mảnh bong](v9-manh-bong.png) gồm 10 ô 32 × 32, 5 cột, neo (10, 9). [Dòng chảy](v9-dong-chay.png) gồm 12 ô 360 × 640, 4 cột, neo (0, 0), có thể lặp. [Giọt chạm](v9-giot-cham.png) gồm 18 ô 56 × 80, 6 cột, neo chạm (28, 62) đặt tại (180, 463). Tính từ số 0, ô thứ 9 là lúc chạm. Chạy dải sớm 9 hình so với từng tiếng tong. Lịch 17 lượt chạm của V9 nằm trong `reference.v9.drop_cues`; đây là nhịp hoạt ảnh, không phải định lượng lâm sàng.

Tái xuất không ghi đè: `python -B xuat_lop.py --out THU_MUC_MOI`. Cần Pillow, NumPy và SciPy. Mã kiểm tra SHA-256 hai video so với tệp timeline và kiểm tra ghép lại mặt cắt trước khi xuất.
