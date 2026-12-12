# Kỹ thuật tham chiếu từ siêu âm và que thử thai

Dùng các ví dụ dưới đây khi bài mới có sóng, tín hiệu, thấm hút hoặc cần đối chiếu hai mẫu. Bắt đầu quy trình sản xuất và chọn thẩm mỹ từ [mẫu vòng tránh thai](mau-vong-tranh-thai.md).

## Mốc tham chiếu siêu âm V22

Bản **Máy siêu âm thấy bé thế nào? V22** là mẫu cho xung sóng, tiếng đáp và cụm cử động của thai. Dùng [bài vòng tránh thai](mau-vong-tranh-thai.md) cho nhịp dựng và bố cục chung của cả video. V22 có 406 khung ở 30 fps, dài **13,53 giây**, dùng **Adventure 142 BPM**, seed **663611**. [Video siêu âm V22](../assets/mau-sieu-am-v22.mp4) · [Timeline](../assets/mau-sieu-am-v22-timeline.json)

| Mốc V22 | Hình, âm và camera cần học |
|---|---|
| 0–89 khung | Thấy đầu dò chạm trước. Cú hút khóa đúng điểm tiếp xúc, có tiếng chạm, lướt và chụp gọn, sau đó mở lát cắt. |
| 89–190 khung | Sóng đi có một tiếng chính rồi ba nhấn đáp. Sóng về có nhịp mở riêng, sau đó dồn về đầu dò với âm vọng khác màu tiếng đi. Giữ hướng chuyển động đọc được. |
| 190–279 khung | Camera theo điểm tín hiệu tới máy. Khóa điểm đến ở cổng, đồng bộ các bước quét và tiếng màn hình mở. |
| 279–406 khung | Hai ô cho thấy cùng một cú đạp. Cụm đầu ở khung 317 và 330. Cụm sau dồn ở 355, 361, 368, 374 và 380. Mỗi cú có tiếng bật, tiếng lướt và một bước tiến camera nhẹ. |

Tham khảo cách phân cụm và chỗ nghỉ ngắn của V22 khi hoạt ảnh có sóng, tín hiệu hoặc nhiều động tác lặp. Chọn số nhấn theo vật đang làm gì. Khi cơ chế cần thêm thời gian để thấy kết quả, giữ hình đủ lâu và cho nhạc cùng hiệu ứng tiếp tục dẫn nhịp.

## Dựng cụm nhịp cho bài mới

- **Thiết kế cụm trước khi thêm SFX.** Ở V22, sóng đi rơi vào các khung 89, 101, 108, 114. Ba nhấn đáp đi cùng hướng và cùng họ tiếng. Sóng về dùng họ tiếng khác, với hai nhịp thưa rồi ba nhịp sít ở 177, 181, 184. Hình cho thấy rõ đà đi hoặc về ngay cả khi tắt tiếng.
- **Cho người xem đoán nhịp rồi đổi mật độ.** Cụm đạp V22 đi hai cú cách một phách, để trống một phách rồi đạp năm cú cách nửa phách. Cú cuối rõ nhất. Có thể dùng **1 + 3** hoặc **2 + 3** nếu vừa thời lượng và cơ chế. Ở bước sinh học chỉ xảy ra một lần, dùng các trạng thái liền nhau có thật để tạo câu, như chạm → truyền qua các điểm → hiện kết quả.
- **Đặt hình, lực âm và góc máy vào cùng diễn biến.** Mỗi hit ghi thay đổi nhìn thấy được, âm trụ và đích máy nếu có. Với động tác tạo lực như đạp, camera có thể tiến vài nấc liên tục về cùng điểm bám và giữ cỡ đã tới trong khoảng nghỉ. Với dòng chảy hoặc sóng, giữ một cú tracking liền mạch để các nhấn trên đường dễ đọc. Chỗ cần đọc thông tin giữ khung yên.
- **Rà một cụm ở tốc độ đăng.** Xem riêng đoạn 3–5 giây có tiếng và tắt tiếng trước khi dựng cả bài. Nghe ở mức loa điện thoại và thử gõ theo các tiếng trụ. So khung trước, tại, sau nhấn để kiểm thay đổi hình, điểm camera tới và khoảng thở. Với BGM mới, lấy phách từ bản đã cắt đầu và chọn tiết tấu dựa trên cơ chế. Adventure 142 BPM là mốc đối chiếu về cảm giác của V22.

[Shot list và cú máy 2 + 5 chạy được](../../camera-shot-direction-pixel-art/examples/sieu-am-beat/kick-push-shot-list.json) · [Các họ âm và quy trình phối](../../rhythmic-sfx-pixel-art/references/quy-trinh.md)

## Từ brief tới bản xuất

| Bước | Việc cần chốt |
|---|---|
| Câu hỏi và nguồn | Viết một câu hỏi, một chuỗi nguyên nhân–kết quả và một kết luận ngắn đúng giới hạn của phép đo. Chọn nguồn trên đúng cấu trúc, cơ chế hoặc mẫu thiết bị minh họa. Chốt phần cần cho thấy ở khung đầu, ví dụ nhãn **Nước tiểu** ở cốc ngay khi cốc xuất hiện. |
| Kịch bản và góc máy | Ghi mạch hình, chữ cần thiết, điểm neo, điều mới lộ ở mỗi cấp và cơ hội để hình, tiếng, camera bắt nhịp. Dùng tên hành động để gọi mốc. [Bàn giao kịch bản](luong-noi-dung.md#bàn-giao-kịch-bản-sang-dựng) |
| Timeline dựng | Sau khi có BGM, gán mốc hình vào lưới nhạc. Lập shot list với điểm chạm, đường đi, khung máy khóa vào điểm neo và lúc đổi lớp. Ghi `scale_reveals` cho các cấp có dữ kiện mới. Giữ dấu mốc, chiều chuyển động và kích thước nhìn thấy của vật giữa hai phía của cú cắt. |
| Hình và chữ | Vẽ lớp che, cấu trúc và chuyển động ở lưới gốc. Chú thích đen viền trắng, nhãn phụ nhỏ có thể vàng viền đen. Dùng đường chỉ trắng viền đen và giữ chữ ngoài vùng diễn hoạt. Dành thẻ nền cho tựa hoặc thông tin rất quan trọng. Soi dấu ở 360 px. |
| Nhịp và âm | Chọn BGM trước rồi chốt `motion_phrases` theo lưới nhạc. Tạo các cụm khác âm sắc cho chạm, đường đi, chuyển lớp và kết quả. Chấm cùng mốc cho tiếng trụ, hoạt ảnh chính và điểm máy cần tới. Kiểm độ rõ của cụm dày nhất trên bản xuất. |
| Kiểm bản đăng | So khung trước và sau cú chuyển cùng phần hiện kết quả. Xem một lượt tắt tiếng để hiểu cơ chế, một lượt có tiếng để xem nhấn có ăn hình, rồi kiểm vùng che và dấu tiếng Việt ở 360 × 640. Nếu có vòng lặp, so cả chữ, vật phụ, cỡ cảnh và vị trí vật ở khung cuối/đầu. |

## Hai mẫu vận dụng

- **Máy siêu âm thấy bé thế nào.** Giữ cỡ và điểm chạm của đầu dò khi mở lát cắt. Đặt nhãn da, mỡ dưới da và buồng ối ở phần thoáng, trỏ đúng lớp hoặc khoang. Cho sóng đi xuống và sóng phản xạ có hướng, hình và tiếng đáp riêng. Khi sang tín hiệu điện, lia theo đường dây tới màn hình liền mạch. Hai ô cuối dùng cùng khung tư thế của bé, với cú máy chung cho cả hai ô. [FDA về nguyên tắc tạo ảnh siêu âm](https://www.fda.gov/radiation-emitting-products/medical-imaging/ultrasound-imaging)
- **Vì sao que thử thai hiện hai vạch.** Đặt nhãn cốc nước tiểu từ khung đầu. Giữ chiều đầu nhúng → vùng thuốc thử → T → C xuyên qua các mức zoom. Dùng hai ô có và không có hCG để chỉ ra điều kiện hạt màu bị giữ tại T. Ô có hCG được nhấn nhẹ trên chính dải T đỏ. Ô còn lại giữ T ở trạng thái không màu. C kiểm tra que đã chạy. T hiện trong lần thử hợp lệ cho thấy phát hiện hCG, gợi ý có thể có thai. [Hồ sơ kỹ thuật que thử hCG](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210341.pdf#page=7) · [FDA về que thử thai tại nhà](https://www.fda.gov/medical-devices/home-use-tests/pregnancy)

## Công cụ dùng chung

- [Camera và shot list](../../camera-shot-direction-pixel-art/SKILL.md) biên dịch mốc quay, cấp zoom và cụm chuyển động.
- [Rhythmic SFX](../../rhythmic-sfx-pixel-art/SKILL.md) dùng chung timeline để đặt âm, áp nhạc theo nhịp phân tích và đo bản phối.
- [Nhật ký lỗi](nhat-ky-loi.md) ghi các lỗi tái diễn cần soi lại trước khi bàn giao.
