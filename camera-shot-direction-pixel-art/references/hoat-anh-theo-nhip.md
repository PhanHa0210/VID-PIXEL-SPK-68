# Hoạt ảnh theo nhịp

Beat-Synced Animation đặt các thay đổi nhìn thấy được của chủ thể theo nhạc. Chọn một câu có nhấn, chỗ chờ và cụm đáp. Dùng các nhịp đã nghe từ BGM sau khi cắt đầu. Ở 142 BPM và 30 fps, nửa phách cách khoảng 6 khung, một phần tư phách cách khoảng 3 khung.

## Mốc mặc định từ bài vòng tránh thai

Khung rộng cho thấy vòng, máy tiến đến đúng điểm cần xem rồi đi dọc xuống cổ tử cung. Cụm tinh trùng xuất hiện **1 rồi 4** trên một góc nhìn. Ở cảnh so sánh, cả hai bên dùng cùng cách tiến và cùng nhịp đối đáp. Giữ hình qua khoảnh khắc thấy hết đường đi. Khi chốt, **khoanh → đường chỉ → chữ** dẫn mắt tới kết quả trước ba nấc zoom trên cùng điểm bám. Chọn số nhấn và cỡ zoom theo lượng thông tin của bài mới. [Khung và timeline của mẫu](../../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md#từ-hiện-tượng-đến-kết-quả-nhìn-thấy)

## Dựng một câu sóng

- **Bay — bay bay bay.** Vệt xanh đầu bung rõ dưới đầu dò. Sau khoảng chờ, ba nhấn ngắn lần lượt làm nổi các mặt sóng ở những vị trí khác nhau dọc tuyến đi. Dùng tiếng xung tròn, tiếng đầu rõ hơn nhóm đáp.
- **Về — về — về về về.** Vệt vàng nổi sau điểm phản xạ. Hai nhấn cách nhau dễ đọc, rồi ba nhấn ngắn sáng dần về gần mặt đầu dò. Dùng tiếng vọng ngắn với âm sắc khác. Cả tuyến giữ chiều đi và về liên tục. Các nhấn mô tả trạng thái của hoạt ảnh trong đoạn minh họa.
- Bộ dựng đọc từng `frame` và `visual` từ câu nhịp đã biên dịch. Giữa các mốc, lấy mẫu vị trí theo đường truyền và dùng độ sáng, độ rộng hoặc khung tư thế để diễn tả nhấn. Camera giữ khung qua cụm nhịp ngắn, hoặc lia một lần theo cả câu nếu cần theo chủ thể.

Khi kết hợp camera, lấy một mốc nổi bật của câu để đặt điểm đến của cú máy. Ví dụ cú lia theo dây chạm cỡ cảnh mới ở lúc tín hiệu vào cổng, giữ lại đủ lâu để thấy tín hiệu vào máy, rồi tiến nhẹ khi ảnh thành hình. Chọn các bước chuyển trạng thái để đẩy âm lượng hiệu ứng lên trước nhạc nền. Các tiếng đáp ngắn cần vẫn nghe được ở loa điện thoại.

## Beat-Synced Camera

- Với mỗi cú máy theo nhạc, ghi điểm bám, khung bắt đầu, khung tới đích, cỡ cảnh và chỗ giữ. Đặt điểm tới trên cùng `marker` với thay đổi quan trọng như chạm, nhận tín hiệu hoặc hiện kết quả. Tiếng lướt có thể đi trước và tiếng khóa đặt đúng khung đến.
- Dùng các bước tiến nhỏ cho cụm ngắn nếu cỡ cảnh mới giúp thấy lực hoặc hướng chuyển động. Ở siêu âm V22, cụm đạp **2 rồi 5** dùng chung cú tiến ở cả hình thai và ảnh siêu âm. Với một cụm quá dày, có thể giữ máy cho nhịp đáp rồi tiến ở nhịp chốt. Chọn động tác theo vai trò của góc máy và kiểm bản xuất theo điểm bám. [Mốc siêu âm V22](../../tao-video-pixel-art-y-khoa/references/chuan-san-xuat-sieu-am-que-thu.md#mốc-tham-chiếu-siêu-âm-v22)
- Khi vật giãn hoặc lớn dần, giữ cỡ khung hoặc tiến thêm để chiều rộng nhìn thấy đi cùng diễn biến. Hai mép minh họa có thể ra khỏi khung nếu phần đang giải thích và các đầu đường chỉ vẫn đọc được.

Với mỗi lần mở hoặc đóng mặt cắt, ghi ba thứ trong shot list: thay đổi nhìn thấy ở đường biên, điểm camera đang dẫn mắt tới, và tiếng dẫn/tiếng chốt ở đúng nhịp. Với que thử thai, cú rơi có tiếng lướt vào tiếng nước, cú khóa nét có tiếng chụp ở đầu thấm, và mặt trước vệt ướt có một cụm tiếng thấm ngắn theo nửa phách. Để dựng vòng lặp, cho vật quay lại đúng vị trí, cỡ cảnh và chữ của khung mở đầu, rồi so trực tiếp hai khung.

## Một timeline cho hình và tiếng

Trong shot list, khai báo `markers` bằng số khung hoặc `{"beat": 8.5}`. Một câu trong `motion_phrases` có `id` và các `hits` theo thứ tự. Mỗi hit có `marker`, `visual` và có thể thêm `sound` là tên pattern trong ngân hàng cùng `gain_db`. Công cụ xuất timeline gắn `frame` vào hit và thêm mốc kiểm hình. Với `--beat-analysis`, số phách và phân phách đọc từ `beats_s` của bản nhạc đã phân tích sau khi trừ `music.source_offset_s` hoặc mốc phách đầu của bản phân tích.

Renderer và bộ phối phải dùng cùng file timeline. Bộ phối tự đổi các hit có `sound` thành sự kiện khóa theo frame. Với tiếng bắt đúng hình, pattern cần có tiếng chính tại offset `0`. Các lớp phụ có thể đi trước hoặc theo sau để dẫn nhịp. Kiểm trước, tại và sau khung nhấn, rồi xem cả câu có âm thanh để chỉnh lực nhấn và khoảng chờ.

### Tiến từng nấc trên cùng điểm bám

Trong hit có `camera_step`, khai báo vị trí tâm máy `x`, `y` theo lưới vẽ gốc, `scale` đích và `lead_frames` cho quãng chuẩn bị. Timeline tính `start_frame` và bổ sung các khung kiểm. Mỗi bước tiến phải nằm trong cảnh, giãn đủ để chạm đích trước bước kế tiếp. Dùng `BeatPushIn` cho toàn bộ hit của **cùng một cảnh** và giữ một camera ngoài gom các lớp cần đi cùng nhau.

```python
from camera_motion import BeatPushIn, View

# Khởi tạo một lần khi nạp cảnh.
hits = [hit for phrase in timeline["motion_phrases"] for hit in phrase["hits"]
        if shot["in"] <= hit["frame"] < shot["out"]]
camera = BeatPushIn(View(**timeline["beat_push_start"]), hits)
# Gọi cho từng khung và đưa view vào pixel_affine như các cú máy khác.
view = camera.at(frame)
```

Shot list mẫu cho cú đạp dùng hai cú cách một phách, bỏ một phách, rồi năm cú cách nửa phách. Renderer cần lấy cùng một tư thế chân và điểm va cho hai ô ở từng hit. Khi dùng lại cho đề tài khác, thay động tác, điểm bám và mức tiến theo nghĩa của cú nhấn. Với đường đi liên tục, dùng cùng bảng hit âm/hình và gắn các nhấn vào tuyến tracking đang có.

Khi thử riêng các tiếng của câu sóng, dùng score `{"id":"sieu-am-beat"}` với timeline đã biên dịch. Một video đầy đủ có thể bổ sung `events` cho những tiếng ngoài câu hoạt ảnh.

[Shot list sóng 142 BPM](../examples/sieu-am-beat/shot-list.json) · [Shot list cụm đạp 2 + 5](../examples/sieu-am-beat/kick-push-shot-list.json) · [Điểm vào bộ phối](../../rhythmic-sfx-pixel-art/references/quy-trinh.md)

## Chọn tốc độ và khoảng giữ theo vật liệu

Nếu BGM **thực tế** 150 BPM, ở 30 FPS một beat = 12f (0,4s), nửa = 6f (0,2s), một phần tư = 3f (0,1s). Dùng để xếp các nhấn phụ khi diễn biến cho phép; tránh ép tốc độ sinh học hoặc đảo quan hệ nhân quả chỉ để khớp beat. Một cú push ngắn 8–14f ease/đến landmark có thể giữ 4–8f rồi follow tiếp; đây là thử nghiệm khởi điểm, không phải duration bắt buộc. Quan sát trạng thái trước và sau, không rung khi thiếu lý do vật lý. [Hướng dẫn hành động và SFX](../../rhythmic-sfx-pixel-art/references/hanh-dong-va-sfx.md).

## Bài học V11 đã chốt
[Đối chiếu cụ thể các frame–cue–motion](../../tao-video-pixel-art-y-khoa/references/bai-hoc-v11-hanh-dong-am-camera.md): cue theo 2 nhịp chậm + 3 nhanh, camera move đúng mô đang biến đổi, short kick + settle, không rung cả frame. Thử box geometry thật ở mọi frame; phần chủ thể đang giải thích và đầu chi liền kề phải đọc rõ trong social overlay, không chỉ tâm tracker.
