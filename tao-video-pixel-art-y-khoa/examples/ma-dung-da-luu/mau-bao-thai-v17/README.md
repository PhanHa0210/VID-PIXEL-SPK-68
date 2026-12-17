# Máu báo thai / Từ đâu ra? — V17 chốt

[MP4 dọc 1080p](VID-PX-Mau-Bao-Thai-Tu-Dau-Ra-V17-1080p.mp4) · [mã gốc](render.py) · [timeline 501 khung](timeline.json) · [mix](bgm-config.json) · [khung gốc](v17-decoded-implantation-timing.png) · [đối chiếu chữ](v17-delta-qc.json).

- Giọt đỏ rượu, lõi/điểm bắt sáng và mép sáng đọc được trên mô hồng. [Nhóm giọt V17](../../../assets/thu-vien/giot-mau-v17/README.md) khác atlas giọt máu kinh V9. `render.py` giữ `draw_origin`, `event_drops`, ba đường và cam tracking để giữ được nguyên mạch, không chỉ lấy ảnh.
- Tách nơi phôi đã nằm yên khỏi điểm rỉ kế bên; câu điều kiện có trước giọt; không lấy cảnh này làm bằng chứng phôi gây chảy máu. Mạch ngắn: phôi bám thành bên, niêm mạc ôm qua các nhịp, rồi điểm rỉ được thấy riêng. Giữ góc cận từ nơi rỉ, lia xuống theo trọng lực, không cắt sang băng.
- Ba POP ở f253/261/269 khi tách; ba TONG f287/295/303 khi chạm. Biến đổi cổ giọt, biên độ, loang và âm biến thể đi theo đúng vị trí; không thêm giọt để nhồi hiệu ứng.
- `Phôi làm tổ` f51–177; `Niêm mạc` f85–169; `Phôi thai` f119–173. Chữ dẫn, nhãn và điểm chỉ không chen nhau. Nền 03 đứng yên; nhạc Adventure C 846578 142 BPM, Pulse 1 đã tăng khoảng 3 dB so với V14; giữ AAC master làm chuẩn.
- Bốn stem khô và MIDI trong `bgm/`; kiểm PCM nguyên. `phu_tro_go.py` cắt gọn hai lớp phụ trợ V1/V3 thật sự có dùng, không cần các dự án cũ.

Kiểm bằng `python -B ../replay_v17.py mau-bao-thai-v17`; thêm `--out /tmp/mau-bao-thai-v17-replay.mp4` để xuất mới từ mã và AAC master. Bằng chứng nội dung xem [NHS](https://www.nhs.uk/pregnancy/common-symptoms/vaginal-bleeding/) và [nghiên cứu tiến cứu về chảy máu thai kỳ sớm](https://pubmed.ncbi.nlm.nih.gov/12923154/).
