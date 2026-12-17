# Giọt máu có khối — nét gốc Máu báo thai V17

Dùng `nhom('giot-mau-v17').giot_rgba(kich_thuoc=(36,44), rong=5.08, cao=7, dang_roi=True)` lấy lớp trong suốt và neo giữa; gọi `scarlet(draw,x,y,w,h,tip=False)` trực tiếp cho hình bầu/rộng đang tụ hoặc vừa chạm. `tip=True` cho giọt rơi có eo/nét nhọn. Đơn vị px **lưới gốc**, không bake nền/chữ/cam/âm thanh.

Nguồn tô hình đúng hàm của [V17](../../../examples/ma-dung-da-luu/mau-bao-thai-v17/README.md): viền đỏ rượu, thân đỏ hồng, mặt sáng và hạt phản quang. Mạch chuyển động/khoảnh khắc POP và TONG nằm riêng ở `event_drops(d,t)` trong mẫu. Đây không phải asset giọt máu kinh V9 và hình/màu không dùng để nhận diện nguyên nhân chảy máu.
