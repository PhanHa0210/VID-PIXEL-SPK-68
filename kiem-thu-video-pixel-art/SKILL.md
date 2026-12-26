---
name: kiem-thu-video-pixel-art
description: Kiểm thử MP4 9:16 của bộ video pixel art sản phụ khoa trước khi bàn giao. Dùng khi cần kiểm hình và giải phẫu, SFX và BGM, hiệu ứng và camera theo nhạc, chữ tiếng Việt và vùng che Reels/TikTok. Ghi đạt, cần sửa hoặc chưa kiểm theo từng mục.
---

# PIX · Kiểm thử video Pixel Art trước khi bàn giao

PIX là cổng kiểm duyệt nội bộ của VID-PX, bắt buộc cho mọi phiên bản. Đọc [quy trình và báo cáo PIX](references/pix-quy-trinh.md) và [chuẩn chữ](../tao-video-pixel-art-y-khoa/references/chuan-chu-vid-px.md). Kiểm đúng tài sản và nguồn trước render, sau đó kiểm chính MP4; không giao là bản đạt nếu còn lỗi chặn. Dùng script cổng để xác minh hash MP4, định dạng, full decode và đủ báo cáo; không xem script như đánh giá thị giác tự động.

Dùng **MP4 vừa xuất**, kịch bản đã chốt, timeline và các stem/báo cáo phối nếu có. Dùng [mẫu vòng tránh thai](../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md) để so khung mở, khả năng theo dõi mặt cắt khi tắt tiếng và độ rõ của cụm kết. Lấy khung trực tiếp từ MP4 để thấy lỗi nén. Khi sửa hẹp, so đoạn sửa, hai cảnh liền kề và những phần phải giữ với bản trước. Nếu chỉ đổi âm, chép nguyên luồng hình rồi so frame/stream; nếu chỉ đổi chữ, kiểm cả AAC giữ nguyên khi brief yêu cầu.

## Hình ảnh

- [ ] Với hình chủ đạo mới/đổi đáng kể/lỗi tái phát, đọc [hồ sơ mẫu và bằng chứng trước render](../tao-video-pixel-art-y-khoa/references/cong-tham-chieu-va-bang-chung.md), rồi so cả frame MP4 thật: đầu, điểm đổi pose và cận nhất ở 360, đối chiếu ảnh chốt ở cùng tỷ lệ. Cần sửa/chưa kiểm nếu còn chi thừa, nguồn bị thay hoặc hash hình/manifest không khớp. Proof tĩnh và kỹ thuật PASS không xác nhận thấy chuyển động/nghe đã đạt.

- [ ] Đối chiếu bảng kiểm hình tĩnh ở [cổng chuẩn hình](../tao-video-pixel-art-y-khoa/references/chuan-hinh-truoc-dien-hoat.md), đặc biệt asset mới và tư thế khó. Nếu chưa có bằng chứng hoặc hình không đạt, chặn xuất; technical decode không thay cho duyệt hình. Với bối cảnh mới, kiểm phối cảnh tại vị trí camera và vật che, không chỉ chất liệu hoặc màu; đánh dấu riêng nếu hình tham chiếu chưa đạt góc nhìn. Phủ overlay social lên cả hoạt ảnh chủ đạo, không chỉ chữ.

- [ ] Đối chiếu với [Audience & Character Direction](../audience-character-direction/SKILL.md). Kiểm tình huống mở và câu chữ phù hợp khán giả. Nếu có nhân vật, so bìa, tư thế khó nhất và khung cận ở 360 × 640 để kiểm nét người Việt, tỷ lệ trưởng thành, tóc và quần áo nhất quán, biểu cảm tự nhiên và bối cảnh đúng công năng.
- [ ] Với cảnh có người, kiểm riêng các khung trước, tại và sau điểm tiếp xúc. So dáng, mắt, các cụm bóng và lớp che giữa tay với đạo cụ theo [Character Design cho Pixel Art y khoa](../character-design-pixel-art-y-khoa/SKILL.md).
- [ ] Xem trọn một lượt tắt tiếng ở 360 × 640. Nhận ra hiện tượng ở đầu, hiểu nguyên nhân–kết quả qua hình và thấy kết quả ở cuối. Ở các cảnh so sánh, kiểm điểm xuất phát, góc, tỷ lệ và thứ tự chuyển động giữa hai bên. Xem kết quả đủ lâu để phân biệt, ví dụ nhìn thấy vật bơi ra khỏi cửa ống, trong khi nhóm đối chiếu còn nằm trong ống.
- [ ] Đối chiếu các bước người xem dễ hiểu nhầm với kịch bản và nguồn đang dùng. Xem vị trí mô, lớp trước/sau, hướng đi và đích của đường chỉ. Đọc ký hiệu minh họa như hạt hay ánh sáng trong ngữ cảnh, tránh để chúng trông như một cấu trúc giải phẫu có thật.
- [ ] So khung trước, đúng lúc và sau điểm chạm hoặc đổi lớp. Xem ở tốc độ phát để bắt tư thế giật, kéo giãn, vật đi xuyên mô, viền mờ hoặc pixel lấp lánh khi camera di chuyển. Kiểm cả đoạn tĩnh để thấy khung nào cần giữ cho người xem kịp đọc.
- [ ] Với preset mặc định, kiểm hình phóng 3× từ lưới 360 × 640, cạnh pixel rõ và lớp mô tách nhau bằng mảng sáng tối. So khung bìa ở cỡ điện thoại. Chủ thể và tựa vàng trên thẻ đen phải đọc được ngay, với khoảng hở rõ giữa chữ và hình. [Chuẩn hình, bìa và chữ](../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md#hình-bìa-và-chữ)
- [ ] Với video biến chứng có chỉ dẫn cấp cứu, kiểm trình tự và vị trí của hậu quả theo nguồn y khoa đã chọn. Xem câu chỉ dẫn trọn vẹn trên bản xuất trong đúng ngữ cảnh, kể cả lúc máy lùi hoặc chuyển cảnh. [Mẫu thai ngoài tử cung V05](../tao-video-pixel-art-y-khoa/references/mau-thai-ngoai-tu-cung.md)

### So giải phẫu ở cả cảnh rộng và cảnh cận

- [ ] Lấy một khung rộng và một khung cận cho từng cấu trúc quan trọng hoặc dễ nhận nhầm. Đối chiếu hình dáng, vị trí hai bên, chỗ nối, lỗ mở và phần bị che với hình giải phẫu có nguồn. So lại từng điểm sau cú zoom hay đổi mặt cắt. Ghi riêng chỗ minh họa có chủ đích giản lược.
- [ ] Với sơ đồ tử cung và phần phụ, lần hai vòi trứng từ góc trên tử cung đến đầu loa. Đầu loa có lỗ mở và tua hướng gần buồng trứng. Hình phải phân biệt rõ đầu loa và buồng trứng để người xem thấy đúng đường noãn đi vào vòi. So cả hai bên ở khung mở và khung lùi cuối. [Giải phẫu vòi trứng, NCI SEER](https://training.seer.cancer.gov/anatomy/reproductive/female/tract.html)

## Âm thanh

- [ ] Đối chiếu tiếng trụ với frame hình trên timeline và báo cáo phối. Với cụm lặp, kiểm số nhấn, khoảng nghỉ và cú cuối. Kiểm dữ kiện khoa học vẫn đúng nếu nhịp dựng thay đổi.
- [ ] Nghe bản MP4 ở mức loa điện thoại. Nghe lại cụm dày nhất và điểm nối cảnh, rồi đối chiếu với BGM riêng hoặc stem SFX nếu cần. BGM giữ được nhịp, tiếng trụ nghe ra được, tiếng phụ nhường chỗ. Kiểm các tiếng trùng nhau, chói gắt, cắt đuôi hoặc lặp đơn điệu. Kiểm mono nếu dùng pan để phân biệt hai ô.
- [ ] Đo true peak và mức âm sau mã hóa AAC. So với mục tiêu phối của dự án. Nếu bản phối phải ép limiter mạnh hoặc âm bị dồn, chỉnh cue, gain hoặc stem gây lỗi rồi đo lại. Ghi rõ phần nghe chủ quan chưa kiểm được nếu chỉ có đồng hồ đo hay dữ liệu timeline.

## Hiệu ứng và camera

- [ ] Qua mỗi chuyển cảnh, nhận ra đối tượng đang theo, điểm bám và thông tin vừa lộ. Cú zoom tới đúng điểm cần xem. Xem thêm các khung đầu và cuối của cú nối để tìm tình trạng dừng dư, cắt sớm, mất hướng hoặc đổi cỡ đột ngột.
- [ ] Với đoạn kết có nhãn và các bước zoom, kiểm người xem nhìn thấy đúng kết quả trước cú lùi rồi đọc được nhãn khi điểm chỉ đã tới đích. Nếu thao tác gây hậu quả ở một khe/điểm nhỏ, kiểm chính khung người xem thấy nguồn rồi mới đánh giá cú lùi. Nếu dùng hai ô, kiểm cả kết quả hiện rõ ở từng bên trước khi rời cảnh.
- [ ] Kiểm một câu nhịp hoàn chỉnh. Mỗi tiếng pop có hành động hoặc thay đổi nhìn được, mỗi cú máy có điểm dừng và lý do. Khi mở hai ô, so cỡ camera ở từng mốc chung. Kiểm máy đã ổn định vào lúc người xem so sánh kết quả. Dùng số khung trên timeline để phân biệt khoảng đứng có chủ đích với khoảng trống do mốc dựng bị lệch.
- [ ] Khi có tua, phôi/mô/vật phải tiếp tục thay đổi trên hình. Kiểm sau cú khóa: nếu có số ngày, mốc tính giữ rõ và số không nhảy ngược; đừng đánh đồng khoảng chờ trước rụng trứng với số ngày từ rụng trứng. Nếu chỉ cần biết thời gian trôi, không chèn số đoán.
- [ ] Với cảnh đối chiếu, xác nhận cùng góc, tỷ lệ và chiều chuyển động. Sau nhịp chốt, phải thấy rõ vật đã đi qua đâu và phần còn lại nằm ở đâu. Nếu dùng vòng khoanh, đường chỉ và chữ ở kết, kiểm đúng thứ tự và để người xem kịp nhìn đích trước cú máy cuối.
- [ ] Với cao trào gồm nhiều bước trong cùng mặt cắt, lấy khung trước, trong và sau từng cụm. Đếm trạng thái hoàn tất khi nhãn tương ứng xuất hiện. Đối chiếu tiếng trụ với khung bắt đầu hành động và xem lại điểm giữ hình sau nhịp chốt. [Mẫu phôi làm tổ](../tao-video-pixel-art-y-khoa/references/mau-phoi-lam-to.md)
- [ ] Ở các cảnh nhiều lớp, kiểm hiệu ứng trang trí không che phần giải thích, không khiến chuyển động nhìn như rung máy ngẫu nhiên. So âm và hình cùng đoạn quanh chuyển lớp, tracking, macro zoom và chữ xuất hiện.

## Chữ và vùng đăng

- [ ] Kiểm hộp chữ đã render, gồm dấu tiếng Việt và viền. Toàn bộ chữ nằm trong lề ngang 15% mỗi bên của dự án. Dùng vùng che dự kiến của Reels và TikTok để kiểm tựa, chú thích và thông tin cần đọc. Thử thêm bản cắt phù hợp khi brief có yêu cầu.
- [ ] So các hộp chữ ở khung đông chữ nhất, đầu/cuối hiệu ứng chữ và mức zoom lớn nhất. Dấu trên và dấu dưới tách rõ. Các dòng tách nhau và có khoảng hở với hình đang diễn hoạt. Nhãn phụ có thứ bậc, đường chỉ mảnh, đầu chỉ bám đúng vật qua các khung.
- [ ] Trên MP4 đã giải mã rộng 360 px, phủ UI dự kiến của từng nơi đăng; kiểm **chữ và hành động chính** cả trước, đỉnh và sau mỗi cú zoom/lắc, không chỉ khung tĩnh. Nền/phần giải phẫu phụ được tràn. Giữ chữ ở khoảng trống, đầu đường chỉ bám đúng mô và không cắt chữ; nhãn phải đủ đọc từ mốc nó giải thích đến khi người xem thấy kết quả.
- [ ] Với Nunito ở cỡ nhỏ, soi riêng nét mảnh và phần viền tương phản sau nén. Tựa có thẻ phải xét toàn bộ kích thước của thẻ. Khi zoom giữ nhãn, kiểm lại đầu chỉ và hộp chữ ở mỗi đích máy. [Mẫu vòng tránh thai nội tiết](../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md)
- [ ] Đọc từng dòng ở 360 px. Dùng tương phản theo quy tắc dự án, tránh chữ vàng viền trắng. Nhãn hai ô phải xác định được hai trường hợp. Kiểm thời gian đủ để đọc câu chính và không có nhãn biến mất trước lúc nó giúp hiểu hình.

## Chạy kiểm và ghi kết quả

Hai mốc đối chiếu thêm cho cảnh có điểm bám và cue dồn là [Cách tinh trùng gặp trứng V11](../tao-video-pixel-art-y-khoa/references/mau-tinh-trung-gap-trung-v11.md) và [Ngày có kinh V9](../tao-video-pixel-art-y-khoa/references/mau-ngay-co-kinh-v9.md). Kiểm cả khung ngay trước và tại mốc đổi nhãn, khung máy tới đích và đoạn giữ sau đó. Với máy theo một con hoặc một giọt, kiểm các đối tượng còn lại và hướng di chuyển ở cỡ điện thoại. So cue với AAC giải mã, kiểm đo mono và true peak. Ghi riêng nếu đã rà chuỗi khung và đo âm nhưng chưa xem/nghe phát liên tục.

1. Kiểm định dạng theo brief. Với bản mặc định, MP4 H.264, yuv420p và AAC, dọc 1080 × 1920 ở 30 fps. Đối chiếu số khung và có luồng âm với timeline. Dùng [kiểm bản xuất](../camera-shot-direction-pixel-art/scripts/kiem-tra-ban-xuat.py) với MP4, timeline và bảng khung đích. Dùng [soi từng khung](../tao-video-pixel-art-y-khoa/scripts/soi-khung-hinh.py) khi cần nhìn theo chuỗi liên tiếp.
2. Dùng [kiểm vùng che](../tao-video-pixel-art-y-khoa/scripts/kiem-tra-crop.py) với chính MP4 đó và thời điểm có chữ nhiều nhất, cú zoom lớn nhất và kết quả hiện ra. Đo bản phối trên MP4 bằng FFmpeg `-map 0:a:0 -af ebur128=peak=true -f null -`. Rà `performance.json` nếu đã dùng [Rhythmic SFX](../rhythmic-sfx-pixel-art/SKILL.md).
3. Ghi **Đạt**, **Cần sửa** hoặc **Chưa kiểm** cho mỗi nhóm. Khi chưa đạt, ghi thời điểm/khung gây lỗi, thay đổi cần làm và cách kiểm lại. Nếu thay nhịp, kiểm lại cả hình, camera và âm tại đoạn đó. Nếu thay chữ, kiểm lại khoảng hở, dấu và vùng che trên MP4 mới. Đánh dấu bản đạt khi mọi mục áp dụng đã được kiểm và lỗi cần sửa đã được xử lý.

## Kiểm chốt trên điện thoại

So sub trắng viền đen với chuẩn Ngày rụng trứng V13; không để thẻ xanh lọt vào phụ đề. Kiểm các khung tiếp xúc, đường bao ở trước/trong/sau khi mở lớp, và dáng thay đổi khi khóa cam. Xem [bổ sung VID-PX](../tao-video-pixel-art-y-khoa/references/bo-sung-vid-px-tu-cac-ban-da-duyet.md).

## Cổng cuối PIX

Sau mọi sửa đổi, chạy [pix_gate.py](scripts/pix_gate.py) trên MP4 cuối với report mới (cách dùng ở [quy trình PIX](references/pix-quy-trinh.md)). Ghi trạng thái và bằng chứng thật từng nhóm. Không coi ảnh preview, thông số đo âm hay một vài frame là đã xem/nghe trọn video.

## Kiểm hit chủ đích và đà chuyển động

Đối với các hit khóa (chạm/ép/tách/nhả/giọt/đến đích) đã khai báo, kiểm cùng timeline **độ lệch onset âm và frame biến đổi ≤ 2 frame**; đà trước và đuôi sau được ghi riêng, không tính là lệch. Đo trên bản âm đã giải mã và soi frame trước–lúc–sau; xem khoảng thở, reaction/tail, tính liên tục của landmark, chữ/vùng UI ở đỉnh máy. Có thể dùng [kiểm cue hành động](../rhythmic-sfx-pixel-art/scripts/kiem-tra-cue-hanh-dong.py) với WAV bus độc lập để so RMS hit/bed; chỉ áp ngưỡng nổi cho hit quan trọng, không ép tiếng thấm nhỏ thành hit to. Đây là bằng chứng bổ sung cho PIX, không thay review thẩm mỹ, nghe hay xem phát liên tục. [Hướng dẫn](../rhythmic-sfx-pixel-art/references/hanh-dong-va-sfx.md).

## Cổng bổ sung V11 · social vùng hoạt động
Render proof có TikTok/Reels overlay, đo all-frame projected bbox/mask vùng mô hoặc vật thể đang thay đổi cùng chi tiết liền kề quan trọng, chữ HUD và motion cue. Không coi tâm neo nằm trong safe là đủ. Chỉnh lại camera khi box vượt, kiểm actual decoded thật. Tham chiếu [bằng chứng V11](../tao-video-pixel-art-y-khoa/references/bai-hoc-v11-hanh-dong-am-camera.md). Subjective playback/listening không tự PASS khi mới kiểm độ dài/peak.
