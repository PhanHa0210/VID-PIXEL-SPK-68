---
name: rhythmic-sfx-pixel-art
description: Phân tích BGM thật, tạo thư viện và phối SFX theo nhịp cho video khoa học pixel art 8-bit/16-bit của dự án. Dùng khi cần beat sync, cụm hiệu ứng, cao độ theo tông nhạc, nhiều bản phối để duyệt hoặc lưu lại bản phối đã duyệt. Chỉ phối BGM và SFX.
---

# Rhythmic Sound Design & Beat Synchronization

Chạy cục bộ bằng Python, NumPy, SciPy, FFmpeg, Node, Chipgen và sfx-tool. Giữ chung bảng sự kiện với skill Camera & Shot Direction. Âm thanh của cơ chế là minh họa, chọn chất liệu và tiết tấu để người xem đọc được hành động.

Dùng [Vòng tránh thai hoạt động thế nào?](../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md#xây-câu-nhịp-và-dẫn-mắt) làm mốc nghe mặc định. Dùng âm trụ dễ nhận ra qua các lần lặp, âm đáp dày dần và điểm chốt rõ. Chọn các điểm đặt âm từ hành động thật trong cảnh, như lượt xuất hiện, lượt vượt qua hoặc cụm khoanh → đường chỉ → chữ. Khi chọn nhạc, thử điểm xuất phát trong [preset vòng tránh thai](../tao-video-pixel-art-y-khoa/assets/vong-tranh-thai-style.json) cùng SFX của bài mới.

Với hai hành động đối đáp xảy ra đồng thời, đặt tiếng trụ và tiếng đáp ở cùng mốc hình. Dùng khác chất âm hoặc pan nhẹ để phân vai, rồi kiểm mono. Chọn biến thể cùng họ cho chuỗi khoanh → đường chỉ → chữ. Dùng tiếng khác cho đà máy và nối phần đuôi của hành động với cú chuyển sau khoảng giữ kết quả. [Mốc tiếng trụ, tiếng đáp và tiếng chốt](../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md#xây-câu-nhịp-và-dẫn-mắt)

Với biến chứng cần nhịp tăng dần, tách các tiếng theo ba vai là dồn căng, nhấn tại khung đổi trạng thái và tiếng đáp của hậu quả. Chừa không gian nghe và đọc ở câu chỉ dẫn cấp cứu. [Mẫu thai ngoài tử cung V05](../tao-video-pixel-art-y-khoa/references/mau-thai-ngoai-tu-cung.md)

1. **Phân tích BGM sẽ dùng.** Đọc BPM, pha đầu, dãy beat, onset phân dải, ứng viên phách đầu ô nhịp, tông và cấu trúc năng lượng. Kiểm BPM nửa hoặc gấp đôi và tông tương đối khi độ tin cậy thấp. Với nhạc xác định được nguồn và ô nhịp, khóa mốc đã xác minh. [Kỹ thuật và đối chiếu mẫu](references/nghien-cuu.md)
2. **Chấm mốc hình trước.** Đánh dấu chạm, phát, phản xạ, thu, đi qua cổng, hiện kết quả, cử động, chuyển cảnh và lớp chữ. Dùng `locked` cho quan hệ vật lý hoặc sinh học. Chỉ cho mốc phụ dịch vài khung khi `causality` vẫn hợp lệ. Chiếu lại timeline có mốc đã chỉnh vào shot list trước khi render.
3. **Dựng câu âm thanh có vai trò.** Chọn tiếng trụ theo chất liệu, tiếng đáp theo phân nhịp và lớp môi trường kéo qua điểm nối. Dùng độ dài, âm sắc, cường độ, pan và nốt trong tông để phân biệt từng chức năng. Đặt tiếng chạm vào đúng khung. Tiếng lướt có thể dẫn trước nếu đang mô tả cú máy tiến vào. [Thư viện mẫu nhịp](assets/patterns.json)
   Với một câu hoạt ảnh đã có `motion_phrases`, thêm tên pattern vào từng nhấn trong shot list. Bộ phối tự nhận các mốc này và khóa tiếng trụ đúng frame với hình. [Mẫu sóng đi và vọng về](../camera-shot-direction-pixel-art/references/hoat-anh-theo-nhip.md)
   Đặt tiếng chạm, tiếng lướt và tiếng chốt theo ba vai khác nhau. Chọn âm sắc theo vật liệu, ví dụ tiếng nước khi nhúng và tiếng thấm mềm trong giấy. Khi hai lớp tiếng cùng rơi một khung, dành lực cho tiếng chính và làm nhẹ tiếng phụ. [Chuẩn từ hai video](../tao-video-pixel-art-y-khoa/references/chuan-san-xuat-sieu-am-que-thu.md)
4. **Chọn mật độ qua đoạn cao trào.** So profile B và C trên cùng hình khi đang chọn độ dày. Dùng các bus lead/reply/air. Chọn nền đều hoặc duck nhẹ theo brief và bản đã duyệt; khi nền cần giữ đều đặt `mix.duck_db: 0` và làm rõ từng tiếng bằng gain/EQ, nhịp nghỉ hoặc rút đuôi, không ngầm hạ nhạc. Nghe đoạn dồn ở tốc độ phát thật và trên loa nhỏ. Đo true peak trên bản tổng, rồi kiểm lại bản AAC và mono. [Lệnh chạy và cách phối cụm dày](references/quy-trinh.md)
5. **Lưu bản phối khi người dùng duyệt.** Ghi ID, hash WAV, profile, họ hiệu ứng, các biến thể và nhận xét bằng [lệnh lưu phương án duyệt](scripts/luu-phoi-duyet.py). Chọn một bản phối mẫu làm ứng viên vẫn giữ trạng thái chờ duyệt.

Với đoạn nhiều nhấn, lưu bảng cue có beat, khung hình, mốc mẫu âm (nếu có) và vai của tiếng. Đặt chung mốc hình, máy và tiếng trụ rồi nghe hoặc đo bản AAC đã giải mã. Đo mức SFX riêng hoặc so cửa sổ ngắn quanh cùng loại hit với bản duyệt trước. Chỉnh riêng stem lead của nhạc và tiếng trụ; nếu có dùng duck, nghe nhả nền và tránh bơm âm. Không bê số nhịp, seed hay tỷ lệ stem của một clip làm mặc định cho bài khác. Kiểm lại mono, true peak và khoảng nghỉ giữa cụm. Tempo và độ dày lấy theo từng bài. [POW và fanfare trong V11](../tao-video-pixel-art-y-khoa/references/mau-tinh-trung-gap-trung-v11.md) · [Bong và giọt chạm trong V9](../tao-video-pixel-art-y-khoa/references/mau-ngay-co-kinh-v9.md)

Tra riêng [nhạc nền đã lưu](../tao-video-pixel-art-y-khoa/assets/thu-vien/nhac-nen/README.md) và [sound effect đã dùng](../tao-video-pixel-art-y-khoa/assets/thu-vien/sound-effect/README.md). Mood, key, BPM, số ô nhịp và seed thuộc bước sinh nguồn; gain stem/bus/cue, EQ, loop, fade và duck thuộc bước phối. Nếu chỉ sửa tiếng, dùng [luồng tách BGM–Foley–master](../tao-video-pixel-art-y-khoa/references/luong-am-thanh-vid-px.md) và chép nguyên luồng hình; đổi BPM cần đồng bộ lại timeline.

[Thư viện 384 WAV tại 48 kHz](assets/bank/index.json) có 24 họ, mỗi họ 16 biến thể. [Công cụ tạo lại thư viện](scripts/tao-thu-vien.py) dùng seed cố định và hai công cụ âm thanh dự án.

## Cụm khóa điểm, lướt và tiếp xúc

Dùng tiếng riêng cho khóa, đà lướt và điểm đến; so âm nhau trên loa nhỏ/mono. Chuyển động trượt dùng tiếng lướt thay vì POP nếu chủ thể không thực sự bật ra. Xem [ví dụ từ VID-PX](../tao-video-pixel-art-y-khoa/references/bo-sung-vid-px-tu-cac-ban-da-duyet.md).

### Cụm mở–dồn–chốt và nhịp phân nhánh

[Mẫu Căng tức ngực V21](../tao-video-pixel-art-y-khoa/references/mau-nguc-cang-tuc-khi-co-thai-v21.md) tách cụm pop mô tuyến **2–4–1** khỏi tiếng mạch: tiếng trầm lúc vào mạch chính, đáp cao và mềm hơn khi tới nhánh nhỏ. Mỗi âm mở lớp, tiếng pip lấy nét và swoosh có một chức năng; giữ khoảng nghỉ để cú chốt nghe rõ.

## Chọn Foley theo hành động, không theo số cue

Trước khi đặt tiếng, chọn động từ vật lý cần nhìn thấy và phân vai **đà → nhấn đúng khung → dư âm/phản ứng** nếu hành động cần. Dùng lại kho 384 WAV và mã V4 trước; nhóm Foley mới chuyên theo chất liệu cho các trường hợp còn thiếu. [Bảng chọn họ âm, cường độ, nhịp và kiểm thực tế](references/hanh-dong-va-sfx.md). Giữ BGM/seed/stem/bus đã chốt; công thức riêng của V4 không phải mặc định. Dồn âm phụ không được che hit chính hoặc tạo cảm giác máy móc.

## Cổng chất lượng nhịp đã chốt V11
Đọc [bài học V11](../tao-video-pixel-art-y-khoa/references/bai-hoc-v11-hanh-dong-am-camera.md) và chính timeline đã duyệt. Chọn âm theo trạng thái thật trên màn hình, ít lớp có tác dụng hơn nhiều cue phủ kín; 101 cue từng bị bác, 60 cue của bài cụ thể được chốt. Kiểm hit/độ nổi trên bed, anticipation/follow-through nếu có ý nghĩa; không áp số lượng, seed hay mức bus như mặc định.
