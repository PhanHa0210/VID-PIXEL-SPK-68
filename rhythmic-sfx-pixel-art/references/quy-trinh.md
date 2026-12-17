# Vận hành trên một video

Đầu vào là file BGM, timeline từ Camera & Shot Direction và score chọn pattern. Dùng [bản vòng tránh thai](../../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md#xây-câu-nhịp-và-dẫn-mắt) để chốt nhịp dựng, độ nổi của hiệu ứng và cụm kết. Với lịch dựng mới, lấy đối tượng, động tác và điểm tới của camera để đặt mốc trong score. [Ví dụ cú pháp score](../examples/sieu-am-v09-score.json) · [Shot list tương ứng](../examples/sieu-am-v09-shot-list.json)

## Phân tích và phối

```powershell
python scripts/phan-tich-bgm.py music.wav bgm-analysis.json --sfx-tool <cli-sfx-tool> --ffmpeg <ffmpeg>
python scripts/phoi-theo-nhip.py score.json timeline.json bgm-analysis.json music.wav mixes --sfx-tool <cli-sfx-tool> --ffmpeg <ffmpeg> --camera-plan shot-list.json
```

- Máy có bộ dựng pixel art hiện tại có thể dùng Python môi trường dự án có NumPy/SciPy. `--sfx-tool` trỏ tới `bin/sfx-tool.js`. File BGM nén được FFmpeg giải mã cục bộ. Khi biết nhịp, có thể thêm `--bpm`, `--first-beat`, `--meter`, `--downbeat-index`, `--key` hoặc nhập `--beats` là JSON mảng thời gian beat. Khi chọn lưới tay, dùng timestamp từ đúng bản nhạc/đúng edit.
- Score ghi `events` với marker thật, pattern, gain và pan tùy theo bố cục. `timing: locked` ghim mốc tuyệt đối. `flex` cần giới hạn `max_shift_frames` và có thể đặt `subdivision` 1, 2, 4, 8 hoặc 16. `causality` dùng danh sách [marker trước, marker sau, khoảng cách tối thiểu tính theo khung]. Bỏ việc dời mốc khi vượt giới hạn. Nếu vi phạm quan hệ được khai báo, công cụ dừng với cặp mốc gây lỗi. `--camera-plan` xuất bản sao `shot-list-synced.json`. Dùng compiler camera để tạo timeline render từ bản sao đó.
- Ba profile thay đổi các tiếng đáp được dùng, biên độ pan, khoảng swing, đường bao, độ sáng và mức ducking. Cả ba giữ mốc chính cùng hình. `performance.json` ghi sample, note, vai, frame gần nhất, thời điểm sample chính xác và mức peak cho từng layer. `mix.wav` là bản phối hoàn chỉnh. `stems/` có các bus do sfx-tool xuất và `sfx.wav` là hiệu ứng đã gom, trước master.
- Khi nghe so, mở cùng đoạn phản xạ, dây và màn hình ở cả ba bản. Chú ý khoảng cách giữa các tiếng, tông có cọ nhạc hay không, và lúc nhìn thấy một thay đổi có nghe được tiếng nhấn tương ứng hay không. Dùng dữ liệu meter và bản mono để kiểm kỹ thuật.
- Để viết câu nhịp riêng cho một cơ chế, đặt `patterns` trong score và gắn ID vào `motion_phrases`. Mỗi tiếng trụ nằm ở vị trí `at: "0"`. Tiếng đáp có thể đi ở phân nhịp như `"1/8"` hoặc `"1/4"`. Chọn chất âm theo hành động và giữ khoảng nghỉ giữa các cụm.
- Có thể đặt `pan` cho một nhấn trong `motion_phrases` hoặc cho từng tiếng trong pattern. Dùng hướng trái và phải khi nó đi cùng vị trí trên hình, rồi kiểm bản mono để bảo đảm tiếng trụ vẫn rõ.
- Khi chọn nhạc nền đều, đặt `mix.duck_db: 0` trong score để không dùng mức duck của profile. Nếu brief chọn duck, nắn theo tiếng trụ và nghe độ nhả; cũng có `mix.bgm_gain_db`, `mix.bus_gain_db`, `mix.target_lufs`. Đối chiếu mức của bus lead với nhạc nền, kiểm peak AAC. [Chỉ chỉnh âm, không dựng lại hình](../../tao-video-pixel-art-y-khoa/references/luong-am-thanh-vid-px.md).

## Phối cụm dày theo mẫu siêu âm

1. Chọn chất âm theo vai trò. Tiếng chạm thân ngắn, đường đi có xung và các tiếng đáp, camera có swoosh hoặc tiếng chụp, kết quả có tiếng chốt dễ nhận ra. Dùng vài biến thể về cao độ, thân tiếng và độ dài trong cùng cụm để nhịp tạo cảm giác liền.
2. Vẽ trước các mốc nhìn thấy được. Có thể dùng cụm **1 rồi 3**, **2 rồi 5** hoặc tăng dần từng đợt nếu hợp chuyển động. Đánh tiếng trụ ở `at: "0"`. Dùng nửa hoặc một phần tư phách để dồn các tiếng đáp. Dùng 1/8 và 1/16 phách cho lớp nảy, tiếng đuôi hoặc chi tiết ngắn trong một nhấn.
3. Gắn tiếng lướt với lúc camera bắt đầu tiến và tiếng khóa với khung nó tới đích. Khi hình có nhiều nhấn liền nhau, camera có thể đi theo cả cụm, rồi giữ đúng chỗ để thấy kết quả. Dùng chung timeline cho render và mix.
4. Chỉnh riêng **Pulse 1 Lead** của nhạc và bus **lead** của SFX để phần giai điệu cao có chỗ nhường tiếng trụ. Nếu nghe chói, so ở cùng mức nghe, giảm stem hoặc dải gây gắt, chọn biến thể mềm hơn, kiểm stereo, mono và peak ở đoạn dày nhất.

Để lấy cú đạp V22 làm điểm xuất phát, gắn `motion-impact-push` lên từng hit có camera tiến. Pattern đặt tiếng lướt mảnh trước 1/8 phách, tiếng bật tại frame duỗi và tiếng đáp ngắn. Chốt cụm bằng `motion-impact-push-final`. Bộ phối thay biến thể trong họ tiếng. Khi đổi chất liệu, sao pattern vào score và đổi họ tiếng trụ, giữ lưới nhịp cùng timeline. Với cụm nhanh, hạ lớp đáp hoặc rút đuôi cho còn nghe rõ từng hit chính trên BGM.

## Tạo thêm thư viện và lưu lựa chọn

```powershell
python scripts/tao-thu-vien.py assets/bank --sfx-tool <cli-sfx-tool> --chipgen <chipgen.js> --variants 16 --seed 73012
python scripts/luu-phoi-duyet.py mixes/candidates.json b phoi-da-duyet.json --feedback "<lựa chọn đã nói rõ của người dùng>"
python scripts/phoi-theo-nhip.py score.json timeline.json bgm-analysis.json music.wav new-mixes --sfx-tool <cli-sfx-tool> --use-approved phoi-da-duyet.json <approval-id>
```

Lệnh duyệt kiểm SHA-256 của WAV và lưu dấu vết của phần phối được xác nhận. Khi dùng lại, lấy profile đã duyệt rồi tính nốt, lưới beat và cue theo đoạn phim mới. Chọn file ledger trong dự án để có thể lưu cùng Git. Các demo hiện tại mang trạng thái `candidate`.
