# Ngón tay bé hình thành thế nào? · V11 đã chốt 26/12

Mã tổng đúng bản duyệt, 16,8s/504f, native 360×640 nearest 3×, 1080×1920/30fps, không voice. Không phải mẫu phôi chung hoặc trajectory bắt buộc cho bài khác. Các bản V1–V10 không nâng thành bản lưu; video và ZIP gốc vẫn giữ riêng. Chỉ dùng dữ liệu, hiệu ứng và nhạc gốc đã được phép. Tìm chính xác tên/sha trong mục lục bản lưu.

## Tái dựng
Cần Python 3 + numpy, scipy, Pillow, fontTools; FFmpeg/libx264/AAC. Từ thư mục này (checkout Git chứa các mẫu approved V4 + Foley bank):
```sh
python prepare.py --out /path/to/new-empty-workdir
cd /path/to/new-empty-workdir
python verify.py
python animate.py
ffmpeg -y -v error -i picture.mp4 -i audio/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -af volume=0.5dB -c:a aac -b:a 192k -movflags +faststart -t 16.8 VID-PX-Ngon-Tay-Be-Hinh-Thanh-V11-1080p.mp4
ffmpeg -hide_banner -nostats -i VID-PX-Ngon-Tay-Be-Hinh-Thanh-V11-1080p.mp4 -vn -af loudnorm=I=-18:TP=-1.5:LRA=6:print_format=json -f null - 2>audio/final_loudness.log
python qa_final.py
```
`prepare.py` kiểm byte SHA, lấy exact 8 asset/typography canonical, 15 Foley + manifest từ stock action-bank (checkout Git thiếu WAV thì tự tái tạo đủ 48 bản gốc và kiểm SHA qua ensure_bank.py) và tái tạo chỉ 684277 với generator V4 đã lưu. Helper/config đúng phiên bản có scope project, không ghi đè stock. Tái tạo world từ exact mask V6. `verify.py` kiểm exact RGB 21 mốc và 31 tư thế co ngón, 3 PCM hash và 60 onset. Giữ bản MP4 duyệt bằng hash; encode ở môi trường khác có thể đổi byte dù hình/PCM khớp. Nếu đang có bản V10 được phép thì copy đúng AAC từ V10 (SHA ADTS trong dependencies), không bắt buộc cho rebuild nội dung. Không sao chép MP4, stem WAV, hoặc 15 WAV đã có vào thư mục bản lưu.

## Chuỗi hành động tham chiếu
- f18,36: nhấn điểm túi thai bằng viền/optical glow và cam nhỏ, không gọi là nhịp tim. f48–82 khóa/zoom, f82–119 mầm tay đung đưa nhẹ tại gốc, leader bám mô.
- f144/156/180/186/192: 5 dải mô ngưng tụ và mầm phát triển thật trong mask, 2 chậm rồi 3 nhanh, cue mềm đúng vật liệu, camera hướng điểm tăng trưởng.
- f252/264/288/300: 4 vùng mô kẽ thực sự thoái triển, tế bào minh họa nằm đúng điểm mất mô (distal → proximal); f294 secondary ở vùng 3, không phải khe thứ 5. f336/348/372/378: các kẽ sâu dần bằng contour thực, gờ sáng theo bờ lùi, đầu ngón phản ứng nhẹ, cue release; cuối f420 5 ngón, f427–457 flex nhỏ độc lập, cổ tay/palm không nhúc nhích, không thêm SFX.
- HUD compact top-left nguyên module `tua-nhanh-pixel`, chỉ lúc tua ước tính tuần thai ~7→8→9–10; 2 pass scratch tùy cảnh, alpha hand +3px protected; không ghi đè module. Khoa học: tuổi thai tính từ kỳ kinh cuối, mốc chỉ minh họa; mô kẽ thoái triển có apoptosis và nhiều cơ chế khác, không định lượng tế bào thật, không cắt/rạch, không diễn giải co ngón như bằng chứng chính xác của tuần thai.
- Nhạc gốc Adventure C 684277/150 BPM, 8 bar, 25/30/35/30, BGM -7 dB và SFX +2 dB, no duck. 60 cue thật sự ăn hành động; thử 101 cue và seed mới bị bác, quay lại nhạc cũ. KHÔNG ứng dụng mức âm/số cue này bắt buộc cho clip khác.

## Bằng chứng
`approved-qa.json` ghi audit bản giao thật: 504f full decode, 772 text bbox, 402 palm+adjacent vùng macro và 84 final palm đều 0 vi phạm, 31 local flex pose có 1 connected mask/4 khe mở. AAC -17,47 LUFS/-1,52dBTP, copy chính xác V10. Tư thế tối đa 3,8° (~4,47 native px); không kéo dài phim. Kiểm chủ quan nghe và playback liên tục còn pending; anh đã tự xem và chốt V11. Không tự gán PASS cho phần nghe. Xem [bài học tái dùng](../../../references/bai-hoc-v11-hanh-dong-am-camera.md).
