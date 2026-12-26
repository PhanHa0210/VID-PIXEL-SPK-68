# VID-PX — Tại sao đến ngày lại đau bụng? · V4 đã duyệt

Hà đã chốt V4 ngày 25/12/2026 lúc 17:22 (VN). Đây là **mã nguồn tổng của bài V4 đã duyệt**, không phải bản nháp hay chỉ một bộ ảnh. 21,6 giây / 648 frame / native 360×640 → 1080×1920 nearest 3× / 30 fps H264 AAC. Không voice. MP4 và bộ WAV đã giao nằm trong bản nguồn còn lưu riêng, không nhúng media nặng vào archive mã. SHA nguồn, SHA MP4 và dependency có trong [dependencies.json](dependencies.json), xem [PIX V4](PIX-Dau-Bung-Kinh-V4.json). Mẫu canonical nghỉ V6, V9, BG03 không ghi đè; chỉ đọc và khôi phục đúng blob của chúng.

## Dùng lại các lớp chuyển động

[Mã renderer thực](render.py), [timeline 103 cue](timeline_audio.json), [cổng proof](visual-preflight.json). Đọc từng hàm:
- `draw_lining`: V9 niêm mạc đang bong đã có trong lớp, mảnh bong, dải dịch kinh đi qua CTC xuống lumen âm đạo và giọt tách. Xung dịch theo nhịp co f12/36/54; nhịp thứ 3 rõ nhất. Giữ trong mask thông, không dựng xuất huyết bất thường.
- `strength`, `hfield`, `knots`, `deform`: biến dạng cục bộ cơ tử cung và lòng; hai vòi/buồng trứng không đổi, không kéo giãn cả ảnh. Tỷ lệ thu hẹp trong clip là minh họa, không phải đo sinh lý.
- `pg_layer` mô phỏng prostaglandin giải phóng gần niêm mạc. `vessels`, `CELL`, `radius`, `squeeze_marks`: mạch nuôi cơ **trong thành** có dòng tế bào, hẹp tạm trong co và giãn lại. Không nhầm với dòng kinh **trong lòng**, không vẽ mạch tắc hoàn toàn. `muscles` + pain accents đặt theo đỉnh co.
- `view`, `proj`, `overlay`: camera 3 nhịp tăng nấc f12/36/54, zoom liên tục f60→84, lock f282 sau đó cận nhanh f288–312; leader “Mạch máu nuôi / cơ tử cung” f282–329 bám cùng tọa độ trong zoom. Ép f336/372/408, mỗi nhịp tăng scale, rung tắt trong 8f; flash khu trú đúng tác động, không rung liên tục. Chữ hậu camera, HUD ngày 1→3 tách câu chốt. BG03 Hồng sữa giữ nguyên đồ bitmap canonical.
- Các mốc 1–2 ngày đầu thường đau nhất, 2–3 ngày thường dịu dần là diễn biến thường gặp, không áp cho mọi người hay khuyến nghị tự chẩn đoán. Không biến câu kết không CTA của bài thành quy định bỏ lưu ý y khoa của bài khác.

Nguồn: [Mayo Clinic về đau bụng kinh](https://www.mayoclinic.org/diseases-conditions/menstrual-cramps/symptoms-causes/syc-20374938), [NHS period pain](https://www.nhs.uk/symptoms/period-pain/), [NHS Barnsley](https://best.barnsleyccg.nhs.uk/media/5zekq3u5/period-pain-patient-information-sheet.pdf). Kiểm lại tuyên bố y khoa trước bài mới.

## Tái tạo bank âm thanh riêng

[Mã original giữ nguyên của V4](audio_new.py), [script sinh bank độc lập](generate_bank.py), [manifest WAV và seed](source/new-audio/MANIFEST.json). 3 seed original Adventure C: 684271 (bản duyệt), 684277, 684289; 150 BPM, 8 bars, 48 kHz, 4 stem. Generator không tải nhạc hay sample. Sinh stem và Foley **chưa mix** từ code, tách khỏi hình; nhóm co, ép/nhả, wet pulse/tail, mảnh bong, hạt, lock/zoom, dòng, pain, day/tape. Các wet-tail gọi lại đúng WAV gốc theo frame, không phải âm mới. Ba seed + Foley đang dùng tạo 105 WAV; manifest full nguồn có thêm 1 biến thể care cũ không dùng trong V4, không tạo/thêm vào bank duyệt chính.

```sh
python generate_bank.py --out /tmp/vid-bank-dau-kinh
# Hoặc chọn 1 seed original riêng và stem thôi
python generate_bank.py --music-only --seed 684271 --out /tmp/vid-bgm-684271
# Chỉ original Foley đã dùng trong bài
python generate_bank.py --effects-only --out /tmp/vid-foley-dau-kinh
```

Bản mix riêng V4: Lead 25%, Harmony 30%, Bass 35%, Drums 30%; BGM bus 56,234% (−5dB), SFX bus 125,893% (+2dB) của baseline V3, không duck. Giữ master chung + soft knee; đo BGM −26,8 LUFS, FX −20,2 LUFS, AAC thành phẩm −17,9 LUFS/−1,5dBTP. 103 cue khớp frame/sample. Một bài khác chọn âm lượng theo hành động và nghe/đo lại, không đổi mặc định thư viện.

## Khôi phục từ repo local

Python 3 + Pillow, numpy, scipy, fontTools, FFmpeg. Script chỉ đọc blob trong checkout, kiểm SHA256/git blob, dừng nếu không đúng; không kéo qua mạng. Base VID canonical `9869070d6b855bdacc1806b8118fdcbded74d6f7`. Có thể dùng checkout mới hơn nếu tất cả blob đúng SHA.
```sh
python prepare.py /tmp/dau-bung-kinh-v4
cd /tmp/dau-bung-kinh-v4
python check_visual_preflight.py visual-preflight.json --root .
python audio_new.py
python render.py --part 0 216 part0.mp4
python render.py --part 216 432 part1.mp4
python render.py --part 432 648 part2.mp4
ffmpeg -f concat -safe 0 -i concat.txt -i mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -b:a 256k -movflags +faststart VID-PX-Tai-Sao-Den-Ngay-Lai-Dau-Bung-V4-1080p.mp4
python qa.py
```

Dựng lại có thể khác mã hóa theo phiên bản thư viện. QA bản duyệt thật: full decode 648f/PTS, hình 360px, asset provenance, body mask và dòng mạch, chữ/diacritics và vùng safe, so sánh 103 cue/bus, MP4 có SHA trong PIX. Review visual proof thực; không khẳng định đã phát/nghe theo thời gian thực. Cổng tĩnh có 4 proof bắt buộc ở `proof/`; hình decoded toàn bài duyệt lưu riêng. Nếu đổi hình, làm proof và đánh giá lại trước render. Không sao chép nguyên công thức cho mọi bài.
