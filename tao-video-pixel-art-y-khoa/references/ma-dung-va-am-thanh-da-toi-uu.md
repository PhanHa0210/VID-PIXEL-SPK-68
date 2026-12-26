# Mã dựng, timeline và phối âm đã tối ưu

Khi cần tái dựng một cảnh hoặc học chính xác nhịp cam, ngoài [mã component](ma-ve-component.md), tra [bản lưu 15-12-2026](../examples/ma-dung-da-luu/2026-12-15/DOC-TRUOC.md). Bản lưu gồm mã dựng theo phiên bản, thư viện ảnh và các mốc chữ–cam–SFX, cùng 6 track phối âm cuối. Cách chọn: lấy video đã duyệt làm chuẩn; bản thử chỉ để xem cách làm, không nâng thành mẫu mặc định.

V11 Gặp trứng và V9 Ngày có kinh có timeline, video và audio thật, nhưng chưa tìm thấy mã dựng toàn bài gốc trong workspace. Component tái dựng được ghi rõ trong danh mục. Tampon V4 và Ngực V21 có mã dựng gốc. Với Rụng trứng V13 và Đầu dò V9, giữ đúng tham chiếu theo phiên bản và xem ghi chú đầu vào audio khi xuất lại.

## Rút ra ngoài / Sao vẫn có thai? · V13 đã duyệt

[Bản lưu độc lập](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/README.md) · [Mã dựng và phối SFX](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/render.py) · [9 đoạn, 43 mốc âm](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/timeline.json) · [Kiểm tra và phục hồi dự án](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/run.py).

Nhấn tại điểm tiếp xúc, một cú khóa–zoom vào vệt dịch, bảy lượt hiện xen nhấn, ba nhịp tăng tốc và hai cận cảnh trước câu chốt. Nhạc Adventure C, seed 603563, 142 BPM. Có 4 lớp nhạc, bản nhạc tổng, MIDI và AAC của bản duyệt. Gói này nằm riêng, không cần mở bản lưu ngày 15-12-2026.

[Video mẫu V13, đúng MP4 bản duyệt](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/VID-PX-Rut-Ra-Ngoai-Sao-Van-Co-Thai-V13-1080p.mp4) · [Tái dùng nhạc và cách ghép tiếng cho bài kế](../examples/ma-dung-da-luu/rut-ra-ngoai-v13/README.md#tham-chiếu-cho-video-tiếp-theo).

## Xét nghiệm máu beta-hCG V9 đã duyệt

[Bài học phối âm và kiểm video](mau-xet-nghiem-mau-beta-hcg-v9.md). Nhạc Adventure F, seed 907283, 142 BPM riêng của V9. Bài kế tiếp lấy mẫu V13 theo yêu cầu của Hà thì dùng Adventure C, seed 603563.

## Nấm âm đạo phát triển thế nào? · V15 đã duyệt

[Bản lưu + kiểm/khôi phục](../examples/ma-dung-da-luu/nam-am-dao-v15/README.md) · [MP4 duyệt](../examples/ma-dung-da-luu/nam-am-dao-v15/VID-PX-Nam-Am-Dao-Phat-Trien-The-Nao-V15-1080p.mp4) · [Ghi chú V15](mau-nam-am-dao-v15.md). Giữ nguyên bốn stem lossless Adventure C 603563/142 BPM từ mẫu Rút ra ngoài V13; âm phối của bài này nằm trong MP4 V15.

### Mẫu dọc V17: mỏ vịt, máu báo thai, viên đặt

[Mỏ vịt V17](../examples/ma-dung-da-luu/mo-vit-v17/README.md) · [Máu báo thai V17](../examples/ma-dung-da-luu/mau-bao-thai-v17/README.md) · [Viên đặt V17](../examples/ma-dung-da-luu/vien-dat-am-dao-v17/README.md). Dùng [trình kiểm và dựng lại từ local skill](../examples/ma-dung-da-luu/replay_v17.py). MP4 gốc và AAC giữ nguyên, mã dựng lại kiểm pixel ở khung mẫu; dry stem cùng seed lưu riêng lossless cho hai bài mới và dùng lại kho V16 cho Viên đặt. Không chọn các giá trị timing của một video làm preset chung.

## Tại sao thai ngoài tử cung? · V20 đã duyệt
[Bản lưu độc lập và MP4](../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/README.md) · [Bài học](mau-thai-ngoai-tu-cung-v20.md) · [Component](../assets/thu-vien/voi-trung-v20/README.md). 4 stem lossless Adventure G, 727209/142 BPM, 50/35/40/35, không duck của riêng clip; có mã phối, marker 3 soạt/zoom, timeline và proof phồng–rách–rỉ.

## Tại sao đến ngày lại đau bụng? · V4 đã duyệt (25-12-2026)

[Bản lưu độc lập và phục hồi](../examples/ma-dung-da-luu/dau-bung-kinh-v4/README.md) · [Mã dựng](../examples/ma-dung-da-luu/dau-bung-kinh-v4/render.py) · [Mã âm riêng](../examples/ma-dung-da-luu/dau-bung-kinh-v4/audio_new.py) · [103 cue](../examples/ma-dung-da-luu/dau-bung-kinh-v4/timeline_audio.json) · [PIX](../examples/ma-dung-da-luu/dau-bung-kinh-v4/PIX-Dau-Bung-Kinh-V4.json).

Cảnh co cơ cục bộ, từng xung dòng kinh **trong lòng** qua CTC/âm đạo, mạch nuôi cơ **trong thành** bị hẹp tạm khi co và giãn lại; ba nhịp mở, cam tăng nấc, reticle rồi leader bám theo mạch cả lúc zoom. HUD 1→2→3 ngày, đau thường dịu sau 2–3 ngày. Minh họa cơ chế hay gặp, không áp mức co/giãn hoặc mốc ngày cho mọi người. BG03, 21,6 s, 648f. Công thức phối đã duyệt riêng bài này: Adventure C 684271/150 BPM, stem 25/30/35/30, BGM bus −5 dB; SFX +2 dB, không duck. Không đổi mặc định toàn thư viện.

## Ngón tay bé hình thành thế nào? · V11 đã duyệt (26-12-2026)
[Mã tổng và khôi phục](../examples/ma-dung-da-luu/ngon-tay-be-v11/README.md) · [Timeline](../examples/ma-dung-da-luu/ngon-tay-be-v11/audio/timeline_audio.json) · [Bài học](bai-hoc-v11-hanh-dong-am-camera.md). 5 dải ngưng tụ, 4 vùng mô kẽ mất đúng mask, 4 khe sâu dần, 5 ngón co/nhả nhẹ cuối. 2 nhịp mở, label theo điểm neo, HUD stock và scratch adapter tùy cảnh, all-frame social vùng hoạt động. 16,8s, 60 cue; không ép số cue/seed/mix. Chỉ lưu V11, không thay anatomy chung.
