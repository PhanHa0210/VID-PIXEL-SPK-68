# VID-PX · Hành động → nhịp → Foley → camera

Dùng cùng skill Camera, vẽ từng khung, QA PIX và thư viện đã duyệt. Bổ sung phương pháp từ hai video tham chiếu nghiên cứu 25/12; **không** thay phong cách hình, BGM, seed, mức stem/bus hoặc mẫu anatomy đã chốt. Không trích, tái tạo hay dùng âm nhạc/âm hiệu nhận diện từ tham chiếu. Các cue mới là Foley nguyên bản nội bộ, không phải âm thanh sinh lý thật.

## 1. Chọn câu hành động trước

Trước timeline, ghi **một cơ chế thấy được**: vật đang ở đâu/trạng thái trước → động từ chính (co, chạm, tách, lan, thấm, trượt…) → vị trí tác động → phản ứng và trạng thái sau. Kiểm khu vực giải phẫu/mask, hình thường/cận/360 UI, nguồn y khoa. Hai khung A/B phải đủ hiểu câu trả lời khi tắt tiếng. Thiếu cơ chế nhìn thấy hoặc sai đường nối, sửa hình trước, không bù bằng nhiều POP.

Tách 3 cấp phản ứng khi thích hợp: chủ thể đổi thật (cel/đường biên/lớp/mask/đường đi) → vùng tiếp xúc đáp → hạt/dòng/độ giãn thứ cấp lắng sau. Hạt đáp có thể trễ 1–4f, không đồng loạt; vật liệu khác nhau có thời gian khác. Tránh tổng thể kéo giãn/chớp rung, tránh gán nổ/rách/đau cho quá trình sinh lý bình thường không có tổn thương.

## 2. Định tuyến chất liệu và vai trò

Tra [bank 384 WAV hiện có](../assets/bank/index.json), [Foley đã duyệt/V4](../../tao-video-pixel-art-y-khoa/assets/thu-vien/sound-effect/README.md) trước; chọn thêm [action bank 48 WAV](../assets/action-bank/README.md) khi cần đặc tính cụ thể. Không đổi bank mặc định, không ép đủ mọi họ trong một video.

| Biến đổi nhìn thấy | Họ có sẵn / role bổ sung | Hình + câu âm |
|---|---|---|
| Co, căng, chèn ép, nhả | `tissue/pulse`; `strain: stretch, strain-rise, squeeze, release` | mô biến dạng/giãn thật, đà căng đi trước, thud/nhấn tại đỉnh co, nhả mềm; chỉ punch/rung khi lực cần thấy |
| Dịch chảy, giọt tách/chạm, thấm | `gel/drop/wick`; `liquid: flow, drip, splash, absorb` | follow mặt trước dịch/kéo sợi/giọt đi, tiếng ướt chạy rồi giọt; kín/nhẹ ngắn, đặc kéo đuôi, thấm nhỏ dần; không shaker/POP cứng |
| Tách, bong, mở lớp hoặc vật thật vỡ | `fabric/glass` khi khớp vật liệu; `separation: tear, peel, break, unfold` | đường biên tách từng phần, mảnh theo quỹ đạo; tiếng strain/peel → hit tách → residue. Chỉ vỡ/rách ở sự kiện có căn cứ |
| Chạm, trượt, ma sát, dừng | `gel/tissue/air`; `contact: soft-touch, slip, dry-friction, stop` | xác định điểm tì, biến dạng tiếp xúc, hướng/độ trượt; mềm/khô khác âm sắc, no hard hit cho thấm |
| Xung sinh học, co và cue khó chịu | `pulse/echo/return`; `bio: pulse, contract, pain-accent, pressure-release` | mỗi xung có đổi hình/độ căng, cue đau tượng trưng không phải tiếng tim thai thật; tránh giật liên tục |
| Khóa, bám, tua, mở kết quả | `pixel-lock/tap-ui/air/dash/shine`; `navigation: lock, tick, accel, reveal` | âm UI là phụ, giúp đọc máy/thời gian; không che hit động tác. Không tua khi đứng hình |

Hai biến thể soft/firm không phải hai mức volume giống hệt nhau: có khác độ dài, độ sáng, pha, cường độ và âm sắc. So same family ở cùng mức nghe; chọn theo hành động và khoảng trống trên nhạc, không chọn theo tên ngẫu nhiên. Tag chỉ là gợi ý, âm thật phải kiểm bằng ears/decoded; không giả khẳng định đã nghe khi chỉ đo. SFX gốc có manifest onset sample và SHA, nên lấy đúng file thay vì sinh lại ngẫu nhiên. Nếu chưa có họ đúng, tạo Foley original ngắn, tách dry, đặt tên theo hành động, lưu seed/metadata/hash sau duyệt; không thêm file trùng.

## 3. Câu âm thanh và câu camera đi chung

- **Anticipation:** đà, lướt/căng/xước nhỏ trước chuyển động chính (thường 2–5f nếu có lý do, strain chậm có thể dài hơn). Đây không phải lệch frame.
- **Impact:** onset/đỉnh âm đại diện đặt đúng khung thay đổi thấy được (khóa ±2f ở 30fps = 66,7ms). Một hit không cần nhiều âm lớn; chọn một tiếng trụ.
- **Tail/reaction:** giọt, mảnh, lan, rung mô nhẹ, âm xước/nhả/lắng 4–15f tùy hành động. Dùng đúng vị trí và pha phản ứng; cắt đuôi/giảm âm phụ nếu che hit sau. Có thể chỉ dùng đà+texture hoặc một tiếng mềm ở hành động liên tục, không cần cả 3.
- Cú chốt lớn có thể có khoảng thở ngắn trước (giảm tiếng phụ hoặc khựng đà hợp lý); giữ nhạc nền như yêu cầu, không tự duck hoặc hạ master toàn bài vô cớ. Thử cùng cửa sổ hit/bed và kiểm mono. 
- Lưới nếu BGM đúng **150 BPM @30fps**: 12f=0,4s / 6f=0,2s / 3f=0,1s. Dồn nhịp khi có nhiều biến đổi thật; gắn nhịp theo trạng thái, không chỉnh thời gian sinh học/mốc kết chỉ để khớp nhạc. Không buộc 150 nếu BGM khác.
- Máy chốt landmark và điều cần lộ; square/lock khi cần dẫn mắt, easing 8–14f là điểm thử của cú tiến ngắn, giữ 4–8f hoặc đủ đọc rồi follow đúng mặt trước biến đổi. Không mặc định zoom từng tiếng. Khi diễn biến mềm/chảy/thấm, giữ máy hoặc follow liên tục, không rung; khi lực rõ, một cú punch ngắn và settle tại điểm chạm. Không lùi máy chỉ để lặp cú tiến. Mỗi lần cắt/mở lớp có cùng neo/hướng/tỷ lệ, nhãn hậu camera, leader chiếu lại tọa độ.

## 4. Ví dụ bằng chứng, không sao chép

Phân tích hai clip người dùng cấp (731f/24,385s và 720f/24,001s; 1080×1920@30). Quan sát frame đã giải mã, đo peak mới trong phổ âm AAC **mix**; không nghe phát liên tục, không tách stem hoặc phân loại chính xác nhạc/SFX. Học cách dàn nhịp, không lấy nhạc/tiếng/kỹ thuật đặc thù không liên quan.

- Clip A: cùng vật nhỏ được dẫn vào cận (bề ngang biểu kiến xấp xỉ 22→36px trên 180px ở f0–40), phản ứng vật liệu tại 5,45/5,56/5,67s; 8,71s onset và 8,73s motion peak; 9,58/9,60; 17,41/17,43. Cụm đổi trạng thái 19,15→19,91 theo khoảng 0,10–0,11s; 20,23/45/67/89 theo 0,22s. Reveal 15,67s có khoảng pre RMS −40,8 dBFS và attack −10,8: rõ nhờ tương phản.
- Clip B: biến dạng và phản ứng trước khi camera bám mặt trước chuyển động liên tục; 12,81s audio onset so 12,83s motion; 20,81s so 20,83s. Hậu quả còn tiếp tục sau hit cuối, mix RMS ở cửa pre −22,4, attack −10,2, tail −9,1. Đây là kỹ thuật diễn hoạt, không dùng nội dung vật liệu để dạy cơ chế vũ khí hoặc gán cho y khoa.
- Hai reference full mix −14,3/−14,2 LUFS, **không** lấy làm target volume. V4 −17,9 LUFS, BGM/SFX tách mức riêng, giữ khi người dùng yêu cầu. Độ nổi và tỷ lệ nghe của hai reference không xác định được nếu thiếu stems. Không lấy lượng hit làm thước đo “hay”.

## 5. Gate trước full render và PIX

1. Đoạn thử trước–lúc–sau trong cùng neo ở 360, kiểm hình khi tắt tiếng; sự thay đổi thật phải rõ, không dùng chú thích che shape. Duyệt posture/mask/anatomy theo cổng hiện có.
2. Duyệt cue map: action ID, frame hit, vai lead/impact/tail hoặc continuous, source file/sha, offset sample; nếu camera đến ở hit thì ghi arrival frame. Giữ thời gian đọc và vùng che UI qua đỉnh.
3. Có thể dùng [kiểm cue hành động](../scripts/kiem-tra-cue-hanh-dong.py) trên một bản đồ đơn giản xuất từ timeline/performance, kèm WAV BGM/Foley tách để đo RMS trước master. Âm trụ nổi ~3dB trên BGM ở cửa ngắn 80–120ms **khi** cần nhấn mạnh; đo và lựa theo chất liệu, tiếng thấm/nhả rất nhẹ có thể thấp hơn. Không tạo clip/gắt và không normalize away mọi chênh động. Kiểm true peak AAC thành phẩm, tránh clipping; theo mức master đã duyệt, dự trữ peak.
4. Sau export kiểm đúng MP4 theo PIX: decode/PTS, các frame trước–hit–sau và tail, đồng bộ âm thực, anchor và độ mượt, hình/nhãn tiếng Việt ở 360, mono/peak và xem/nghe phát liên tục khi có công cụ. Bản đồ cue và meter chỉ chứng minh kỹ thuật, chưa thay review thẩm mỹ. Ghi Chưa kiểm nếu không nghe được.
5. Chỉ lưu code/asset/họ âm hoặc recipe sau duyệt phạm vi phù hợp. New bank không ghi đè cũ; lưu actual WAV mới, generator, hash, role; V4 giữ nguyên source và seed. Khi brainstorm, dùng hai khung mô tả, không tự encode nếu chưa chốt chủ đề.

[Cú pháp cue-map và ví dụ kiểm](kiem-cue-hanh-dong-schema.md).

## Đối chiếu bản đã chốt V11
[Case hành động–âm–camera V11](../../tao-video-pixel-art-y-khoa/references/bai-hoc-v11-hanh-dong-am-camera.md) chốt 2 nhịp + cụm 3 nhanh, hit 1–2 frame theo biến đổi, 4 khe và tail có chọn. SFX không chữa hình sai; biết bỏ cue/để nghỉ là một phần phối. 101 cue bị từ chối và 60 được duyệt trong riêng bài. Kiểm độ rõ so bed và ghi pending phần nghe nếu không có khả năng nghe.
