# Chọn góc máy và chuyển cảnh

Chọn góc theo quan hệ mà người xem cần hiểu. Với giải phẫu, giữ một trục ổn định qua lát cắt. Nếu cần đổi hướng nhìn, đặt một cảnh định vị có chung vật mốc. Với đồ vật, cho thấy đầu nối và đích đến trong khung đủ rộng rồi mới vào cận.

| Nhu cầu | Cỡ và góc nhìn ưu tiên | Preset |
|---|---|---|
| Cho thấy đối tượng và vị trí tác động | Trung cảnh nghiêng ở tầm điểm tiếp xúc | `locked` hoặc `push-in` |
| Phân biệt chi tiết nhỏ đã có mốc | Cận chính diện hoặc cạnh bên để thấy độ sâu | `macro-zoom` |
| Trả một lớp cắt về đúng chỗ | Cận đi ra trung cảnh theo cùng trục | `pull-out` |
| Theo xung trong dây hoặc chất đi trong một đường | Rộng để định vị, rồi cận nhìn gần song song đường đi | `tracking` |
| Nối hai bộ phận cùng mặt phẳng | Giữ cỡ cảnh, lia ngang hoặc dọc theo đường có chủ đích | `pan` |
| Cho kết quả xuất hiện trong một vật | Cận khóa máy, mở mặt nạ quay về nguồn | `reveal` |
| Tách nền và tiền cảnh khi nhìn vào lớp mô | Nhìn nghiêng nhẹ, cho lớp gần trôi nhiều hơn lớp xa | `parallax` |
| Từ màn hình máy sang khung so sánh | Đồng nhất tâm ảnh, hướng chủ thể và bề rộng biểu kiến ở chỗ cắt | `match-cut` |
| Cho thấy bé và ảnh siêu âm cùng cử động | Hai ô khóa máy, chung ID tư thế, đồng thời | `locked` |

## Đặt điểm đầu, điểm bám và điểm dừng

- Macro zoom phóng đồng đều quanh một mốc. Push-in có thêm dịch chuyển của camera và có thể dùng các lớp độ sâu. Pull-out trả lại không gian để thấy đầu và đích. Chọn một mục đích cho mỗi cú máy. Tính lớp vẽ đủ chi tiết trước khi phóng.
- Với tracking, lấy mẫu theo **quãng đường** trên tuyến cố định. Mở đầu đủ rộng để thấy hai đầu, tăng tốc nhẹ khi vào đường cong và hãm tốc ở đích thật. Dùng độ đón nhỏ. Rà lại đầu nối, hướng chuyển động và giới hạn camera tại mối nối qua màn hình.
- Pan giữ cỡ cảnh gần như cố định. Reveal dùng mặt nạ để lộ từng phần của lớp. Match cut dùng chung một vật dễ nhận ra từ trước sang sau. Với parallax 2D, chia lớp nền, nhóm hành động và tiền cảnh, bù lề khi lớp trượt khỏi mép. Dây, mô, khớp và vật đang chạm thuộc cùng một nhóm khi các phần đó phải tiếp tục gắn nhau.
- Mặc định khung dọc 1080 × 1920. Giữ cả chữ, viền và thẻ nền trong x = 162–918, tương đương lề 15% ở mỗi bên. Chừa vùng giao diện phía trên và dưới, cho đường chỉ theo cấu trúc khi camera chạy. Vùng che trong bản proof là mô phỏng. Xem ở 360 × 640 và trên vùng crop dự kiến.

## Nhịp cho mắt và tai

Tách thời gian cơ chế diễn ra, thời gian cho người xem đọc và nhịp nhạc. Một bài nhanh vẫn có chỗ giữ máy để người xem đọc một bước. Cho điểm chạm, phản xạ, vào máy hoặc hiện ảnh có một tiếng trụ. Chọn vài tiếng đáp ngắn theo nửa hoặc phần tư phách, đổi âm sắc và độ dài theo chất liệu. Ví dụ dùng tiếng vọng đi xuống về cao độ, ba khấc sáng dần trong mạch, rồi một tiếng chuông mềm với đuôi ngắn khi hiện ảnh. Mỗi tiếng chính bám một khung có thay đổi thấy được. Có thể dùng Chipgen cho phần lướt hoặc chíp phụ và sfx-tool cho tiếng chạm, vọng và chuông.

## Tài liệu dùng để xây dựng

- Từ `shot-director` lấy cách lập mục đích, cỡ, góc, điểm đầu và cuối, nhịp đọc và kiểm trục không gian. Tham khảo bản `0e5b3fe`. [AustinZ21/shot-director](https://github.com/AustinZ21/cinematic-skills/tree/0e5b3fe575740cd022d9ffdec7b7568684c885a5/skills/shot-director)
- Từ `video-shotcraft` lấy cách dùng thư viện công thức, phân tích nhịp trước khi bố trí cảnh, chọn điểm nhấn và kiểm lại trên bản xuất. Tham khảo bản `4f563b9`. [Camera cards](https://github.com/Vincentwei1021/video-shotcraft/tree/4f563b92a0faa6d401ed67249c369609cc304c60/references/shots/camera) · [Beat sync](https://github.com/Vincentwei1021/video-shotcraft/blob/4f563b92a0faa6d401ed67249c369609cc304c60/references/music-beat-sync.md) · [Final review](https://github.com/Vincentwei1021/video-shotcraft/blob/4f563b92a0faa6d401ed67249c369609cc304c60/references/final-review.md)

Preset, mã Python và bố cục minh họa trong skill này được viết cho renderer pixel art của dự án.
