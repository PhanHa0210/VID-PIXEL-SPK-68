# Quy chuẩn hình, hiệu ứng và âm thanh

Đọc khi dựng một video mới theo mẫu hoặc khi cần tìm nguyên nhân khiến bản dựng khó hiểu. Mỗi clip chọn **một câu hỏi**, **một hành động mở** và **một kết quả có thể nhận ra khi tắt tiếng**. Giữ các mốc có nội dung. Khi một đoạn giữ hình chỉ để chờ, rút thời gian ở đoạn đó.

## Hình và bố cục

- Dựng pixel art trên lưới gốc 360 × 640 theo [mẫu vòng tránh thai](mau-vong-tranh-thai.md#hình-bìa-và-chữ). Phóng hình 3× bằng nearest-neighbor. Lấy nền xanh ngọc nhạt, vùng sáng kem, mô hồng và viền mận tối làm điểm xuất phát. Tách vật chính, thành mô và lòng ống bằng mảng sáng tối. Với cảnh đời sống, chọn ánh sáng, đạo cụ và bối cảnh theo [Audience & Character Direction](../../audience-character-direction/SKILL.md#đạo-diễn-bối-cảnh).
- Tách nền, nhân vật, tay, dụng cụ, dây, mô và chữ thành lớp. Khi tay làm việc, cho thấy rõ tư thế ngón tay, cổ tay và điểm tì. Ghim các đầu nối ở cùng tọa độ vật lý từ cảnh ngoài đến lát cắt. Kiểm tra khung ngay trước, lúc, và sau điểm chạm.
- Chọn một chuyển động nhỏ nhưng đọc được xuyên suốt. Nếu cần cho thấy hai góc nhìn đồng thời, vẽ cả hai từ cùng trạng thái hoạt ảnh và cùng số khung. Với ảnh siêu âm minh họa, dùng khung ảnh xám dạng lát cắt, cùng hướng chuyển động với bé. Tránh vẽ màn hình như một ảnh màu chép nguyên cảnh nhìn từ ngoài.

## Chọn và khóa một kiểu chuyển cảnh

- Theo một điểm neo từ toàn cảnh đến mặt cắt. Dùng khung ngắm bốn góc chữ L khi cần dẫn mắt vào chi tiết. Camera tiến dọc theo hướng đã thấy, tiếng lướt dẫn tới tiếng khóa tại đích. Mở mặt cắt quanh chính điểm đó và giữ biên mô, vật thể cùng hướng. Khi cần hai ô, mở từ điểm neo và giữ tỷ lệ so sánh như [mẫu vòng tránh thai](mau-vong-tranh-thai.md).
- **Vòng mở rộng** (Zoom 1) dùng khi dấu hiệu nằm quanh một điểm tròn như mẫu mụn. Chọn vì cơ chế hợp với chuyển động đó. [Bản đồ mẫu](ngu-phap-video-mau.md)
- Trong cảnh phát nhanh, hiện biểu tượng **▶** khi cần. Nếu dùng đồng hồ, giữ nguyên vị trí ở góc trái cả khi nhãn hoặc trạng thái thay đổi. Chỉ ghi số phút, tốc độ hoặc mốc sinh học khi có căn cứ và khi chúng giúp người xem hiểu cơ chế.

## Chữ và nhịp nghe

- **Chú thích thường dùng đen viền trắng**, ví dụ tên lớp mô hoặc bộ phận. **Nhãn phụ nhỏ có thể dùng vàng viền đen**. Giữ chữ trắng viền đen khi cần tương phản trên nền tối. Tránh chữ vàng viền trắng.
- Căn giữa tựa bìa như mẫu. Dành thẻ đen bo nhẹ cho tựa vàng hoặc thông tin rất quan trọng. Nếu cần câu hỏi, hiện dòng trắng viền đen ở nhấn sau. Dùng `--vong-tranh-thai-style` với các vai trò chữ trong [công cụ chữ pixel](../scripts/chu_pixel.py).
- Dựng Nunito ở master trên lớp riêng, lưới 2 px, viền 3–4 px theo cỡ. Giảm độ đậm sau khi vừa chiều ngang nếu chữ nhỏ. So dấu, viền, thẻ và vùng che ở 360 px. [Bố cục và chữ của mẫu vòng tránh thai](mau-vong-tranh-thai.md#hình-bìa-và-chữ)
- Đặt nhãn phụ như thượng bì và trung bì dưới hoặc cạnh minh họa. Đường chỉ mặc định **lõi trắng, viền đen**, dùng `draw_label_leader` khi dựng bằng Pillow. Khi cần giữ qua nhiều nhịp, cố định chữ ở vùng thoáng và cập nhật đầu đường chỉ theo vật. So khoảng hở ở khung zoom gần nhất và lúc hiệu ứng bung lớn nhất.
- Giữ mỗi câu chính thành một khối ở vị trí cố định. Khi đổi ý, cho câu hiện tại mờ hết trước khi câu mới xuất hiện tại cùng vị trí. Chừa đoạn chỉ có hình và nhãn ngắn khi hoạt ảnh đã kể được kết quả. Rà các chỗ lặp lại tên hoặc kết luận ngay sau khi chúng vừa xuất hiện.
- Chừa tối thiểu 15% ở mỗi lề ngang. Đo khung chữ thật gồm dấu, viền và thẻ nền rồi mới chốt vị trí. Hạ tiêu đề xuống dưới vùng giao diện phía trên, dùng bố cục tham chiếu của Reels và TikTok để so vùng che, và kiểm khoảng trống quanh hình lúc nhãn hoặc máy dịch chuyển.
- **Rà vùng an toàn cho chữ và chuyển động.** Chốt vùng nội dung theo lớp che tham chiếu của nền tảng: chừa giao diện trên, cột nút phải và tên kênh/caption dưới. Đo toàn bộ dấu, viền, thẻ, nhãn và điểm chỉ cần đọc. Kiểm cả biên chủ thể, đường đi, điểm chạm và kết quả ở từng nhịp; không chỉ kiểm tâm vật đứng yên. Khi bị che, lia/bám/đổi neo hoặc chỉnh zoom đúng hành động, cho nền và giải phẫu phụ tràn bình thường; không đóng khung hay ép cả minh họa vào vùng an toàn.
- Mở **MP4 đã giải mã ở 360 × 640 với lớp che UI** và xem trước–tại–sau điểm chạm, đỉnh hiệu ứng, cận nhất, lúc lia xa nhất và khung giữ để đọc. Dùng thông số của mẫu ([mẫu Nhau thai V38](mau-nhau-thai-v38.md)) làm tham chiếu, không coi là cam kết mọi bố cục UI thiết bị giống nhau.
- Lập một bảng mốc khung dùng chung cho hình, chữ và tiếng. Với mỗi hiệu ứng, xác định điểm bắt đầu, điểm chạm hoặc khóa nét, và thời điểm tiếng tắt. Chọn ít họ âm theo chất liệu, ví dụ tiếp xúc mềm, swoosh, khóa nét, xung đi, tiếng vọng về và tiếng màn hình sáng. Các biến thể cùng họ có thể tạo nhịp đáp lại. Chừa chỗ lặng ngắn để âm chủ đạo nghe rõ.
- Có thể thử [nhạc nền bản 28](../assets/nhac-nen-v28-148bpm.flac) cho dựng nhanh và giữ tiếng động thành một đường phối riêng. Hạ nhạc quanh khung chạm, khóa nét và kết quả. Kiểm tra trên loa điện thoại hoặc bản mono, trong đó nghe được nhịp nền, từng hiệu ứng có điểm rơi rõ và không có clipping. [Phối âm theo mẫu](am-thanh-tham-chieu.md)

## Ví dụ từ bài siêu âm

Đầu dò chạm gel → sóng âm phát vào mô → tiếng vọng về đầu dò → tín hiệu điện theo dây về máy → máy dựng ảnh. Khi tách màn hình, cho bé duỗi và co chân trong hai ô từ cùng một trạng thái hoạt ảnh. Kiểm tra dây nối liền hai đầu và nhãn đổi đúng lúc đổi từ tiếng vọng sang tín hiệu. Tiếng xung và tiếng vọng trong clip là hiệu ứng minh họa. [FDA về cách siêu âm tạo ảnh](https://www.fda.gov/radiation-emitting-products/medical-imaging/ultrasound-imaging) · [RadiologyInfo về siêu âm sản khoa](https://www.radiologyinfo.org/en/info/obstetricus)
