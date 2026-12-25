---
name: character-design-pixel-art-y-khoa
description: Thiết kế và diễn hoạt nhân vật người cho video Pixel Art y khoa. Dùng Character Bible, thư viện góc, tư thế và biểu cảm cho phụ nữ Việt Nam 20–35 tuổi ở Hà Nội, với nét bán hiện thực trên lưới gốc 360 × 640.
---

# Character Design cho Pixel Art y khoa

Dùng [Audience & Character Direction](../audience-character-direction/SKILL.md) để chọn nhân vật và tình huống. Lấy lưới, độ tương phản và mức chi tiết từ [mẫu vòng tránh thai](../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md#hình-bìa-và-chữ) để khung có người nối mạch với mặt cắt. Dùng [Character Bible](references/character-bible.md) để chọn hồ sơ trước khi phác. Đối chiếu [ảnh uống nước](assets/mau-nhan-vat-uong-nuoc.png) cho góc nghiêng và điểm tì của ngón tay, [nhân vật siêu âm V22](../tao-video-pixel-art-y-khoa/assets/nhan-vat-tham-chieu-v22.png) cho góc ba phần tư, khối tóc, bóng da và nếp vải.

## Vẽ ở lưới gốc

- Khung dọc 9:16, lưới 360 × 640. Vẽ mảng tóc, mặt, cổ, vai, thân và tay thành khối rõ trước. Thêm mắt, khớp ngón tay và nếp vải sau khi đường bao đã đọc được. Dùng tọa độ nguyên và phóng 3× bằng nearest-neighbor khi ghép master 1080 × 1920.
- Dùng kiểu bán hiện thực có chi tiết, tỷ lệ người trưởng thành và nét mặt Việt Nam tự nhiên. Mắt cân đối, độ dài cổ và độ xuôi vai thay đổi theo tư thế thật. Giữ nét trong khoảng 1–2 ô gốc, dùng màu viền theo vật liệu. Lên bóng bằng mảng 3–5 sắc độ, cùng một hướng sáng và có cạnh pixel rõ. Dùng [palette chuẩn](assets/character-preset.json) để bắt đầu.
- Giữ màu nền dịu và dùng đạo cụ phục vụ hành động. Ở góc nghiêng, kiểm đường trán–mũi–môi–cằm thành một đường bao có khối. Ở góc ba phần tư, làm mắt xa hẹp hơn theo phối cảnh, giữ điểm nhìn của hai mắt trùng đích. Đặt cụm bóng liền ở dưới cằm, phần tóc khuất sáng, cổ áo và khuỷu tay. Đặt hiệu ứng hình trên lớp riêng với sprite nhân vật.

## Giữ nhân vật nhất quán qua các góc và tư thế

1. Chốt hồ sơ hiện có hoặc thêm hồ sơ mới vào Character Bible và preset. Ghi đặc điểm nhận diện, kiểu tóc, da, tỉ lệ và trang phục. Lấy các mốc mắt, tai, cằm, gáy và vai từ góc mẫu. Duyệt chính diện, 3/4 và nghiêng trước khi diễn hoạt.
2. Chọn biến thể từ [thư viện góc](assets/sprites/01-goc.png), [thư viện tư thế](assets/sprites/02-tu-the.png) và [thư viện biểu cảm](assets/sprites/03-bieu-cam.png). Dùng PNG trong thư mục `assets/sprites` để so dáng và màu. Dùng `character_art.py` để vẽ lại sprite ở điểm neo mới hoặc xuất thêm khung mẫu.
3. Khóa vai, khuỷu, cổ tay và điểm tì trên đạo cụ ở khung nghỉ, lúc tiếp xúc và khi rời. Xác định ngón cái, mặt lòng tay và phần ngón nằm sau vật. Vẽ lại phần tay và nét mặt thay đổi theo tư thế. Kết hợp lớp thân, tay phía xa, đạo cụ, ngón tay phía trước và phần đồ che khuất theo đúng chiều sâu.
4. Duyệt tư thế khó ở tốc độ thật và soi khung trước, tại, sau điểm chạm. Kiểm hình đầu, cổ và vai khi đổi góc. Kiểm bàn tay gắn đúng với cẳng tay và giữ cùng điểm cầm khi vật di chuyển. Giữ cùng nhận diện, palette và nét khi đổi video, trang phục hoặc góc máy.

## Kiểm bắt buộc

Chọn **khung đã được chốt hoặc được người dùng chỉ đích danh** làm chuẩn nhìn; ảnh kỹ thuật của thư viện chỉ là điểm xuất phát và đúng checksum không thay được so mặt/tóc/tỷ lệ/crop. Khi thay pose tay, ngắt lớp tay cũ và kiểm vai–khuỷu–cổ tay–ngón, bóng và điểm tì ở đủ ba khung; không vẽ đè cẳng tay lên sprite đã có tay. Dùng [bảng so cạnh và hồ sơ loader](../tao-video-pixel-art-y-khoa/references/cong-tham-chieu-va-bang-chung.md) để chặn lỗi lặp.

Trước motion, áp dụng [cổng chuẩn hình](../tao-video-pixel-art-y-khoa/references/chuan-hinh-truoc-dien-hoat.md). Chốt silhouette, giải phẫu, khớp, tỷ lệ và điểm tì ở mỗi dáng chính trên ảnh tĩnh, cả ở khung toàn và zoom cận. Không kéo giãn một cel để giả cử động. Nếu phần phụ không cần kể chuyện và hình khó chuẩn, crop theo mục tiêu diễn biến; không thêm chi thể chỉ để lấp khung. Kiểm cả chủ thể và điểm tiếp xúc trong vùng social-safe sau crop. Với biểu cảm có nguyên nhân rõ (ngửi mùi, đau, buồn nôn), vẽ các pose phân biệt được nguyên nhân–phản ứng–hậu quả, kiểm không nhầm với phản xạ khác khi tắt tiếng.

- [ ] Bản 1× có viền pixel sắc, nhóm bóng đọc được, khuôn mặt tự nhiên và tỷ lệ trưởng thành.
- [ ] Hai góc nghiêng và góc 3/4 khớp đường mắt, tai, cằm, cổ và vai. Các khung chính giữ nhất quán mặt, kiểu tóc và vóc dáng.
- [ ] Tay, khớp và điểm tiếp xúc đúng ở tư thế khó nhất. Lớp che của ngón, đồ vật và cơ thể đọc được ở 360 × 640.
- [ ] Với động tác uống, miệng ly chạm môi tại đúng nhịp, cổ tay theo điểm cầm và mặt nước nằm ngang khi ly nghiêng. So một khung trước, tại và sau lúc uống.
- [ ] Trang phục, biểu cảm và không gian hợp cảnh đời thường tại Hà Nội. So nét với ảnh chuẩn và bản đã duyệt gần nhất; kiểm thêm ở khung cận nhất của video.

Để dựng lại bộ mẫu, chạy `python scripts/character_art.py --out assets/sprites` từ thư mục skill bằng Python có Pillow. Mỗi sprite rời dùng PNG trong suốt trên lưới gốc. Bảng tổng hợp dùng để duyệt, còn biểu cảm và cử chỉ trong video lấy từ cùng hàm vẽ nhân vật.

## Khi không cần cả nhân vật

Nếu ý chính đọc rõ hơn khi chỉ thấy một vùng cơ thể có mặc áo, dùng đúng phần đó. Kiểm hình khối và phối cảnh ở khung tĩnh trước khi làm motion. Xem [bổ sung VID-PX về tài sản ngoài kho giải phẫu](../tao-video-pixel-art-y-khoa/references/bo-sung-vid-px-tu-cac-ban-da-duyet.md#khi-đề-tài-nằm-ngoài-kho-giải-phẫu-đã-chuẩn-hóa).
