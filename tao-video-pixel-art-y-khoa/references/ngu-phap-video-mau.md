# Bản đồ chuyển động của các video mẫu

Các mốc bên dưới dùng để đọc cách dựng. Giữ đề tài trong ngách sản phụ khoa và tạo tài sản cho đề tài mới.

| Mẫu trong thư mục Video mẫu phân tích | Cách mẫu kể bằng hình | Cách áp dụng |
|---|---|---|
| **A · Mụn** · `SnapReels.Net-1141115518525181-(1080p).mp4` | Giữ đúng nốt đỏ rồi mở tròn vào lỗ chân lông khoảng 1,9–2,4 giây. Sau đó đổi mức dầu, tế bào và trạng thái trên cùng trục. | Dùng một dấu hiệu ở bề mặt hoặc kết quả làm điểm bám. Cho mỗi ý hiện ra bằng một thay đổi ở cùng vị trí. |
| **B · Sứa**, **C · Lông sâu** · `SnapReels.Net-1619661769451755-(1080p).mp4` và `SnapReels.Net-1854279469109424-(1080p).mp4` | Va chạm khoảng 1,6–1,8 giây. Dấu còn lại trên da. Ở khoảng 3,2–3,6 giây, một dải quét mở mô từ đúng chỗ chạm. | Chạm trước, giữ dấu đủ lâu, rồi mở cấu trúc theo đúng trục. Một tiếng nhấn ngắn ở khung tiếp xúc, một tiếng lướt theo dải quét. |
| **D · Wax** · `SnapReels.Net-2050378182315896-(1080p).mp4` | Lực dồn từ khoảng 0,7 giây, bật/tia khoảng 0,83 giây. Vào lát cắt khoảng 2,3 giây. Tua khoảng 2,47–2,87 giây; từ khoảng 2,90–4,10 giây, cùng động tác được xem lại chậm trên cùng góc. | Dùng cho một động tác có trước và sau rõ ràng. Hiện trạng thái cuối, tua đoạn vừa xảy ra, rồi phát chậm đúng khoảng người xem cần nhìn. |
| **E · Da dưới nắng** · `snapsave.vn_facebook_6b179911c9aac.mp4` | Tia đã hoạt động ở hook. Zoom theo mức, mỗi mức lộ một việc. Cuối khoảng 25,8 giây, lớp ô rã và đưa về cùng bàn tay. | Khi cần đổi mức phóng đại, giữ điểm bám rồi chỉ mở một lớp thông tin mỗi lần. Quay về cùng đối tượng để cho thấy kết quả. |

## Đọc từng khung để dựng lại một nhịp

Ở D, từ khoảng khung 20–24 có dồn lực. Khung 25 có nhấn sáng và bắt đầu tách. Khoảng khung 74–86 có ký hiệu tua nhỏ, vài vệt ngang mảnh và hành động quay ngược. Từ khoảng khung 87 đến 123, trong cùng hình cắt lớp, thao tác được kéo chậm để thấy bộ phận bị kéo ra. Nhịp nằm ở **hành động và thay đổi giữa các khung**, với hiệu ứng ngắn để người xem nhận ra chế độ phát.

Với một động tác như dây rốn tạo vòng, đặt trước các tư thế: dây có độ chùng cạnh bé, vòng nhìn rõ trong khoảng trống, đầu và vai đi qua vùng vòng, dây nằm quanh cổ. Tạo thêm tư thế giữa lúc đầu đổi lớp che. So đoạn đổi lớp bằng các khung liền nhau. Cho người xem thấy hai đầu dây ở các khoảng cần định hướng. Tuần chỉ là một mốc của ví dụ, cần ghi rõ khi minh họa.

Một cách dùng hàm ánh xạ sau khi có hàm vẽ cùng một diễn biến theo thời gian:

```python
# Vẽ tại mỗi khung xuất. Scene nhận thời gian thực, giữ cả phần thập phân.
from thoi_gian_phat_lai import action_time

if 76 <= frame <= 88:
    time = action_time(frame, 76, 88, 3.0, 1.6, smooth=True)
elif 89 <= frame <= 131:
    time = action_time(frame, 89, 131, 1.6, 3.0)
```

Điểm dừng của tua và điểm bắt đầu phát chậm đều là 1,6 giây của diễn biến gốc. Đặt mốc riêng theo hành động của đề tài đang dựng.

## Cách xem mẫu và bản xuất

```sh
python scripts/soi-khung-hinh.py mau.mp4 soi.jpg --range 20:33 --range 73:124
python scripts/soi-khung-hinh.py ban-xuat.mp4 chuyen-dong.jpg --range 68:132 --step 2
```

Chỉ số trong `--range` là số khung nguồn từ 0 và gồm cả hai đầu. Mỗi ảnh ghi số khung và thời gian nguồn. Thêm `--ffmpeg` nếu công cụ ở ngoài PATH. Sau khi tắt tiếng, xem có nhận ra trạng thái trước, chuyển động và kết quả hay không. Sau khi bật tiếng, kiểm tiếng nhấn có rơi đúng khung hành động hay bị chồng thành một chuỗi âm đều đều.