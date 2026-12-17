# Phối nhạc và hiệu ứng theo hình

Dùng [Rhythmic Sound Design & Beat Synchronization](../../rhythmic-sfx-pixel-art/SKILL.md) khi clip chỉ có BGM và SFX cần phân tích nhạc thật, tạo nhóm nhịp, dựng các bản A/B/C và lưu cấu hình được duyệt.

Mặc định bản chính có nhạc nền và hiệu ứng. Chuẩn bị hình và mốc hành động trước để clip vẫn dễ hiểu khi tắt tiếng. Khi người dùng yêu cầu lời đọc, dùng [quy trình VieNeu](giong-bac-va-phu-de.md) và hạ nền quanh lời.

Khi chưa có nhạc người dùng chỉ định, bắt đầu bằng đà của **Vòng tránh thai hoạt động thế nào?** Mẫu dùng **Adventure, C, 142 BPM, seed 663611**, kênh giai điệu ở 28%. Đọc `audio.bgm` và `audio.stem_gains` để dựng nhạc thử. Dùng `audio.mix` làm cấu hình `mix` ban đầu cho bộ phối, rồi cân theo SFX thực tế. Chọn điểm dừng của bản cắt tại lúc người xem đã thấy kết quả. [Preset âm thanh](../assets/vong-tranh-thai-style.json) · [Mốc nhịp của video](mau-vong-tranh-thai.md#xây-câu-nhịp-và-dẫn-mắt)

- Nhịp quan sát trong nhóm A/E khoảng 120 BPM. Nhóm B/C/D có xung khoảng 0,41 giây, tương đương 147 BPM, thường cảm nhận theo nhịp đôi. Đây là số đo từ track đã trộn, dùng để chọn nhịp tương tự. Có thể dùng [nhạc nền gốc V28 148 BPM](../assets/nhac-nen-v28-148bpm.flac) nếu hợp chuyển động và làm riêng các tiếng động.
- Cùng một bảng ghi mốc cho hình và âm. Ghi khung bắt đầu tiến, khung chạm/tách, khung mở lát cắt, khoảng tua, khung qua ngưỡng và khung kết quả. Cho tiếng lướt dẫn tới khung tiếp xúc. Cho một điểm nhấn gọn vào khung vật chạm hoặc đổi trạng thái. Dùng âm tua ngắn chỉ trong lúc hình quay ngược. Trong phát chậm, chừa im giữa các âm để nghe được điểm quan trọng.
- Chọn tiếng theo chất liệu và lực. Tiếng chạm mềm cho mô, tiếng lướt nhẹ cho dịch chuyển, tiếng khấc nhỏ cho đổi trạng thái hoặc mốc thời gian. Khi có nhiều nhịp liền nhau, dùng một họ âm với vài biến thể. Bổ sung tiếng mới khi nó làm một hành động dễ nhận ra hơn.
- Nghe cả stereo và gộp mono trong bản 360 × 640. Kiểm âm nền có nhịp rõ mà các cú chạm vẫn nghe được. Phối lại quanh sự kiện bị chìm. Xem track AAC cuối có dư đỉnh và lời đọc chỉ xuất hiện trong bản được yêu cầu.

## Thư viện âm thanh chiptune

- Tạo nguồn BGM của mẫu vòng tránh thai bằng `node <thư-mục-chipgen>/scripts/chipgen.js music --mood adventure --key C --bpm 142 --bars 16 --seed 663611 --stems --midi --sr 48000 --out <thư-mục-nhạc>`. Phối bốn stem theo `audio.stem_gains` của preset và phân tích lưới beat từ bản BGM đưa vào dựng. Với bài mới, chọn tempo và sắc thái từ cơ chế, rồi chỉnh từng stem để tiếng trụ rõ trên nhạc. [8bit-music-generator](https://github.com/888wing/8bit-music-generator)
- Tạo SFX từ [thư viện chín công thức JSON](../assets/am-thanh-pixel/sfx). Có tiếng chạm, bắt khung, xung đi, phản xạ, tín hiệu về, xung chạy, tiếp điểm, màn hình hiện ảnh và bé cử động. Dùng công thức gần chất liệu nhất, rồi đổi độ dài, pitch, độ mềm và bộ lọc cho cảnh. Tạo biến thể theo chủ đề khi cần.
- Dùng skill `sfx-tool` để xuất WAV và skill `sound-design` để lên bản phối. Repo CLI nằm tại `.audio-tooling/sfx-tool` trong dự án này. Khi chuyển máy, lấy repo và chạy bằng Node.js 18 trở lên. Dùng `node <thư-mục-sfx-tool>/bin/sfx-tool.js render <thư-mục-công-thức>` để xuất các WAV. Lệnh `check <thư-mục-wav>` kiểm đỉnh, tiếng click và độ gắt. [sfx-tool](https://github.com/OpenRootdev/sfx-tool)
- Ghi điểm bắt đầu, điểm chạm hoặc thu, và điểm xuất hiện kết quả trong cùng bảng khung hình của video. Với các lượt lặp gần nhau, gom tiếng phụ vào cùng một họ và chọn một tiếng chính. Ví dụ ở V5, hai xung trong mô dùng cặp âm thấp và âm vọng. Sau khi đầu dò thu xong, xung điện chạy nhanh theo dây với tiếng ngắn hơn. Tiếng màn hình vào khi ảnh bắt đầu hiện.
- Dùng định dạng `references/plan-format.md` của skill `sound-design` để khai báo stem, các clip và mốc `at` theo khung, ví dụ `"200f"` tại 30 fps. Xuất bằng `sfx-tool mix <plan.json> -o mix.wav --stems-out <thư-mục-stem> --report <báo-cáo.json>`. Chọn nhạc nền đều hoặc hạ nền quanh tiếng trụ theo brief. Khi giữ nền đều, ưu tiên chỉnh tiếng riêng, EQ hoặc để âm lắng trong khoảng nghỉ thay vì ép duck. Chỉ khi có lời đọc mới cân giọng ở trước nhạc/hiệu ứng. Kiểm âm lượng và đỉnh thực trên AAC đã xuất và nghe thử cả bản stereo lẫn bản gộp mono.

## Tạo cụm nhịp thay cho chuỗi tiếng giống nhau

Lấy một hành động làm tiếng trụ. Chừa một khoảng ngắn rồi cho các tiếng đáp gọn hơn trên phách lẻ. Đổi âm sắc theo hành động, ví dụ phản xạ dùng nốt trầm rồi vọng xuống, xung vào mạch dùng một cú chạm và các khấc sáng dần, màn hình mở dùng chuông rồi vài tiếng chíp nhẹ. Có thể ghép mỗi cụm thành một WAV, giữ chung mốc hình cho tất cả tiếng đáp. Giảm lớp lướt khi vướng âm trụ, kiểm độ gắt của mẫu Chipgen đã lọc và kiểm bản AAC gộp mono.

**Chỉnh audio của video đã duyệt:** [luồng tách nhạc nền–Foley–master và mẫu V20](luong-am-thanh-vid-px.md), dùng mix riêng và chép nguyên hình khi chỉ đổi tiếng.
