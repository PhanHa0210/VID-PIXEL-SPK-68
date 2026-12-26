# Vẽ chuyển động giải phẫu từng khung

Áp dụng khi động tác làm đổi hình thể, như gập chân, xoay cổ, nắm tay hoặc ép mô. Duyệt dáng, đường nối và lớp che ở các tư thế chính trước khi lên màu, thêm camera và dựng tiếng.

Lấy [preset vòng tránh thai](../assets/vong-tranh-thai-style.json) làm điểm xuất phát khi vẽ. Dựng trên lưới 360 × 640, đặt mảng sáng và bóng theo khối, rồi thêm viền màu mận và cụm vân đi theo mô. So độ rõ của vật chính, thành mô và lòng ống ở [khung mở và mặt cắt của mẫu](mau-vong-tranh-thai.md#hình-bìa-và-chữ) trước khi vẽ chuỗi chuyển động.

Khi người dùng đã chọn tạo hình, lấy chính hình đó làm bản gốc. Khóa những vùng đã duyệt như khuôn mặt, màu da và dáng tổng thể. Vẽ lại các phần thực sự đổi thế và dựng phần khuất phía sau từ nét, mảng màu và góc nhìn của hình gốc. Dùng hai repo làm tài liệu về quy trình vẽ và kiểm khung.

## Tạo hình người lớn theo siêu âm V22

Chọn vai trò, vóc dáng, tóc, trang phục và biểu cảm theo [Audience & Character Direction](../../audience-character-direction/SKILL.md#đạo-diễn-nhân-vật). Dùng [Character Design cho Pixel Art y khoa](../../character-design-pixel-art-y-khoa/SKILL.md) cho ảnh góc nghiêng, tham chiếu V22 và bộ khung tư thế có thể tái sử dụng.

- Phác đầu, cằm, cổ và vai theo góc ba phần tư. Cho mắt gần và mắt xa khác bề rộng theo góc nhìn. Dùng vài pixel có chủ đích cho mí, tròng mắt, sống mũi và miệng. Nét mặt trưởng thành vẫn cần đọc được ở trung cảnh.
- Giữ cụm sáng tối rộng và liền trên tóc, má và nếp vải. Đặt vùng tối nhất ở mái tóc và các chỗ bị che. Viền da và vải có sắc độ gần màu chất liệu. Cổ áo đi theo khối vai và độ võng của vải. Màu và kiểu áo có thể thay theo bối cảnh.
- Chốt hình nghỉ, hình giữa động tác và hình biểu cảm rõ nhất. Nếu dùng lại tài sản đã duyệt, giữ các cụm tóc, mũi và má làm mốc nhận diện, rồi vẽ lại mí, miệng, cổ và phần nếp vải đổi thế. Xoay nhẹ nguyên khối đầu quanh gốc cổ khi cần, nối cổ với vai và dùng nearest-neighbor khi lấy mẫu.
- So tư thế ở lưới gốc, bản rộng 360 px và khung zoom gần nhất. Kiểm tròng mắt và khóe miệng, đường nối cằm–cổ–vai, viền sót từ nền cũ và khoảng cách từ tóc tới tựa.

## Công cụ vẽ

- **Astra Pixel Art** (`astra-pixel-art` từ PixelSkill) dùng để vẽ và ghép các lớp tại độ phân giải gốc. Đọc `references/api.md` trong skill. Dùng `scripts/pixelart.py` để vẽ đường bao, mảng màu và lớp che bằng tọa độ pixel. Xuất PNG trong suốt ở 1×; xem bản phóng nguyên lần để sửa cụm pixel. Cảnh bãi biển trong poster cho thấy cách dùng mảng màu lớn, đường biên rõ và một bảng màu chung qua nhiều lớp. [PixelSkill và cảnh mẫu](https://github.com/Shanghaitech-DataTech/PixelSkill)
- **Pixel Art** (`pixel-art` của junyudev) dùng cách vẽ theo ô cho biểu tượng nhỏ và cách dựng dáng cho nhân vật. Đọc `reference/large.md` để phác khớp, nhóm các vùng da liền nhau và sửa từng ô nhỏ ở mặt, bàn tay, gối và bàn chân. Dùng `tools/contact.py` để so các tư thế ở 1× và 3×. Có thể kiểm vùng màu hữu hạn qua `tools/grid.py text` rồi `grid.py render`. Tự chọn tỷ lệ, nguồn sáng và màu theo video mẫu của dự án, dùng tỷ lệ thai nhi khi vẽ thai nhi. [Pixel Art](https://github.com/junyudev/pixel-art)
- Chạy hai skill bằng Python. `astra-pixel-art` chỉ cần Python chuẩn. `pixel-art` cần Pillow, NumPy và SciPy. Trong dự án Windows này có thể chạy bằng `.pixel-drawing-runtime/Scripts/python.exe`. Khi chuyển máy, tạo lại môi trường với `python -m venv .pixel-drawing-runtime` và cài ba gói bằng pip trong môi trường đó.

## Khóa dáng và vẽ liên tục qua khớp

1. Chốt góc nhìn, khung vẽ gốc, bảng màu có tên, màu viền, nguồn sáng và tỷ lệ. Đánh dấu gốc đặt hình, chuỗi khớp và thứ tự lớp. Với chân, phác đủ **hông → đùi → gối → cẳng chân → cổ chân → bàn chân**. Vẽ cả đường đi của phần khuất để biết nó sẽ lộ ra ở đâu.
2. Vẽ đường bao của tư thế nghỉ, giữa động tác, ở biên độ lớn nhất và khi trở về. Kiểm trước bằng một màu phẳng. Gập và duỗi phải đọc được từ thay đổi góc giữa đùi và cẳng chân. Kiểm chiều dài từng đoạn trên bản phác, bề dày hai phía khớp trên hình vẽ, và hình bàn chân ở đầu chuyển động. Phối cảnh thay đổi thì vẽ lại phần thu ngắn và phần bị che.
3. Vẽ lại **toàn bộ chuỗi khớp đang đổi thế** trên cùng lưới pixel ở từng khung thay đổi. Dùng một đường biên liên tục cho các vùng da liền nhau. Chỉ thêm nét trong ở ranh giới thật sự chồng lớp hoặc ở nếp gập. Vẽ cả phần dự kiến khuất rồi đặt lớp gần lên trên để mép khớp liền và phần lộ ra đúng tư thế. Giữ lớp thân, mặt hoặc tóc ổn định nếu chúng đứng yên. Tránh cắt và ghép bàn chân từ một ảnh gốc, kéo giãn sprite hay viền từng đoạn da như khớp rời.
4. Lên bóng theo toàn bộ khối dưới một nguồn sáng. Sửa mặt, tay và các khớp trong từng vùng nhỏ ở kích thước gốc. Từng nhóm pixel phải diễn tả rõ cạnh, nếp gập hoặc mặt nhận sáng. Giữ nguyên bảng màu, điểm đặt và vùng cắt khi xuất chuỗi PNG. Phóng nearest-neighbor khi cần xem hoặc đưa vào khung lớn.

## Duyệt chuyển động trước khi ráp

- Trước tiên so các tư thế chính cạnh nhau và soi đoạn gập–duỗi từng khung ở 1× lẫn khi phóng. Kiểm gối có nối với đùi, cổ chân có nối đúng bàn chân, lớp trước/sau có hợp lý và màu không nhấp nháy. Dùng hình phác đánh dấu khớp để truy nguồn lỗi nếu đường bao nhìn giống bị kéo.
- Xem một vòng chuyển động tại tốc độ thật trên nền đơn, camera đứng yên. Nếu tư thế nghỉ hoặc cực đại nhìn dị, sửa bản vẽ ở tư thế đó trước khi thêm hình trung gian. Nếu phần gập chỉ đọc được nhờ đường vẽ chỉ khớp, sửa đường bao và thứ tự lớp.
- Xuất 30 fps. Bảng thời gian ghi rõ mỗi khung lấy hình vẽ nào. Có thể giữ một hình qua nhiều khung nếu nhịp tự nhiên. Thêm hình vẽ trung gian khi động tác nhảy cóc. Tua và phát chậm đọc lại cùng chuỗi.
- Với hai ô minh họa cùng một hành động, ví dụ bé và ảnh siêu âm, dùng chung số khung, thứ tự tư thế và điểm đổi hướng. Kiểm phần chuyển động nằm trọn vùng nhìn ở cả hai ô. Thêm tiếng động ở điểm chạm hoặc kết quả khi động tác đã đọc được bằng hình.

## Thử câu chuyển động theo cơ chế, không nhồi FX

Cho đoạn thử camera đứng yên để kiểm vật chính có **thay đổi trạng thái thực** (co, trượt, tách, dòng chảy, thấm), phản ứng đúng vị trí và kết quả đọc được; sau đó mới thêm lớp vệt, hạt, dư âm và camera. Reaction thứ cấp có thể trễ vài khung theo vật liệu, các hạt lệch pha rồi lắng; đừng cho tất cả bật/camera nảy cùng lúc. Giữ mask, liên kết và tỷ lệ giải phẫu trong giai đoạn cực đại; hình động lực là minh họa, không bịa cơ chế. [Câu hành động–âm và camera](../../rhythmic-sfx-pixel-art/references/hanh-dong-va-sfx.md).

## Mô mềm/thay đổi cục bộ đã chốt V11
[Source V11](../examples/ma-dung-da-luu/ngon-tay-be-v11/README.md) dùng mask Signed Distance cục bộ 5 ray/4 khe, hạt tế bào chỉ ở phần web thực sự mất (distal→proximal), rim theo bờ lùi và distal flex 5 độc lập với gốc giữ nguyên. Đây là ví dụ dựa đúng sinh học, không ép thực thể khác làm thế. Kiểm bám neo, silhouette nối, khe mở, texture theo mô và projected bbox cả vùng hoạt động.
