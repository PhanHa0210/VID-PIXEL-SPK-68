# Viên đặt âm đạo hoạt động thế nào? · Mẫu kỹ thuật V16

[Master V16](VID-PX-Vien-Dat-Am-Dao-Hoat-Dong-The-Nao-V16-1080p.mp4) · [mã gốc](render.py) · [timeline](timeline.json) · [bản phối nguồn](mix.py) · [kiểm chú thích](decoded-label-hold-proof.png) · [các lớp dùng lại](../../../assets/thu-vien/vien-dat-am-dao-v16/README.md).

V16 là ví dụ cho **vỉ, viên, nhịp POP–nghỉ–swoosh, hiệu ứng tại chỗ và âm thanh**. Hình giải phẫu trong master là mặt cắt cũ của chính dự án, không phải chuẩn phom. Các bài mới cùng góc ưu tiên [phom chính diện Nấm âm đạo V15](../../../assets/thu-vien/nam-am-dao-v15/README.md), đặt sprite và hiệu ứng trên lớp riêng. Kho này không nhân đôi phom giải phẫu.

Từ thư mục skill, cần FFmpeg, Pillow, NumPy, SciPy:

~~~sh
python -B examples/ma-dung-da-luu/vien-dat-am-dao-v16/run.py
python -B examples/ma-dung-da-luu/vien-dat-am-dao-v16/run.py --verify-mix
python -B examples/ma-dung-da-luu/vien-dat-am-dao-v16/run.py --render --out /tmp/replay-vien-dat-v16
~~~

- Mã V16 được giữ nguyên trên đĩa; runner chỉ nối lại đường dẫn trong bộ nhớ. `replay_helpers.py` giữ đúng các hàm phụ V16 dùng, không kéo theo tài sản video khác.
- `reference.json` ghi hash master, mã gốc, PNG nền, bốn stem PCM và 26 mốc RGB gốc. Master 646 khung 1080×1920/30; chạy lại ghép AAC đã duyệt với video mới, không yêu cầu bitstream MP4 dựng lại giống master.
- Nhạc V16 là Adventure C seed **325784 / 142 BPM**. Bốn FLAC giải mã đúng PCM 48 kHz gốc; Foley được dựng theo cue, không lấy từ MP4 đã trộn.
