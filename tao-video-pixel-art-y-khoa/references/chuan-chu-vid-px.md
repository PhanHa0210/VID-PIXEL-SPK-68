# Chuẩn chữ VID-PX: dựng và duyệt trên điện thoại

Phạm vi: video pixel y khoa dọc. Dùng cùng preset Vòng tránh thai và đối chiếu Ngày rụng trứng V13. Không thay font, bảng màu hay lớp chữ theo từng bài nếu không có lý do cụ thể.

## 1. Chọn vai trò của từng cụm chữ

| Vai trò | Cách làm | Mặc định tránh |
| --- | --- | --- |
| Từ khóa tiêu đề | Một cụm ngắn chỉ chủ thể hoặc kết quả người xem cần nhớ. Vàng (#FFDC70) trên thẻ đen (#141319), dùng vai trò `title`. | Tô vàng cả câu hỏi, cho nhiều thẻ đen cạnh nhau, ép chữ nhỏ để nhét cụm quá dài. |
| Dòng dẫn tiêu đề | Trắng viền đen, dùng `question`, không thẻ. Đặt trước hoặc sau cụm khóa theo câu tự nhiên. | Viết hơn một câu hỏi hoặc thêm lời giải ở bìa. |
| Sub giải thích | Trắng viền đen, một ý mỗi nhịp, tối đa hai dòng. Xuống dòng theo cụm nghĩa; giữ đủ đọc khi xem ở tốc độ thật. | Thẻ xanh, viền trang trí, nhiều ý xuất hiện cùng lúc, cỡ chữ nhỏ để cứu câu dài. |
| Chú thích giải phẫu | Đen viền trắng, dùng `label`; nhỏ hơn nội dung chính. Khi dùng dây chỉ, để chữ ở khoảng trống và có khoảng hở rõ khỏi hình. Dây mảnh, điểm cuối đúng cấu trúc; chữ đứng yên, đầu dây bám vật khi cam chạy. | Đặt cả chữ lên vật, để nhân vật né chữ, nối dây vào sai lớp mô, nhãn nhập với sub. |
| Mốc ngày/tuần và tua | Một vị trí nhất quán cho mốc, lớn hơn chú thích. Nếu là khoảng ước tính, “khoảng” đi cùng số; ghi loại mốc như “tuần thai” để không nhầm cách tính. Dùng mẫu HUD tua có sẵn, đặt tách mốc và sub. | Đổi vị trí, màu hoặc cỡ vô cớ giữa các mốc; tách “khoảng” hoặc đơn vị sang màn khác; tạo thêm HUD cạnh chủ thể. |

**Ví dụ đúng:** bìa “NGÓN TAY EM BÉ” vàng trên thẻ đen, “HÌNH THÀNH THẾ NÀO?” trắng viền đen. Ở cảnh cận, dùng “Khoảng 8–9 tuần thai” + chú thích ngắn “Mầm ngón hiện dần”.
**Ví dụ sai:** tô vàng “HÌNH THÀNH THẾ NÀO?”, còn chủ thể chìm; vừa có mốc tuần, ô giải thích và dây chú thích chạm nhau; chữ đọc ra ô vuông dù xem preview tưởng ổn.

## 2. Đặt và dựng chữ đúng lớp

- Dùng **Nunito của repo**, không lấy font cùng dáng theo tên hệ thống. Chuẩn hóa chuỗi tiếng Việt dạng NFC và kiểm mọi ký tự in được có glyph trong đúng tệp font, gồm chữ hoa, U+0110/U+0111 và các nguyên âm có dấu. Renderer chính gọi `validate_glyphs` tự động, và preset Vòng tránh thai khóa checksum Nunito. Nếu thiếu glyph, dừng và sửa font/nguồn chuỗi, không bỏ dấu hay âm thầm rơi về font khác.
- Hình dùng lưới 360×640, phóng nearest 3×. Chữ ghép **sau camera ở 1080×1920** bằng `render_vong_tranh_thai_label` / `chu_pixel.py --vong-tranh-thai-style`; lưới chữ 2 px ở master, viền master khoảng 3 px cho nhãn nhỏ và 4 px cho chữ lớn theo preset. Dùng size/padding vai trò từ preset làm điểm xuất phát; đừng coi số px của máy xem trước là số px master.
- Đo hộp **từ ảnh chữ thực** gồm dấu, viền và nền thẻ. Lề ngang mặc định 15%: x=162–918 ở master, x=54–306 ở 360. Đây là giới hạn đầu tiên, chưa thay được lớp che Reels/TikTok. Chừa khoảng giữa hai cụm, ưu tiên dời hoặc rút câu thay vì thu nhỏ; không làm hình chính đổi đường chuyển động để nhường chỗ cho nhãn.
- Tắt một lớp chữ nếu nó chỉ lặp điều hình vừa cho thấy. Cho nhãn hiện lúc người xem cần định danh vật, không hiện trước hoặc biến mất trước khi camera tới đích. Giữ nhãn đứng yên khi tua/zoom, trừ khi vị trí mới là chủ ý và đã soi chuyển cảnh.

### Chú thích bám chuyển động
- Khi cần gọi tên một vật đang đi (ví dụ hạt GDF15 trong dòng minh họa máu mẹ), chọn **đúng ID/vật dẫn đầu**; sau mỗi frame tính đầu dây từ tọa độ vật sau camera, không lấy tâm cả cụm, không chuyển sang hạt khác hoặc để dây đứng lại. Giữ chữ cố định ở khoảng trống, đường nối mảnh và không dính glyph. Nếu vật qua ranh giới an toàn, đổi neo camera hợp lý hoặc dời nhãn có chủ đích, không đặt thêm dây cho cùng một vật.
- Kiểm đầu/giữa/cuối đường đi và tại lần zoom cao nhất, cả đoạn chờ ra kết quả. Nhãn giữ đủ lâu để định danh, tắt đúng lúc vật tới đích hoặc đổi vai trò.

### Mẫu tham chiếu: Bao cao su mắc lại V8–V10

Dùng khi cần title dày, dễ thấy trên điện thoại. Đây là **mẫu tựa của một bài**, không ép mọi video dùng đúng cỡ/vị trí này. [Preset dựng được](../scripts/chu_pixel_bcs_v10.py) dùng tệp Nunito và lưới chữ 2 px sau camera, không thay mặc định của các mẫu khác.

| Vai trò | Thông số master 1080×1920 (cỡ khởi điểm trước khi fit ngang) |
| --- | --- |
| **BAO CAO SU** | Nunito Black **900**, cỡ **88 px**, vàng #FFDC70, thẻ đặc #141319, viền chữ đen **4 px**; thẻ padding 21×9 px, bo 12 px. |
| **MẮC LẠI THÌ LÀM SAO?** | Nunito ExtraBold **850**, cỡ **69 px**, trắng viền đen **4 px**, không thẻ. |
| Sub giải thích | Nunito **790**, cỡ thường **63–73 px**, trắng viền đen **3 px**; ghi chú phụ **53–58 px** theo độ dài. |
| Chú thích | Nunito **750**, cỡ **58–60 px** ở bài này, chữ đen viền trắng **3 px**. Dây mảnh tới đúng mô, chữ đứng yên sau camera. |

- Tiêu đề có thể đặt câu hỏi. **Sub giải thích trả lời bằng thông tin trực tiếp, không đặt câu hỏi tu từ.** Ngắt theo nghĩa và theo nhịp, giữ đủ đọc. Ví dụ: “Không lấy được bao / Cần đi khám sớm”. Tách nội dung chính và dòng ghi chú theo đúng vai trò, không nhét một câu dài.
- Chỉ chú thích khi người xem cần tên hoặc vị trí. Trong bài này gọi đúng **“Thành âm đạo”** và để điểm chỉ bám thành; không ghi **“Nếp gấp”** khi đang nói toàn bộ thành, không thêm nhãn **“Tinh trùng”** khi chuyển động đã đủ nhận ra. Đây là ví dụ lựa chọn nội dung nhãn, không cấm hai từ trong ngữ cảnh khác.
- Bài này ghép title ở y **429 / 540 px**, tâm x **495 px**; khung chữ sau khi tính viền/thẻ nằm trong x **162–825**, y **425–1150** để chừa cột nút. Đây là khung an toàn riêng của bài, không thay quy tắc phải kiểm overlay nơi đăng. Giữ bìa **2,2 s**; hai phần cuối **2,4 s / 3,8 s**. So chính MP4 ở 360 px, đọc dấu và hết câu rồi mới chuyển cảnh.

## 3. Hai lượt duyệt, có lỗi thì không xuất/gửi

**Trước full render:** đọc lại chữ với kịch bản và nguồn; kiểm cmap của đúng font; xem khung bìa, các mốc, khung đông chữ nhất và cận nhất ở 360×640. So thứ bậc: nhìn ra cụm khóa đầu tiên, đọc được mốc trong một lượt, đường chỉ không che hành động, không bị cột nút hoặc caption chồng. Duyệt dáng và tỷ lệ khi tắt chữ để không dùng nhãn cứu hình.

**Sau render:** mở **chính MP4 sắp gửi** ở 360×640, phủ vùng UI theo preset và xem một lần không pause. So từng dòng có dấu, đầu/đỉnh/cuối zoom, khung tua, chữ xuất hiện/biến mất; nghe một lượt để bảo đảm nhịp và hiệu ứng không giành mất thời gian đọc. Kiểm lại file cuối nếu chỉ sửa một ký tự. Ô vuông, mất dấu, chữ dính hoặc rơi khỏi vùng an toàn, nhấn vàng sai chủ thể, hay chưa đọc hết đã đổi cảnh đều là lỗi cần sửa trước khi giao.

Tài liệu gốc: [Preset và mẫu Vòng tránh thai](https://github.com/PhanHa0210/VID-PIXEL-SPK-68/blob/main/tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md) · [Chữ theo Ngày rụng trứng V13](https://github.com/PhanHa0210/VID-PIXEL-SPK-68/blob/main/tao-video-pixel-art-y-khoa/references/bo-sung-vid-px-tu-cac-ban-da-duyet.md) · [Kiểm thử bản xuất](https://github.com/PhanHa0210/VID-PIXEL-SPK-68/blob/main/kiem-thu-video-pixel-art/SKILL.md).
