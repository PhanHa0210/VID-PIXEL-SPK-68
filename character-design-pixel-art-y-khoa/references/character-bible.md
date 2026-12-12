# Character Bible

## Chuẩn chung

Người Việt trưởng thành sống ở Hà Nội. Gương mặt mềm, mắt cân đối, tóc đen hoặc nâu đen với mảng sáng tiết chế. Đặt khối đầu, gáy, cơ cổ, xương đòn và trục vai trước chi tiết. Từ ảnh chuẩn, học đường bao góc nghiêng, búi thấp bất đối xứng và bàn tay ôm ly. Từ V22, học mắt nhìn theo điểm chú ý, mảng tóc có khối, bóng ấm ở má và dưới cằm, nếp áo theo vai và khuỷu. Dùng màu viền riêng của da, tóc và vải. [Ảnh chuẩn góc nghiêng](../assets/mau-nhan-vat-uong-nuoc.png) · [Mẫu siêu âm V22](../../tao-video-pixel-art-y-khoa/assets/nhan-vat-tham-chieu-v22.png)

## Hồ sơ có thể tái sử dụng

| Hồ sơ trong preset | Nhận diện và hình thể | Trang phục, biểu cảm và hành động |
|---|---|---|
| Linh · `young` | Trưởng thành trẻ, mặt mềm, tóc đen nâu rẽ lệch, búi thấp, dáng vai thả lỏng. | Áo thun tím dịu hoặc đồ ở nhà khi dùng thuốc. Bình tĩnh, hơi tập trung lúc đưa thuốc vào miệng, khép mí khi uống. |
| Mai · `pregnant` | Mặt tròn nhẹ, tóc đen búi thấp. Bụng biểu hiện theo giai đoạn của câu chuyện, giữ cân bằng giữa hông và chân khi đứng. | Đồ bầu xanh ngọc, tay thả tự nhiên hoặc đỡ bụng. Dùng dáng ngồi/lưng có chỗ tựa trong phòng khám. |
| An · `postpartum` | Mặt mềm, tóc nâu đen buộc thấp. Dáng người và eo theo thời điểm hậu sản cụ thể. | Áo hồng đất hoặc đồ ở nhà. Bế con bằng điểm đỡ ở tay gần đầu, gáy và lưng. Giữ cổ tay ở tư thế nâng đỡ tự nhiên. |
| Hà · `clinician` | Mặt dài nhẹ, tóc đen rẽ lệch, buộc gọn. Trục vai ngay, hơi ngả người khi nhìn dụng cụ. | Áo phòng khám kem sáng trên lớp áo xanh xám. Dáng lắng nghe hoặc tập trung khi cầm thiết bị. |

Hai góc nghiêng giữ cùng dải tóc, góc cằm và vị trí tai. Góc 3/4 làm hẹp nửa mặt phía xa, giữ mắt phía xa nhỏ vừa phải theo phối cảnh. Khi đổi đồ, giữ gương mặt, kiểu tóc và tỉ lệ đầu–vai của nhân vật đã chọn. Khi thêm hồ sơ, ghi thay đổi về nhận diện vào bảng và chọn palette từ [preset](../assets/character-preset.json).

## Thư viện và tư thế chính

- [Góc nhìn](../assets/sprites/01-goc.png) có chính diện, nghiêng trái và phải, 3/4 trái và phải, bán thân và toàn thân. PNG rời dùng cùng mốc trên khung 360 × 640.
- [Tư thế](../assets/sprites/02-tu-the.png) có cầm thuốc, uống nước, cầm que thử, cầm điện thoại, đứng, đi, ngồi khám, nằm khám và bế con. Các PNG tư thế là khung chính. Với một thao tác mới, nối các khung bằng chuyển động của khớp và vẽ lại cấu trúc bàn tay ở các điểm tiếp xúc.
- [Biểu cảm](../assets/sprites/03-bieu-cam.png) có bình tĩnh, tập trung, chớp mắt, mỉm cười nhẹ và băn khoăn. Chuyển động biểu cảm bắt đầu từ mí mắt, chân mày và khóe môi, giữ hình nhận diện qua các khung.

Khi cầm thuốc, dùng ngón cái đối diện đầu ngón trỏ. Khi cầm ly, giữ cổ tay thẳng theo hướng chịu lực và vẽ các ngón trước/sau ly. Khi nghiêng ly, giữ mặt nước nằm ngang theo trọng lực. Khi cầm que thử hoặc điện thoại, dùng lực kẹp phù hợp kích thước vật và nhìn thấy được phần người xem cần đọc.
