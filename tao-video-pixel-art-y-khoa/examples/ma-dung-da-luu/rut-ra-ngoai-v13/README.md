# Rút ra ngoài / Sao vẫn có thai? · V13 đã duyệt

Mã gốc của bản duyệt, không phải kịch bản viết lại. Dọc 1080 × 1920, 30 fps, 545 khung (18,17 giây); 9 đoạn, 43 mốc âm. Mẫu dùng **Nền Template 02**, Nunito, mặt cắt giải phẫu và tinh trùng dùng chung. Giữ mảng pixel trừu tượng; không có hình người thật hoặc hình nhạy cảm ẩn dưới lớp này.

## Chạy độc lập

Dùng Python 3.12 với [ba gói đã kiểm](requirements.txt), FFmpeg có libx264 và AAC. Chạy lệnh trong thư mục này. Không chạy thẳng bản lưu `render.py` vì nó dùng bố cục thư mục của dự án gốc.

~~~sh
python -B run.py
python -B run.py --out ../ban-lam-viec-v13
~~~

Lệnh đầu kiểm tra băm, dựng thử 24 khung, phục hồi nhạc và so toàn bộ bản phối trước chuẩn hóa. Lệnh sau tạo bản làm việc riêng, không đè thư mục có sẵn. Muốn xuất lại toàn clip, thêm `--render` vào **lệnh thứ hai** và chọn một đường dẫn mới. Nếu chỉ sửa bản sao đã tạo, vào thư mục con `rut-ra-ngoai-v13` của bản làm việc và chạy `python -B render.py preview` hoặc `python -B render.py video audio`.

- [render.py](render.py) giữ nguyên từng byte; có đầy đủ hình, camera, nhạc, hiệu ứng và ghép tệp. Các tệp trợ giúp, font và giấy phép nằm trong [deps](deps). Không cần dự án V1 hay checkout bên ngoài.
- [timeline.json](timeline.json) chứa khung đầu/cuối, sự kiện kèm phách, khung và vị trí mẫu âm. Khung đếm từ 0; biên cuối không gồm khung đó. [text-bounds.json](text-bounds.json) là mép chữ trên bản master.
- [bgm-config.json](bgm-config.json) giữ đường dẫn của lần tạo nhạc. Trong bản làm việc, `run.py` sửa riêng các đường dẫn này và giải nén 4 lớp nhạc cùng bản nhạc nền tổng từ FLAC sang WAV 44,1 kHz stereo 16-bit. MIDI đi kèm. [Âm thanh duyệt](am-thanh-duyet.m4a) là luồng AAC lấy nguyên từ MP4, không mã hóa lại.
- [reference.json](reference.json) ghi SHA-256 của MP4 gốc, mẫu ảnh, PCM và bản phối; [SHA256.json](SHA256.json) kiểm toàn bộ gói trừ chính tệp băm. [MP4 đã duyệt](VID-PX-Rut-Ra-Ngoai-Sao-Van-Co-Thai-V13-1080p.mp4) nằm cùng gói; đây là bản xuất gốc đã đối chiếu SHA-256, không phải video mã hóa lại. Không tạo ZIP. Bản mã hóa lại có thể khác từng byte khi thay FFmpeg, bộ mã hóa, font hoặc nền tảng.

## Mốc để tái dùng

| Khung | Hình và âm |
|---|---|
| 0–75 | `pixel_noise`, `shield`, `wall_plate`, `contact_fx`: chỉ biến dạng vùng thành ống tại điểm chạm. Vệt dịch có trước mốc rút (18 rồi 20); hai nhịp nhả và tiếng khóa dẫn mắt về vị trí còn lại. |
| 76–157 | `liquid` và `dps`: năm điểm sáng, mạnh–nhẹ xen kẽ; khóa rồi tiến một lần vào vệt dịch. Giữ chữ đứng yên sau camera. |
| 158–253 | `arrivals`: bảy lượt hiện, nhấn số 1, 4, 7. Giữ câu “Dịch trước xuất tinh có thể chứa tinh trùng”; không biến khả năng thành khẳng định. |
| 254–316 | Khoanh đúng nhóm vừa xuất hiện, âm quét ngắn, không thêm nhóm mới. |
| 317–392 | `rush`, `travel`, `ypath`: ba nhịp tăng tốc rồi bơi lệch pha; nhấn từng điểm thay vì giật cả màn hình liên tục. |
| 393–452 | Hai nhịp cận `closing` hướng về cổ tử cung. Giữ nhãn và đường chỉ cùng đích. |
| 453–544 | `answer`: chốt “Có thể sống tới 5 ngày”, giữ hình với hai nhấn dịu. Không thêm cảnh gặp trứng hay khẳng định có thai. |

Nhạc Chipgen Adventure C, seed 603563, 142 BPM. Bỏ 2.205 mẫu đầu ở 44,1 kHz. Pulse 1 / Pulse 2 / bass / trống: 0,28 / 0,58 / 0,86 / 0,76. Nhạc nền −10 dB, hạ tối đa 4 dB quanh tiếng nhấn. Đầu ra 48 kHz, 1.600 mẫu/khung. Nhịp này gắn với riêng bài V13, không thay mặc định cho bài khác.

## Tham chiếu cho video tiếp theo

Khi làm bài mới theo yêu cầu của Hà, lấy **nhạc Adventure C · seed 603563 · 142 BPM của V13 này**, không lấy nhạc Adventure F của bài beta-hCG V9. Dùng bốn stem trong `bgm/`, không bê cả track AAC sang bài mới vì đã dính tiếng của cảnh cũ. Giữ lead mềm (lọc thấp 1.500 Hz ở V13), tỷ lệ Pulse 1 / Pulse 2 / bass / trống **0,28 / 0,58 / 0,86 / 0,76**, BGM **−10 dB**, duck tối đa **4 dB** quanh tiếng nhấn. Mở [video mẫu](VID-PX-Rut-Ra-Ngoai-Sao-Van-Co-Thai-V13-1080p.mp4) để nghe nhịp chạm và khoảng nghỉ. Xem `audio()` trong [mã dựng](render.py) và [timeline](timeline.json) để lấy cách ghép swoosh theo cú máy, tiếng chạm đúng khung, tiếng nhẹ đáp lại; đặt lại nhịp theo hành động thực tế của bài mới. Không sao chép cảnh, lời hay các mốc cố định ngoài bài này.
