# Thư viện sound effect đã dùng · VID-PX

## Thai ngoài tử cung V20

[Nghe thử 17 tiếng](thai-ngoai-tu-cung-v20/nghe-thu-cac-sound.wav) · [tên tệp, mốc, độ dài và điểm đặt tiếng](thai-ngoai-tu-cung-v20/danh-muc.json) · [47 nhóm cue trong cả bản mix](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/sound-cues.json). WAV stereo float32, 48 kHz, sinh đúng từ code dry Foley: không nhạc nền, khử ồn hoặc loudness master. Track nghe thử đã cân bằng đơn giản để chọn tiếng, không dùng thay file nguồn. Offset âm nghĩa là đặt đầu file trước marker; cùng một tiếng áp cho hành động mới thì căn lại frame thật.

- **Đến/chạm:** [pop tinh trùng](thai-ngoai-tu-cung-v20/pop-tinh-trung.wav), [chạm trứng rồi bật](thai-ngoai-tu-cung-v20/cham-trung-bat-ra.wav), ba tiếng [soạt 1](thai-ngoai-tu-cung-v20/soat-giay-1.wav) · [soạt 2](thai-ngoai-tu-cung-v20/soat-giay-2.wav) · [soạt 3](thai-ngoai-tu-cung-v20/soat-giay-3.wav), [chạm làm tổ](thai-ngoai-tu-cung-v20/cham-lam-to.wav).
- **Máy/tua:** [click khóa khung](thai-ngoai-tu-cung-v20/click-khoa-khung.wav), [vút zoom vào](thai-ngoai-tu-cung-v20/vut-zoom-vao.wav), [seek tua ngắn](thai-ngoai-tu-cung-v20/tua-seek-ngan.wav), [tua dồn lên](thai-ngoai-tu-cung-v20/tua-sot-len.wav).
- **Áp lực/rách/chảy:** [căng 1](thai-ngoai-tu-cung-v20/cang-thanh-1.wav), [căng 3](thai-ngoai-tu-cung-v20/cang-thanh-3.wav), [căng tới nhịp ngắt](thai-ngoai-tu-cung-v20/cang-gioi-han.wav), [POP rách](thai-ngoai-tu-cung-v20/pop-rach.wav), [tia bắn](thai-ngoai-tu-cung-v20/tia-ban.wav), [dòng rỉ](thai-ngoai-tu-cung-v20/dong-ri.wav), [giọt chạm vũng](thai-ngoai-tu-cung-v20/giot-cham-vung-mau.wav).

Các biến thể còn lại nằm trong [mã phối đúng V20](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/audio.py), chỉnh được từng ID; chưa đóng mỗi biến thể thành một WAV. Các tiếng tổng hợp trong gói này không có nhạc hoặc âm thu của bên thứ ba. Xem [luồng âm tách lớp](../../../references/luong-am-thanh-vid-px.md).

## Mẫu 18/12 đã duyệt

[Pop xốp](../mau-da-duyet-18-12/audio/pop-xop.wav) · [Giấy quẫy](../mau-da-duyet-18-12/audio/giay-quay.wav) · [Giọt rơi](../mau-da-duyet-18-12/audio/giot-roi.wav). Foley tổng hợp, tách khỏi nhạc nền. Xem [mốc và cách dùng](../mau-da-duyet-18-12/VID-PX-5-mau-18-12.md).

## Đau bụng kinh V4 · Foley original đã duyệt

[Mã giữ nguyên](../../../examples/ma-dung-da-luu/dau-bung-kinh-v4/audio_new.py) · [bank độc lập, sinh WAV theo mã](../../../examples/ma-dung-da-luu/dau-bung-kinh-v4/generate_bank.py) · [103 cue và sample/frame](../../../examples/ma-dung-da-luu/dau-bung-kinh-v4/timeline_audio.json) · [SHA biến thể](../../../examples/ma-dung-da-luu/dau-bung-kinh-v4/source/new-audio/MANIFEST.json). Nhóm tiếng co cơ thud, squeeze mạch, release, dòng kinh wet pulse + wet tail, mảnh bong, hạt prostaglandin, tế bào dòng máu, khóa/zoom, pain, reveal, day/tape. Foley do code gốc của dự án tạo, không lấy từ nguồn âm bên ngoài. Dùng đúng âm theo hành động, không dùng âm rách hoặc cảnh máu nhiều nếu không phù hợp. Bài V4 nâng FX +2 dB/giảm BGM −5 dB riêng để nghe hit rõ; đo bus/cue/master, tránh clip và không đưa thành mặc định chung.

## Action Foley — 48 dry WAV bổ sung

[Bank 24 vai trò × soft/firm](../../../../rhythmic-sfx-pixel-art/assets/action-bank/README.md) · [Định tuyến hành động](../../../../rhythmic-sfx-pixel-art/references/hanh-dong-va-sfx.md). Dùng đúng chất liệu và mốc biến đổi; giữ kho cũ 384 WAV, toàn bộ mã và seed đã duyệt V4. Không thay preset, không lấy âm từ video mẫu ngoài dự án.

Kho action Foley 48 original: snapshot Library đủ PCM; checkout Git dùng `rhythmic-sfx-pixel-art/assets/action-bank/ensure_bank.py --out wav` trong thư mục bank để tái tạo đủ 48 đúng SHA manifesto, không ghi đè bank cũ.
