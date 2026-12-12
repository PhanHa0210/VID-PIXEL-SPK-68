# Mẫu phôi làm tổ

Dùng khi cần làm một cơ chế nhiều bước dễ theo dõi trong cùng mặt cắt. Các mốc dưới đây thuộc bản dựng 30 fps, nhạc 148 BPM. Chọn số nhịp, tempo và cỡ zoom theo hành động của từng bài. [Video mẫu](../assets/mau-phoi-lam-to.mp4) · [Timeline](../assets/mau-phoi-lam-to-timeline.json)

## Mạch minh họa

- Mở từ toàn cảnh tử cung và hai vòi trứng, khóa đúng đoạn vòi rồi mở mặt cắt vào cảnh thụ tinh. Vẽ đầu loa với nếp tua cong hướng gần buồng trứng. Giữ buồng trứng và đầu loa là hai hình riêng biệt, rồi kiểm lại hình dáng ở khung cận. [Giải phẫu vòi trứng, NCI SEER](https://training.seer.cancer.gov/anatomy/reproductive/female/tract.html)
- Ở cảnh thụ tinh, đặt nhãn **Vòi trứng** nhỏ, đen viền trắng, ở khoảng thoáng phía trên. Dùng đường chỉ trắng viền đen trỏ vào lòng vòi. Neo chữ theo màn hình và chiếu điểm đích theo camera ở từng khung. Chừa trống đường tinh trùng bơi và vùng tiếp xúc với trứng.
- Cho thấy từng tế bào mẹ đổi thành hai tế bào con. Giữ cùng màng bao qua các bước phân chia. Khi sang phôi dâu, vẽ các tế bào áp sát thành một cụm đặc. Dùng hiệu ứng tụ vào cụm để nhấn sự thay đổi này. [Nghiên cứu về sự kết chặt của tế bào phôi người](https://www.nature.com/articles/s41586-024-07351-x)

## Câu nhịp ở đoạn phân chia

| Mốc trên bản dựng | Hành động, camera và tiếng |
|---|---|
| 8,50 và 8,70 giây | Hai lần tách để lộ bốn tế bào. Tiến máy ở nhịp đầu với tiếng pop trầm, đáp bằng một tiếng tách gọn. |
| 9,23 · 9,43 · 9,63 · 9,73 giây | Bốn lần tách để lộ tám tế bào. Kéo gần hơn ở đầu cụm và ở nhịp cuối. Giữ nhóm âm cùng họ, đổi cao độ và độ dài. Rút ngắn khoảng cách ở hai nhịp cuối để tạo đà. |
| 10,33 và 10,63 giây | Tế bào áp sát. Máy tiến vào cùng tiếng tụ, rồi giữ hình ở tiếng chốt. Giữ chữ **Phôi dâu** qua đầu cú lùi về cảnh rộng để người xem đọc kịp. |

Tách mốc bắt đầu hành động và mốc thấy rõ kết quả. Tiếng trụ vào đúng lúc tế bào bắt đầu tách. Tiếng phụ và chữ có thể vào khi cặp đã hiện rõ. Cho nhãn cũ rời đi trước, để hoạt ảnh kể chuyển tiếp và hiện nhãn mới ở cùng vị trí khi thấy được trạng thái tương ứng.

Dùng `motion_phrases` cho các nhịp có camera hoặc tiếng trụ. Cho `camera_step` tới đích vào khung cần nhìn rõ, rồi giữ cỡ qua các tiếng đáp. Dùng tiếng chuyển cảnh khi máy thực sự lùi hoặc đổi mặt cắt. Dùng [Camera & Shot Direction](../../camera-shot-direction-pixel-art/SKILL.md) và [Rhythmic SFX](../../rhythmic-sfx-pixel-art/SKILL.md) để cùng nhận một timeline.

## So bản xuất

So ở 360 × 640 quanh từng cụm tách, khung cận nhất và lúc trở lại cảnh rộng. Xác nhận điểm chỉ bám lòng vòi, các tế bào còn thấy trong mô phỏng caption dài và nhãn đổi đúng lúc. Đối chiếu khung tiếng trụ trong `performance.json` với timeline. Thời gian trên bảng là thời gian dựng video. Khi cần đưa mốc phát triển của phôi lên hình, kiểm riêng trước khi đặt chữ.
