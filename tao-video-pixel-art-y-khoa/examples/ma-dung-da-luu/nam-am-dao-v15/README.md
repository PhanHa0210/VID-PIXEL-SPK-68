# Nấm âm đạo phát triển thế nào? · V15 đã duyệt

Bản xuất duyệt gốc: [MP4 1080×1920](VID-PX-Nam-Am-Dao-Phat-Trien-The-Nao-V15-1080p.mp4), H.264/AAC, 565 khung, 30 fps, 18,83 giây. [Mã khung gốc](render.py) · [Timeline](timeline.json) · [Ngưỡng chữ](text-bounds.json) · [Khung giải mã](proof-decoded.png) · [Kiểm vùng đăng](proof-social.png) · [Đối chiếu khung cuối với V14](before-after-wide-decoded.png). [Bài học áp dụng](../../../references/mau-nam-am-dao-v15.md).

## Chạy lại mà không sửa bản lưu

Cần Python/Pillow/NumPy/SciPy và FFmpeg/ffprobe. Chạy từ checkout skill:

- `python -B examples/ma-dung-da-luu/nam-am-dao-v15/run.py`: kiểm SHA256, 14 mốc RGB, định dạng/faststart, luồng AAC, nền BG02 và 4 stem PCM.
- Thêm `--verify-mix`: trong thư mục tạm, tạo lại mix.wav và kiểm SHA cùng timeline của bản phối nguồn. [Mã phối V11](mix-source-v11.py) là nguồn âm thanh thật: V12–V15 giữ nguyên bằng sao luồng AAC, không phải bản phối mới.
- Thêm `--out /đường/dẫn/mới --render` để dựng hình và ghép đúng AAC đã duyệt từ MP4. Kết quả tái xuất có thể khác byte nén video theo bản FFmpeg; bản duyệt giữ nguyên trong kho. Không ghi đè bản lưu.

Dùng thẳng [Nền BG02](../../../references/nen-template-02.md) và font/hàm chữ/giải phẫu dùng chung của skill. Giữ nguyên từng pixel của nền gốc, không nhân bản. Bốn stem Adventure C, seed 603563, 142 BPM đọc từ [kho nhạc V13 Rút ra ngoài](../rut-ra-ngoai-v13/README.md); WAV chuẩn 44,1 kHz được tạo từ FLAC và đối chiếu PCM gốc. Không chép lại các stem. Bản AAC duyệt đã có trong MP4, không phát sinh bản sao riêng.

## Dùng từng lớp cho cảnh mới

[Component RGBA và mã gọi](../../../assets/thu-vien/nam-am-dao-v15/README.md): cổ chồi kéo–thắt–tách, đốm bám và mảng trắng vón rời, Play và vệt tua ở rìa. Điểm tiếp xúc lấy từ component; giữ số nhịp và điểm vào cảnh ở timeline mới, không lấy thời gian clip làm thời gian sinh học.
