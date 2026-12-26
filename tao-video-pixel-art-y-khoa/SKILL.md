---
name: tao-video-pixel-art-y-khoa
description: Dựng video pixel art dọc tiếng Việt cho sản phụ khoa, thai kỳ và hậu sản. Dùng Macro-to-Micro để giải thích cơ chế qua mặt cắt, nhiều cấp quan sát, chuyển động giải phẫu, chữ và âm thanh theo hành động. Mặc định không lồng tiếng.
---

# Video pixel art sản phụ khoa

Tạo một video giải thích bằng hành động nhìn thấy được. Mặc định dọc 1080 × 1920, 30 fps, chữ tiếng Việt. **Mặc định chỉ nhạc và hiệu ứng âm thanh, có thể hiểu nội dung khi tắt tiếng.** Đọc quy trình VieNeu khi người dùng yêu cầu lời đọc. [Giọng và phụ đề](references/giong-bac-va-phu-de.md)

**Khán giả cố định là phụ nữ Việt Nam 20–35 tuổi, sinh sống và làm việc tại Hà Nội.** Đọc [Audience & Character Direction](../audience-character-direction/SKILL.md) ngay từ lúc chọn ý tưởng. Dùng skill này để chốt tình huống, ngôn ngữ hình ảnh, nhân vật và bối cảnh, kể cả với bài mở bằng sơ đồ hoặc dụng cụ.

**Chuẩn mặc định là [Vòng tránh thai hoạt động thế nào?](references/mau-vong-tranh-thai.md).** Dùng [preset vòng tránh thai](assets/vong-tranh-thai-style.json) cho lưới hình, bảng màu, chữ và điểm xuất phát của bản phối. Mở bằng chủ thể dễ nhận ra, theo một điểm bám vào mặt cắt và cho thấy câu trả lời bằng một kết quả nhìn thấy được. Dựng một luồng hình liên tục khi cùng góc đã cho thấy cơ chế. Dùng hai ô cùng tỷ lệ khi khác biệt giữa hai trạng thái là phần cần giải thích. Chọn thời lượng, nhạc và mật độ theo hành động của từng bài.

## Thứ tự xử lý theo yêu cầu

**PRE-FLIGHT kho mẫu (bắt buộc trước khi vẽ hoặc sửa component).** Tra [thư viện tài sản](references/thu-vien-tai-san.md), registry và mã các bản đã chốt; mở hình/khung thực của mẫu đúng loại, xác minh canonical/variant. Lập bảng component → tên nhóm → đường dẫn/code/phiên bản/hash → cách dùng → proof. Nếu đã có mẫu phù hợp, dùng **đúng mã hoặc asset gốc và preset đã duyệt**, không tự vẽ lại hay đổi biến thể mặc định. Chỉ vẽ mới khi tìm thật sự không có mẫu phù hợp; ghi lý do và duyệt hình trước diễn hoạt. Mỗi lần feedback đổi component, chạy lại cổng này. [Cách kiểm kho và mẫu ghi bằng chứng](references/asset-first-preflight.md).

1. **Nội dung và kịch bản.** Từ tình huống quen thuộc với khán giả, chốt câu hỏi và kiểm cơ chế bằng nguồn y khoa. Dựa vào mẫu mặc định để viết mạch hình, chữ, điểm bám và cơ hội bắt nhịp. Với yêu cầu chỉ viết kịch bản hoặc đọc trước, bàn giao ở bước này. [Luồng nội dung](references/luong-noi-dung.md)
2. **Phân cảnh.** Với yêu cầu làm video, dùng [Camera & Shot Direction](../camera-shot-direction-pixel-art/SKILL.md) để chọn góc, cấp zoom, điểm neo và phần mỗi cú máy cần cho thấy. Dùng tên hành động để đánh dấu các khoảnh khắc trước khi gán số khung.
3. **Cổng duyệt hình tĩnh (bắt buộc trước khi khóa timeline).** Đọc [chuẩn hình trước diễn hoạt](references/chuan-hinh-truoc-dien-hoat.md). Tra mẫu đã chốt trước; hình mới phải có ảnh nguồn đối chiếu, hình tĩnh ở góc thường và khung cận nhất; với bối cảnh mới, kiểm phối cảnh từ đúng vị trí camera, không chỉ kiểu kiến trúc, ít nhất các tư thế chính ở đầu–tiếp xúc–kết quả. Không khóa timeline hoặc dựng clip khi hình sai tỷ lệ, méo, thiếu chi tiết hoặc không cùng phong cách Pixel. Sửa phần ảnh trước, kiểm lại ở cỡ điện thoại; hình đã chốt giữ nguyên. Đối với asset chủ đạo mới, chưa từng duyệt và khó tái sử dụng, ưu tiên gửi bảng duyệt hình trước khi sản xuất toàn clip.
4. **Khóa timeline dựng.** Dùng BGM người dùng đã chọn hoặc tạo bằng `chipgen` theo [hướng dẫn âm thanh](references/am-thanh-tham-chieu.md). Dùng [Rhythmic SFX](../rhythmic-sfx-pixel-art/SKILL.md) để lấy lưới nhịp từ bản nhạc sẽ dùng. Camera & Shot Direction biên dịch timeline với mốc hình, chữ, camera và tiếng chung. Chốt thời lượng ở bước này.
5. **Vẽ, thử chuyển động và phối.** Tra [thư viện tài sản dùng lại](references/thu-vien-tai-san.md) theo cấu trúc và hành động cần minh họa. Ghi tên component/phiên bản, đường dẫn và checksum của tài sản chính. Nếu người dùng chỉ định mẫu đã chốt, không tự vẽ bản khác; nếu thiếu nguồn, trình bày mẫu thay thế để duyệt trước khi dựng toàn bài. Dựng thử đoạn khó theo timeline trước, rồi vẽ toàn bộ cảnh, ghép chữ pixel và phối BGM/SFX. Dùng [quy trình vẽ từng khung](references/ve-chuyen-dong-tung-khung.md) khi cần đổi tư thế hoặc hình thể. Nếu sửa một mốc, cập nhật timeline để hình, camera và tiếng tiếp tục khớp.
6. **Xuất và kiểm PIX (bắt buộc).** Chạy [skill kiểm thử](../kiem-thu-video-pixel-art/SKILL.md) trên chính MP4. Sửa và xuất lại khi phát hiện lỗi về mạch hình, âm, camera, dấu hoặc vùng che social. PIX là bước QA của chính VID-PX, không tách subagent. Chỉ bàn giao đúng bản MP4 đã kiểm, có báo cáo hash và trạng thái từng nhóm; nếu phần nghe/xem phát liên tục không có công cụ, nêu rõ chưa kiểm thay vì đánh dấu đạt.

## Nguyên tắc cốt lõi — Macro-to-Micro Scientific Visualization

Bắt đầu với một hiện tượng quen thuộc nhìn thấy được. Đi vào đúng vị trí gây ra hiện tượng, mở mặt cắt và làm rõ từng quan hệ dẫn đến kết quả. Trước khi vẽ, mỗi lần đổi cấp quan sát phải có một điểm neo, một điều mới thấy được, một hành động giải thích và nguồn để đối chiếu. Dừng phóng sâu khi đã trả lời được câu hỏi. Áp dụng cùng cách này cho cơ thể, mô, tế bào, thiết bị và các cơ chế vật lý khi phù hợp. [Quy trình Macro-to-Micro và mẫu que thử thai](references/macro-to-micro.md)

Ở khung đầu, cho thấy chủ thể đi cùng tên gọi ngắn như trong mẫu vòng tránh thai. Trước khi chia cảnh, xác định thay đổi nào sẽ trả lời câu hỏi ngay trên hình. Với một cơ chế liền mạch, bám chủ thể trong cùng mặt cắt. Với một khác biệt cần đối chiếu, giữ hai trường hợp cùng góc, tỷ lệ và hướng chuyển động.

**Thử đề tài trước khi chia cảnh.** Chốt một câu trả lời và chọn khoảnh khắc mà người xem có thể nhìn thấy nguyên nhân tạo ra kết quả. Cho người xem thấy trạng thái ban đầu, hành động hoặc vấn đề xảy ra ở đâu, rồi điều thay đổi. Nếu cơ chế chủ yếu hiện ra qua lời giải thích, thử thu hẹp vào một tương tác dễ diễn bằng hình hoặc đề xuất đề tài khác. Sau đó ghi điểm neo, thay đổi và nhãn cho từng mặt cắt. [Cách lên luồng nội dung và kiểm một lượt xem](references/luong-noi-dung.md)

**Bàn giao kịch bản theo diễn biến.** Ghi mạch hình và chữ cần thiết, góc/cỡ cảnh, điểm neo zoom, hiệu ứng hình và các mốc hành động có thể bắt nhịp cho SFX và camera. Bản nội dung dùng tên hành động thay cho số giây, số khung hay vị trí phách. Ở khâu dựng, phân tích BGM đã chọn rồi chốt nhịp và thời lượng theo lưới nhạc, thứ tự cơ chế và thời gian cần để nhìn rõ hành động hoặc đọc chữ. [Mẫu bàn giao](references/luong-noi-dung.md#bàn-giao-kịch-bản-sang-dựng)

**Dùng siêu âm V22 khi cần dựng sóng, tiếng vọng hoặc nhịp chuyển động của thai.** Các cụm đạp và sóng của V22 minh họa cách phối cho động tác có nhịp tự nhiên. [Các mốc hình, camera và tiếng ở V22](references/chuan-san-xuat-sieu-am-que-thu.md#mốc-tham-chiếu-siêu-âm-v22)

**Dùng mẫu phôi làm tổ khi một cơ chế trong mặt cắt có nhiều bước nhỏ để dựng cao trào.** Đánh dấu từng hành động trước khi gán tiếng, tăng mật độ qua các cụm, cho máy tiến ở mốc cần nhìn rõ rồi giữ hình kết quả. Đọc mẫu này khi dựng phân chia tế bào, đổi trạng thái theo cụm hoặc cần giữ nhãn bám cấu trúc qua cú zoom. [Mẫu phôi làm tổ](references/mau-phoi-lam-to.md)

**Dùng [Thai ngoài tử cung V05](references/mau-thai-ngoai-tu-cung.md) khi minh họa biến chứng.** Tham chiếu cách bám nơi bắt đầu, làm rõ hệ quả và giữ câu chỉ dẫn đủ lâu để đọc.

**Dùng [Character Design cho Pixel Art y khoa](../character-design-pixel-art-y-khoa/SKILL.md) khi cảnh có người.** Chọn hồ sơ và bối cảnh theo Audience & Character Direction. So nhận diện ở bìa, ở khung cận nhất và lúc tay chạm đạo cụ. [Mẫu tạo hình và tư thế](references/ve-chuyen-dong-tung-khung.md#tạo-hình-người-lớn-theo-siêu-âm-v22)

## Sản xuất từ video mẫu

Dùng [Cách tinh trùng gặp trứng V11](references/mau-tinh-trung-gap-trung-v11.md) khi cần nối đường đi giữa các mốc giải phẫu hoặc tăng nhịp theo nhiều cú tiếp xúc. Dùng [Ngày có kinh V9](references/mau-ngay-co-kinh-v9.md) khi cần phân biệt mô và dòng chảy bằng chuyển động, đường chỉ và nhịp giảm mật độ. Hai hồ sơ có video gốc, timeline, cue âm và giới hạn áp dụng của từng mẫu.

- Dùng mẫu vòng tránh thai làm điểm xuất phát và ưu tiên video cụ thể người dùng chỉ định cho bài mới. Khi cần một kỹ thuật riêng, tra [bản đồ năm mẫu](references/ngu-phap-video-mau.md) trong thư mục **Video mẫu phân tích**. Dùng [quy trình từ mẫu đến bản xuất](references/san-xuat-tu-video-mau.md) và dựng tài sản nguyên bản cho từng bài.
- So bản đầy đủ có tiếng, rồi xem từng khung quanh cú chạm, mở mặt cắt, tua hoặc đổi trạng thái bằng [soi-khung-hinh.py](scripts/soi-khung-hinh.py). Ghi chuyển động, lớp che và điểm âm thanh rơi. Đối chiếu bìa, cỡ chữ và vùng đăng với [mẫu vòng tránh thai](references/mau-vong-tranh-thai.md#hình-bìa-và-chữ).
- Xác minh thông tin và quan hệ giải phẫu bằng nguồn y khoa phù hợp trước khi vẽ. Nếu dùng tuần thai hoặc dòng thời gian giả định, ghi rõ đây là minh họa. Chọn một cơ chế, một dấu mốc nhìn thấy được ở đầu và một thay đổi đủ rõ để làm câu chốt.

Với nhân vật chủ đạo, tạo hình/giải phẫu mới hoặc lỗi hình lặp, khóa [mẫu nhìn thấy và hồ sơ bằng chứng](references/cong-tham-chieu-va-bang-chung.md) trước full render: nguồn thực đóng băng, so cạnh frame hero từ renderer, wide/cận/360 UI và bảng pose khi có người. Không lấy sprite kỹ thuật hoặc file chưa chốt làm mẫu thay thế. Kiểm thực tế lại trên MP4 ở bước PIX.

Áp dụng [quy chuẩn hình, hiệu ứng và âm thanh](references/quy-chuan-hinh-va-nhip.md) để chọn kiểu zoom, giữ bố cục chữ và đặt tiếng động cùng số khung với hình.

Khi cần chọn góc, thiết kế một cú bám theo đường dẫn hoặc khớp hai cảnh, dùng skill bổ trợ [Camera & Shot Direction](../camera-shot-direction-pixel-art/SKILL.md) nếu đã cài. Lập shot list và xuất timeline dùng chung trước khi dựng. Giữ quy trình vẽ và phối âm của bộ này khi áp dụng camera.

Ngay ở storyboard, tìm hành động đáng nhấn và khoảng cần giữ để đọc hình. Với hành động lặp tự nhiên, chia cụm mở, nghỉ và đáp để tạo một câu nhịp. Với chuyển động liên tục hoặc biểu cảm, nhấn tại điểm đổi trạng thái hoặc đi qua một ngưỡng. Dùng chung mốc hình, tiếng trụ và đích camera khi cú máy làm rõ hành động. [Cụm nhịp của mẫu vòng tránh thai](references/mau-vong-tranh-thai.md) · [Rhythmic Sound Design](../rhythmic-sfx-pixel-art/SKILL.md)

## Dựng chuyển động rồi mới dựng cả clip

1. **Chốt động tác và góc nhìn.** Mở ngay bằng hành động, dấu hiệu, hoặc kết quả cần giải thích. Có thể tua về trước nếu thứ tự thời gian là phần quan trọng của cơ chế. Với Macro-to-Micro, giữ một điểm bám xuyên từ vật ban đầu vào mặt cắt. Ghi điểm bắt đầu, bộ phận dẫn chuyển động, chỗ tiếp xúc hoặc đi qua và trạng thái sau đó.
2. **Tách lớp và vẽ chuyển động từng khung.** Tách nền, mô ổn định, bộ phận chuyển động và lớp che trước/sau. Khi động tác làm đổi hình thể, áp dụng [quy trình vẽ từng khung với Astra Pixel Art và Pixel Art](references/ve-chuyen-dong-tung-khung.md). Duyệt đường bao, chuỗi khớp và lớp che ở các tư thế chính trước khi vẽ khung trung gian. Với thai nhi, giữ tỷ lệ bào thai, da đầu gần như trơn hoặc tóc tơ rất ít, nét mặt Á Đông nhẹ nếu phù hợp. Bối cảnh trời dùng xanh dịu và mây trắng ngà khi hợp bố cục.
3. **Dựng thử riêng động tác khó nhất.** Xem chuyển động ở tốc độ phát và soi từng khung quanh điểm tiếp xúc. Bộ phận dẫn đi trước, các phần liên quan theo sau và dừng có đà. Khung nhìn phải cho thấy nguyên nhân, điểm tiếp xúc và kết quả. Sửa tư thế, điểm bám hoặc thứ tự lớp ngay nếu ảnh chỉ trượt, vật xuyên hình hay sợi dây đổi đầu. Tiếp tục dựng toàn clip sau khi chuyển động chính đọc được bằng hình.
4. **Dùng cùng một diễn biến cho tua và phát chậm.** Ghi lại trạng thái đầu và cuối, cho chuyển động về đúng điểm trước hành động rồi chạy lại ở tốc độ chậm. Đọc lại chuỗi hình vẽ theo tốc độ mới. Tính camera và đường dẫn ở từng thời điểm xuất rồi làm tròn ở bước vẽ. [Hàm ánh xạ thời gian](scripts/thoi_gian_phat_lai.py) dùng lại được cho các cảnh tính theo khung. Vệt quét, biểu tượng tua và tiếng tua nhấn vào lúc nhịp thay đổi. Xem ví dụ cụ thể trong [bản đồ năm mẫu](references/ngu-phap-video-mau.md).
5. **Giữ một góc khi cơ chế vẫn xảy ra ở cùng chỗ.** Mở phần mô đúng vị trí và giữ các mốc giải phẫu xuyên qua cú zoom hoặc quét. Với sợi dây, giữ hai đầu gắn đúng chỗ và cho lớp trước/sau đổi khi vật đi qua vòng. Dùng một cú chuyển khi cần đổi hẳn tỷ lệ hoặc góc nhìn để diễn biến dễ thấy hơn.

## Chữ, âm và kiểm bản xuất

- Áp dụng [chuẩn chữ VID-PX](references/chuan-chu-vid-px.md) trước render và trên MP4 cuối: khóa Nunito, kiểm glyph tiếng Việt và khoảng hở.
- Bìa mở với tựa chính vàng trên thẻ đen bo nhẹ, căn giữa như mẫu vòng tránh thai. Câu hỏi hoặc dòng định loại vào ở nhấn sau nếu cần. Đặt nhãn cạnh từng cấu trúc khi nó tham gia hành động. Chừa 15% mỗi lề ngang cho cả dấu, viền và thẻ, tức x = 162–918 ở master. So bìa, khung zoom và vùng che khi đăng.
- **Vùng an toàn social áp dụng cho cả chữ và hành động chính.** Giữ chủ thể, điểm chạm/đích và phần hiệu ứng giúp hiểu cơ chế ngoài lớp UI che. Lia, bám hoặc đổi điểm neo camera đúng nhịp để thấy trọn hành động; nền và phần giải phẫu phụ được tràn mép, không thu nhỏ cả cảnh. Rà trên MP4 đã xuất với vùng che Reels/TikTok ở [quy chuẩn hình và nhịp](references/quy-chuan-hinh-va-nhip.md#chữ-và-nhịp-nghe).
- Chú thích thường dùng đen viền trắng. Nhãn phụ nhỏ hơn có thể dùng vàng viền đen. Chỉ dùng thẻ nền khi tiêu đề hoặc thông tin rất quan trọng cần thêm tương phản. Đặt chú thích ở khoảng trống và dùng đường chỉ trắng viền đen bám vào đúng điểm. [Bảng màu và công cụ chữ](references/quy-chuan-hinh-va-nhip.md#chữ-và-nhịp-nghe)
- Dựng hình trên lưới 360 × 640, phóng nguyên 3× bằng nearest-neighbor. Ghép lớp chữ Nunito sau camera ở master bằng `render_vong_tranh_thai_label` hoặc `--vong-tranh-thai-style`. Dùng lưới chữ 2 px và viền 3–4 px ở master. Chữ nhỏ giảm độ đậm theo cỡ sau khi vừa chiều ngang. [Cấu hình bìa, hình và chữ](references/mau-vong-tranh-thai.md#hình-bìa-và-chữ)
- So riêng dấu tiếng Việt ở cỡ pixel gốc và trên bản nén rộng 360 px. Dùng mẫu trong [nhật ký lỗi hình và chữ](references/nhat-ky-loi.md) để kiểm lại các lỗi đã gặp trước khi xuất.
- Chọn nhạc nền theo nhịp mẫu. Dùng chung bảng mốc theo khung cho hình và tiếng. Có thể dùng [công cụ tạo nhạc và tiếng động](scripts/phoi-hieu-ung.py) rồi chỉnh từng stem. Ưu tiên điểm chạm, mở lát cắt, bắt đầu tua và kết quả hiện ra. Chừa khoảng thở cho nhạc. [Cách phối không lời](references/am-thanh-tham-chieu.md)
- Xuất MP4 H.264, yuv420p, AAC, faststart. Chạy [checklist kiểm thử bản xuất](../kiem-thu-video-pixel-art/SKILL.md) cho hình ảnh, âm thanh, hiệu ứng và chữ trên chính MP4. Xem có tiếng và tắt tiếng ở 360 × 640, rồi kiểm lại những đoạn đã sửa trước khi bàn giao.
- **Tua thời gian có diễn biến:** Nếu người xem cần biết bao lâu, hiện ngày với mốc tính ghi rõ và tăng theo thứ tự; nếu không có ích hoặc không có căn cứ, dùng icon/vệt thay cho số. Chủ thể tiếp tục thay đổi khi tua. [Mẫu tua nhanh](assets/thu-vien/tua-nhanh-pixel/README.md) mặc định nằm trên trái; chọn góc an toàn khác khi bố cục cần, không cố định dưới trái cho mọi bài. [Chọn kiểu tua](references/chon-tua-va-lop-giai-phau.md#chọn-kiểu-tua).

## Bổ sung từ các bản duyệt gần đây

Đọc [bổ sung VID-PX](references/bo-sung-vid-px-tu-cac-ban-da-duyet.md) khi dựng bộ phận chưa có mẫu, chọn phong cách chữ theo Ngày rụng trứng V13, hoặc cần khớp đường viền giữa cảnh ngoài và mặt cắt. Tài liệu này bổ sung kinh nghiệm, không thay bộ mẫu và preset hiện có.

### Mẫu thêm: Vì sao ngực căng tức khi có thai? V21

Xem [video và timeline V21](references/mau-nguc-cang-tuc-khi-co-thai-v21.md) khi cần thử khung cận có áo trước khi vào mặt cắt, hoặc đồng bộ sao, tiếng và phản ứng zoom của **cả góc nhìn** mà vẫn giữ chữ ổn định. Mẫu này bổ sung trường hợp mới, không thay các mẫu hiện tại.

### Mẫu thêm: Rút ra ngoài / Sao vẫn có thai? V13

Xem [mã dựng V13 đã duyệt](examples/ma-dung-da-luu/rut-ra-ngoai-v13/README.md) khi cần dùng khối pixel trừu tượng, bám vệt dịch từ trước đến sau chuyển động, hoặc phối một cú zoom với nhiều điểm âm mạnh–nhẹ. Đây là mẫu bổ sung, không đổi preset mặc định.

Nền tăng điểm pixel: [BG 05–08 và biến thể BG 04](references/thu-vien-tai-san.md#thư-viện-bg). Giữ nền cũ nếu đề bài chưa chỉ định đổi.

### Mẫu thêm: Nấm âm đạo phát triển thế nào? V15

Dùng [mẫu V15 đã duyệt](references/mau-nam-am-dao-v15.md) khi cần tách chồi theo điểm tiếp xúc, lùi máy cùng một điểm neo hoặc hạ cụm kết mà không che hình. Có [component RGBA gọi trực tiếp](assets/thu-vien/nam-am-dao-v15/README.md); không đổi mẫu mặc định.

**Phom tử cung – cổ tử cung – âm đạo chính diện:** Với cảnh mới **ngoài chuyển dạ**, dùng [phom nghỉ V6 đã duyệt](references/mau-mat-cat-tu-cung-am-dao-nghi.md), `nhom("tu-cung-am-dao-nghi").mat_cat()`: có lỗ ngoài hẹp vẫn thông và nếp ngang chỉ bám thành âm đạo. Dùng mask đúng phạm vi (ÂĐ riêng hoặc đường thông CTC–ÂĐ khi đúng cơ chế). Dùng cùng neo khi lia/zoom và giữ thuốc/thiết bị âm đạo dưới CTC. Không dùng phom này cho cảnh giãn CTC hoặc góc khác. Tái dựng bản lưu vẫn gọi khóa gốc `tu-cung-am-dao-v15` để giữ đúng hình cũ. Tách lớp mô, dụng cụ, chất dịch và hiệu ứng; so vị trí, điểm tì và đường đi ở [các mẫu giải phẫu đã chốt](references/chon-tua-va-lop-giai-phau.md#tái-dùng-lớp-giải-phẫu-và-vật-liệu).

**Vỉ/viên đặt, POP–nghỉ–vút và tác động tại chỗ:** Tra [mã lớp và âm thanh Viên đặt V16](assets/thu-vien/vien-dat-am-dao-v16/README.md), ghép bộ phận dùng lại trên [phom CTC hẹp](references/mau-mat-cat-tu-cung-am-dao-nghi.md) cho cảnh mới cùng góc; không dùng phom cũ của video kỹ thuật V16.

**Mỏ vịt, tái dùng lớp giữ điểm chạm; giọt máu có khối:** Tra [thư viện các mẫu V17](references/thu-vien-tai-san.md#các-mẫu-v17-bổ-sung) nếu đề bài liên quan. Chọn bản đối chiếu theo nội dung, không thay mặc định cho tất cả video.

**Thai ngoài tử cung V20:** đọc [mẫu cùng mặt cắt](references/mau-thai-ngoai-tu-cung-v20.md) khi cần khóa cùng điểm chạm qua nhiều nhịp zoom, phân biệt mô lành/mô tổn thương hoặc dựng khe rách rồi dòng rỉ. Bổ sung cho V05, không đổi mặc định.

**Nếu chỉ sửa tiếng:** làm qua [luồng âm thanh tách khỏi hình](references/luong-am-thanh-vid-px.md). Tra [thư viện nhạc nền](assets/thu-vien/nhac-nen/README.md) và [thư viện sound effect đã dùng](assets/thu-vien/sound-effect/README.md) riêng; giữ hình, mốc hành động và phần phối không được yêu cầu đổi.

## Mẫu đã bổ sung 18–21/12

- [Năm bài học 18/12 đã duyệt](assets/thu-vien/mau-da-duyet-18-12/VID-PX-5-mau-18-12.md): nhịp bóc vỉ, camera và lớp dịch, nối tua tới tim, giọt rỉ và chữ. Không áp số nhịp của một bài sang mọi bài.
- [Mặt cắt nghỉ V6](references/mau-mat-cat-tu-cung-am-dao-nghi.md): giữ dáng V3, lỗ ngoài CTC hẹp, nếp ngang thành âm đạo; lớp, mask và neo đồng bộ theo khóa `tu-cung-am-dao-nghi`. Giữ nguyên V15 lịch sử.
- [Rà soát 21/12](references/ra-soat-21-12.md): kinh nghiệm chọn mẫu và kiểm trước/sau render; chỉ đưa tài sản đã chốt vào mặc định.
- [Video và mã nguồn đã lưu](references/video-va-ma-nguon-ban-luu.md): tra MP4 và mã dựng tổng đúng phiên bản trước khi tái dùng cả bài; phân biệt bản duyệt, bản tạm và mã chưa xác minh.

### Câu hành động trước khi chốt hiệu ứng

Chọn một biến đổi vật lý giải thích câu hỏi; cho thấy trạng thái trước, tác động và phản ứng trên chính mô/đạo cụ, rồi hậu quả. Dùng [định tuyến hành động–Foley–camera](../rhythmic-sfx-pixel-art/references/hanh-dong-va-sfx.md) khi thiết kế đoạn thử, không yêu cầu mỗi clip phải có mọi loại hiệu ứng. Học cách dàn nhịp từ tham chiếu, không sao chép nhạc/SFX; giữ mẫu hình và âm đã duyệt. Sửa hình sai giải phẫu/tỷ lệ trước khi thêm âm hoặc rung.

### Cổng hành động–âm–camera và khung an toàn (26/12)
Áp dụng [bài học V11 đã chốt](references/bai-hoc-v11-hanh-dong-am-camera.md): cơ chế và motion/contour đúng trước FX; nhịp theo hành động, selective hit/tail, camera có neo, bbox cả vùng hoạt động + chi liền kề trong safe; kiểm actual decoded proof. Tra asset thật trước khi vẽ. Không mặc định số lượng cue/seed của một video.
