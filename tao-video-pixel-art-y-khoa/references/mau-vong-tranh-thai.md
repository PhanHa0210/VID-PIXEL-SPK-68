# Mẫu chuẩn Vòng tránh thai hoạt động thế nào?

Bản tham chiếu mặc định cho video sản phụ khoa mới. Video mẫu dài 19 giây, 9:16, 30 fps, Adventure 142 BPM, chỉ nhạc và SFX. Chọn BPM, mật độ và thời lượng của bài mới sau khi xác định cơ chế và thời gian cần để xem. [MP4 đã đăng](../assets/mau-vong-tranh-thai.mp4) · [Timeline theo khung](../assets/mau-vong-tranh-thai-timeline.json) · [Preset hình, chữ và phối âm](../assets/vong-tranh-thai-style.json)

Lấy hình tử cung, tinh trùng và hiệu ứng rời từ [thư viện tài sản dùng lại](thu-vien-tai-san.md).

## Từ hiện tượng đến kết quả nhìn thấy

| Đoạn trong mẫu | Cách vận dụng ở video khác |
|---|---|
| **0–1,7 giây** · Tựa vàng trên thẻ đen bo nhẹ có mặt cùng vòng ở khung 0. Câu hỏi vào ở khung 13 và dòng định loại ở khung 32. | Đọc được đối tượng trong khung mở. Chọn nhấn cho các dòng thật sự cần. Dùng thẻ nền cho phần chính của tựa, chừa khoảng hở cho câu hỏi và nhãn phụ. |
| **1,7–7,6 giây** · Tiến tới vòng, chỉ hormone và chất nhầy. Máy theo cùng mặt cắt xuống cổ tử cung. Tinh trùng vào theo cụm một rồi bốn ở khung 146, 158, 165, 171 và 177. | Gắn mỗi cú zoom với một chi tiết mới và giữ điểm bám từ cảnh trước. Đặt tên đúng lớp mô hoặc vật liệu. Chọn nhịp từ số lần hành động có thể nhìn thấy, rồi canh nhịp khi dựng. |
| **7,6–15,6 giây** · Hai ô mở ở khung 228. Tên trường hợp đặt dưới mỗi ô, nhãn cấu trúc ở phía trên. Hai ô tiến cùng tỷ lệ. Ba nhấn cùng lúc ở khung 355, 361 và 368. Nhóm trái thấy vượt qua lối ra ở khung 406. | So ở cùng góc, tỷ lệ, chiều đi và điểm xuất phát khi cơ chế cần đối chiếu. Giữ cả hai kết quả đủ lâu để thấy vật đi qua hoặc còn lại ở đâu. Giữ chữ đứng yên, đường chỉ bám khi vật hoặc máy chuyển động. |
| **15,6–19 giây** · Máy lùi từ khung 469. Vòng khoanh, đường chỉ và chú thích lần lượt vào ở khung 501, 507 và 513 bằng ba tiếng nhặt vàng. Ba cú zoom nhỏ tới đích ở khung 523, 529 và 536 trên cùng nhóm tinh trùng. | Nối chuyển động còn lại với cú đổi cảnh, dành khoảng giữ cho kết quả mới đọc được. Dùng cụm chốt để dẫn mắt từ đối tượng đến nhãn rồi tiến vào chi tiết. Chọn số nhấn theo thông tin trong bài. |

“Không vào được” chỉ vào nhóm trong hình minh họa. Kết luận chuyên môn của bài là vòng nội tiết làm đặc chất nhầy cổ tử cung, khiến tinh trùng khó đi qua. Những hạt sáng quanh vòng biểu thị hormone được giải phóng. Đối chiếu cơ chế và đường đi của vật với nguồn của từng đề tài. [WHO](https://www.who.int/news-room/fact-sheets/detail/intrauterine-devices)

## Hình, bìa và chữ

- Vẽ trên lưới 360 × 640 và phóng nearest-neighbor 3×. Dùng nền xanh ngọc nhạt và vùng sáng kem cho sơ đồ, mô hồng với bóng mận và cụm vân nhỏ theo khối. Dùng tương phản màu để chủ thể, thành mô và lòng ống tách nhau ở cỡ điện thoại. Giữ họ màu và hướng sáng khi chuyển cỡ. Vẽ lại tư thế hoặc hình thể đang đổi trên từng khung chuyển động. [Preset bảng màu](../assets/vong-tranh-thai-style.json) · [Cách vẽ từng khung](ve-chuyen-dong-tung-khung.md)
- Cho chủ thể và tựa chính đọc được ngay ở khung đầu. Với bố cục chính giữa như mẫu, đặt tựa vàng trên thẻ đen bo nhẹ ở khoảng y = 345 px của master. Câu hỏi trắng viền đen có thể vào nhịp kế, dòng định loại nhỏ hơn nếu cần. So hộp chữ thật với chủ thể trước khi chốt bìa, dùng khung mở đủ khoảng hở làm ảnh bìa.
- Dựng Nunito trên lớp riêng ở master, lưới chữ 2 px. Chữ nhỏ có nét nhẹ hơn, viền 3 px cho nhãn nhỏ và 4 px cho chữ lớn. Nhãn thường đen viền trắng, đổi sang trắng viền đen khi nền cần thêm tương phản. Dùng lõi trắng viền đen cho đường chỉ. Chừa 15% mỗi lề ngang cho cả dấu, viền và thẻ. [Công cụ chữ](../scripts/chu_pixel.py)

```text
python scripts/chu_pixel.py tua.png "Vòng tránh thai" --vong-tranh-thai-style --role title
python scripts/chu_pixel.py cau-hoi.png "hoạt động thế nào?" --vong-tranh-thai-style --role question
python scripts/chu_pixel.py nhan.png "Chất nhầy" --vong-tranh-thai-style --role label
```

Dùng `render_vong_tranh_thai_label` nếu ghép trực tiếp trong renderer. Cỡ và chiều ngang tính trên master 1080 px. Ảnh trả về bao gồm cả viền và thẻ. Dùng `load_vong_tranh_thai_style()` để đọc bảng màu, vai trò chữ và điểm xuất phát của bản phối.

## Xây câu nhịp và dẫn mắt

- Bản kịch bản ghi câu hỏi, thứ tự nguyên nhân–kết quả, nhãn cần đọc, điểm neo của máy và các cụm hành động có thể bắt nhịp. Khóa số khung khi dựng theo BGM thật. [Bàn giao kịch bản](luong-noi-dung.md#bàn-giao-kịch-bản-sang-dựng)
- Ở bản mẫu, tiếng pop vào theo cụm tinh trùng xuất hiện, rồi hai bên cùng đáp ba nhịp để thấy bên nào vượt qua. Chọn âm trụ theo chất liệu và dùng biến thể cùng họ cho các lượt đáp. Ở kết đoạn, nhịp khoanh → đường chỉ → chữ dùng ba tiếng nhặt vàng, cú máy tiếp tục tiến từng nấc về cùng đối tượng. Chọn kiểu nhấn tương ứng với hành động mới. [Camera & Shot Direction](../../camera-shot-direction-pixel-art/SKILL.md) · [Rhythmic SFX](../../rhythmic-sfx-pixel-art/SKILL.md)
- Đọc preset audio nếu đề tài hợp chất nhạc Adventure, C, 142 BPM, seed 663611. Mẫu giảm kênh giai điệu xuống 28%, giữ bass và trống rõ. Bản AAC đo được −15 LUFS và −1,9 dBTP. Đây là mốc nghe và cân mức cho bản phối mới. [Quy trình nhạc và hiệu ứng](am-thanh-tham-chieu.md)
- Kiểm khung đầu, bước vào mặt cắt, khung cận nhất, kết quả ở từng ô và cú chốt. So khoảng hở với chữ, vùng che Reels/TikTok và cả vật chính ở 360 px. Đối chiếu tiếng trụ với `performance.json`, kiểm AAC và nghe ở tốc độ thật. [Checklist kiểm thử](../../kiem-thu-video-pixel-art/SKILL.md)
