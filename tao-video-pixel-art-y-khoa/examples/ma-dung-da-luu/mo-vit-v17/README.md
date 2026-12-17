# Mỏ vịt / Khám phụ khoa thế nào? — V17 chốt chữ

[Bản MP4 dọc 1080p](VID-PX-Dung-Cu-Mo-Vit-Kham-Phu-Khoa-V17-1080p.mp4) · [mã hình gốc](render.py) · [timeline](timeline.json) · [nhạc/mix](bgm-config.json) · [khung kiểm](decoded-proof.png). Bản cuối gửi sau rà soát chữ, 496 khung / 30 fps. Mở bao ở góc phải, xé dọc mép, dụng cụ trong suốt bay ra; cạp 1, nghỉ, rồi 3 nhịp. Góc ngang giữ nhất quán cả khi sang mặt cắt. Nền 02 đứng yên.

## Dùng lại có chọn lọc

- [Bộ mỏ vịt nhựa, bao xé, neo ngàm–tay cầm–hai lá và nhịp](../../../assets/thu-vien/mo-vit-nhua-v17/README.md) là nét gốc tách lớp, không chép các khung video. Dùng nhóm `tu-cung-am-dao-nghi` cho mẫu này; không nhân bản phom.
- Mốc tham chiếu: tiếp xúc thật f151; lần thử mở nhẹ thứ hai f283; cam đạt 1,884× quanh f287; dừng/nhả và đợi thay vì thúc vào; mốc thả lỏng f318, sau đó mới mở ở f332, 360, 388 xấp xỉ. Tay cầm khép thấy rõ ở lần thử thứ hai nhưng hai lá chỉ nhích rồi trở lại; dụng cụ không tiến thêm và không chạm hoặc mở cổ tử cung.
- V17 chỉ tinh chỉnh chữ của V16: nhãn đen viền trắng ở khoảng trống phía trên mô, không đổi vị trí phụ đề, điểm neo giải phẫu hay AAC. Căn cả viền/dấu ở lề ≥15%, đo ở khung cận; đừng mặc định những con số bố cục này cho mọi clip.
- Bốn stem lossless và MIDI trong `bgm/`: Adventure, Random ra E major, seed 670841, 8 ô nhịp, 142 BPM. Giữ nguyên trình tự tạo Random nếu dựng lại nhạc; bản phối đầy đủ nằm trong AAC của master. Các tệp FLAC là stem khô trước EQ/gain, đã so PCM với WAV nguồn.

Từ thư mục này, dùng `python -B ../replay_v17.py mo-vit-v17` để kiểm nguồn và bản xuất hoặc thêm `--out /tmp/mo-vit-v17-replay.mp4` để dựng lại hình và giữ AAC master. MP4 lưu nguyên bản; MP4 dựng lại có thể khác byte vì mã hóa lại hình.
