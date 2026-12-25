# VID-PX – Tinh trùng sống được bao lâu? V8

19,2 giây / 576 frame / 30fps / 1080×1920 H264 AAC faststart. Native 360×640. Không voice. BG07 vàng kem đúng canonical repo, giữ V7. Nền Git blob ca0c3f30f1e4171c21dba7ee2a4fb5fc9d07f794 tại a0e98285c9f7402f39054da0e907d2e5537960e7. Mã source exact V6 TC–CTC–AD và dynamic TT renderer V13. 

## V8
Giữ hai cụm tinh trùng trong lumen đã hiện từ f0, phi lên theo f12/f24, title đứng 60f, khóa f60 rồi một cú tiến f66–96. Bốn ID đi lên trước mốc thời gian f108/120/132/144, năm ID ở lại. Cảnh AD “SAU VÀI GIỜ”, “Nhiều tinh trùng ngừng di động” (minh họa, không ngụ ý tất cả chết hoặc thời điểm tránh thai an toàn). Chú thích CTC khi bám lại nhóm đã đi qua f300–332. Chú thích “Trong tử cung” f372–395; 0,4s sạch chữ f396–407. HUD ngày 1–5 f408–527 ở góc trái, chỉ một qualifier “Khi thuận lợi” tách xa HUD. Kết quả mới cỡ lớn “CÓ THỂ SỐNG / 3–5 NGÀY / Khi điều kiện thuận lợi” f528–575, HUD đã tắt. Bốn nhịp giảm di động và mờ xám khác nhau f468/492/504/516, không ngụ ý mọi TT chết cùng ngày 5. Tăng bốn push-in và vòng glint, scale 2.45→3.35 không lùi sau f408. 

## Audio
AAC bit-identical V7 (sha256 002baa76256a82e50070bba2d9a16d018e750dcbb18e22d8f0f15b47c6174665 theo ADTS stream). Existing BGM Adventure G537474, 150 BPM, Lead 25/Harmony 30/Bass 35/Drums 30, no duck, 73 cue chỉ từ WAV thư viện. -17.7 LUFS/-5.4dBTP. Không synth.

## Phục hồi và dựng

Bản Git giữ nguyên mã vẽ, mã phối, QA và timeline của bản V8 đã duyệt. Không lưu album hay đổi tên component mặc định. `dependencies.json` ánh xạ từng file tài sản vào **đúng blob đã có** trong checkout canonical (bao gồm stem/WAV do dự án cung cấp), với SHA-256. Cất riêng mã TT V13 chính xác và proof của bài vì cần cho cổng kiểm. Không kéo nhạc từ nguồn bên ngoài và không tạo nhạc/SFX mới. Không cập nhật source BCS hoặc bản V1–V7.

Chạy với Python có Pillow, NumPy, scipy, fontTools, và FFmpeg; từ thư mục chứa README:

```sh
python prepare.py /tmp/tinh-trung-song-v8
cd /tmp/tinh-trung-song-v8
```

`prepare.py` chỉ đọc các tệp ở repo local, kiểm SHA và sao sang thư mục dựng mới; không tải qua mạng. Không tự sửa file nếu dependency thiếu/sai. Dùng bản checkout có blob được ghi trong manifest; pin gốc là `a0e98285c9f7402f39054da0e907d2e5537960e7`.

Lệnh dựng bên dưới tái dựng nội dung từ mã và tài sản; không hứa MP4/AAC byte-identical nếu đổi bản FFmpeg. Bản giao đã giữ nguyên AAC V7, còn SHA MP4 thực và report PIX đã lưu trong manifest. Để chạy QA gốc kiểm cả hash ADTS, cung cấp đúng bản MP4 đã duyệt (kèm dựng mix từ stem), hoặc đảm bảo AAC tái tạo khớp; không hạ tiêu chí chỉ để pass trên bản encode khác. Không đính lại MP4/AAC/video nháp trong Git. Lưu ý proof `comparison.png` của cổng tĩnh và ba ảnh wide/close/phone là bằng chứng đã kiểm; không coi technical QA là kiểm thẩm mỹ/phát âm thanh liên tục.

```
python check_visual_preflight.py visual-preflight.json --root .
python mix_existing.py
python render.py --part 0 192 part0.mp4
python render.py --part 192 384 part1.mp4
python render.py --part 384 576 part2.mp4
ffmpeg -f concat -safe 0 -i concat.txt -i mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -b:a 256k -movflags +faststart VID-PX-Tinh-Trung-Song-Bao-Nhieu-Ngay-Trong-Am-Dao-V8-1080p.mp4
python qa.py
```
Bản giao thực tế map AAC stream copy từ V7. Source tái tạo mix WAV bằng các stem/hiệu ứng hiện có. QA full decode, PTS, 5184 centroid trong lumen, các pose dừng, camera monotone, label/hud, audio stream SHA. Kiểm decoded frames cỡ 360px; không xác nhận phát/nghe thời gian thực. Nguồn lâm sàng trong PIX JSON. Bản nguồn này được lưu trong repo; MP4 giao vẫn lưu riêng.
