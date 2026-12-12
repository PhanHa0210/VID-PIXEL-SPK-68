# Sản xuất lại cách dựng từ video mẫu

Lấy [bài vòng tránh thai](mau-vong-tranh-thai.md) làm chuẩn sản xuất. Khi cần học thêm một kỹ thuật, chọn video phù hợp với hành động và đối chiếu hình, nhạc và tiếng động ở cùng mốc. Với thư mục mẫu hiện có, xem [bản đồ cảnh](ngu-phap-video-mau.md) và [số đo từ năm file](chi-so-video-mau.json). Các trường BPM ứng viên, đỉnh dBFS của mẫu giải mã và onset mô tả bản phối gộp. Đo true peak và LUFS riêng từ bản xuất cần bàn giao.

| Chọn theo tình huống | Mẫu gần nhất | Thứ cần học |
|---|---|---|
| Một hiện tượng thay đổi qua các giai đoạn | Mụn (A) | Khóa vào cùng vật, cho mỗi giai đoạn có một trạng thái nhìn thấy được. Nhịp khoảng 120 BPM. |
| Một động tác chạm rồi lộ mô | Sứa hoặc sâu (B/C) | Cú chạm ở khoảng 1,6–1,8 giây, giữ dấu, rồi quét vào đúng vị trí. Xung nhạc khoảng 147 BPM hoặc nghe theo nhịp đôi. |
| Thấy kết quả rồi quay lại giải thích | Wax (D) | Thấy lực dồn, tách, giữ kết quả, tua ngược nhanh, phát chậm đúng động tác. Quan sát riêng khung 20–33 và 73–124. |
| Cần đi qua nhiều cấp phóng đại | Da dưới nắng (E) | Mỗi cấp lộ một hoạt động mới và giữ dấu hướng về vị trí cũ. Thêm hiệu ứng khi có thay đổi trạng thái. |

## Từ mẫu đến tài sản mới

1. **Lập kịch bản theo hành động, rồi lập timeline.** Mỗi đoạn ghi đối tượng, động tác, điểm bám máy, vùng bố cục cần giữ, điều người xem cần hiểu, chữ và chỗ có thể bắt nhịp. Mở bằng một thay đổi nhìn thấy được. Khi dựng, lấy lưới nhạc từ BGM đã chọn rồi gán số khung. Một shot giải phẫu có thể kéo dài khi mô, hạt, dịch hoặc trạng thái vẫn đổi. [Bàn giao kịch bản](luong-noi-dung.md#bàn-giao-kịch-bản-sang-dựng)
2. **Dựng màu và cạnh hình.** Bắt đầu với [lưới 360 × 640 và bảng màu của dự án](../assets/vong-tranh-thai-style.json). Chọn màu theo vai trò. Vẽ vật, mô, thành mạch và lòng mạch nhất quán, rồi phóng nearest-neighbor 3×. So cạnh của vật đang chuyển động và nền trên bản xuất.
3. **Tạo tư thế và lớp che trước.** Một cảnh có động tác xuyên qua vòng cần tư thế trước ngưỡng, đúng ngưỡng và sau ngưỡng. Vẽ lớp trước và sau cho vật bị che. Giữ đầu nối cố định theo bộ phận tương ứng, camera bám cùng tọa độ. Khi chọn công cụ tạo ảnh, nhờ tạo các góc/tư thế nhất quán hoặc vẽ phần chuyển động thành sprite. Dùng chuyển động từng khung ở tốc độ phát; xem các khung liền nhau để sửa xương, tỉ lệ, lớp che và điểm tiếp xúc.
4. **Dựng nhạc và tiếng động bằng hai lớp.** Đặt nhạc theo nhịp của mẫu. Đặt tiếp xúc, quét, tua, đi qua và chốt vào số khung đúng của hình. Nền cần nghe được suốt cảnh, tiếng động chỉ nổi ở các khung có hành động. Có thể dùng [phoi-hieu-ung.py](../scripts/phoi-hieu-ung.py) để tạo nhạc nguyên bản và tiếng động ban đầu, hoặc ghép các stem được cấp phép rồi sử dụng cùng cue sheet. Chi tiết nghe và phối ở [cách phối](am-thanh-tham-chieu.md).

## Cảnh kiểm chuẩn 8 giây

[Cấu hình chung](../examples/canh-thu-theo-mau/canh.json) chứa khung chạm, mở, tua, xem chậm và cuối cảnh. Cả mã hình lẫn bản phối lấy các mốc đó. Cảnh kiểm chuẩn là sơ đồ hình học để thử kỹ thuật dựng, dùng nhạc và tiếng động tạo tại chỗ.

```sh
python examples/canh-thu-theo-mau/render.py --output thu.mp4
python scripts/phoi-hieu-ung.py examples/canh-thu-theo-mau/canh.json mix.wav --stems stems
python scripts/soi-khung-hinh.py thu.mp4 khung.jpg --range 75:104 --range 125:135
```

Thêm `--ffmpeg` cho lệnh dựng hoặc trích khung nếu FFmpeg ở ngoài PATH. Cue trong JSON gồm `frame`, `sound` (touch, scan, rewind, pass, resolve), và tùy chọn `gain`, `pan`. `bpm` là nhịp nền, `beat_offset` là điểm vào nhịp tính bằng giây. Hình có thể dùng một trình dựng khác, miễn mỗi hiệu ứng vẫn dùng đúng khung trong bảng chung. Với cảnh phức tạp, chỉ lấy cách tổ chức mốc của ví dụ rồi xây tài sản riêng.

## So với mẫu trước khi bàn giao

- Đo điểm bám đầu cảnh, khung tiếp xúc, khung bắt đầu và kết thúc chuyển, thời lượng xem chậm và động tác cuối. So ở tốc độ phát, rồi soi đúng các khung trước, trong và sau điểm đổi.
- Xem bản tắt tiếng. Trong vài giây đầu phải nhìn ra đối tượng nào và chuyện gì đang xảy ra; sau khi xem phải chỉ được phần hình giải thích. Khi bật tiếng lại, thử tắt lần lượt nhạc và foley. Nhạc vẫn có nhịp riêng, foley phải đúng khung mà hình đổi. Đối chiếu thêm trên loa điện thoại và vùng che của Reels/TikTok.
