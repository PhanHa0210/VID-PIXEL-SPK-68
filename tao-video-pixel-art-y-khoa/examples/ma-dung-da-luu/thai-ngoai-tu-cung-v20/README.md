# Tại sao thai ngoài tử cung? · V20 đã duyệt

[MP4 gốc, phần 01](VID-PX-Tai-Sao-Thai-Ngoai-Tu-Cung-V20-1080p.mp4.part01) + [phần 02](VID-PX-Tai-Sao-Thai-Ngoai-Tu-Cung-V20-1080p.mp4.part02) · [Timeline 30 fps](timeline.json) · [Bản phối chốt](bgm-config.json) · [Hình 360 px đối chiếu V19–V20](proof-decoded-v19-v20.png). Bản duyệt 26,2 s, 786 khung, nền BG05 Hồng kem đứng yên; không lồng tiếng. Chuyển động trong vòi, từ thụ tinh đến điểm phôi bám và biến chứng minh họa, dùng cùng một mặt cắt và địa điểm giải phẫu xuyên suốt. Đây là gói riêng; không thay mẫu V05 hay preset video chung.

**Mở MP4 gốc từ Git:** chạy `python -B replay.py --materialize /tmp/VID-PX-Tai-Sao-Thai-Ngoai-Tu-Cung-V20-1080p.mp4`. Công cụ ghép hai phần và xác minh SHA-256. Đây là chính MP4 đã duyệt, không chuyển mã. Các video V17 đi kèm vẫn mở trực tiếp như trước.

| Cần học lại | Mốc và bài học dùng lại |
|---|---|
| Ba tiếng «soạt» ở cùng điểm tiếp xúc | Khung 74, 79, 85 (2,47 / 2,63 / 2,83 s). Máy thực sự tiến từng nấc 1,063× → 1,218× → 1,378× → 1,556×, giữ giữa các nhịp, không nhảy ra; điểm chạm của con cuối cố định tương đối, chữ và BG không đổi theo máy. [Khung so sánh](mau-ba-nhip-soat.png). |
| Vòi khỏe → đoạn từng bị viêm | Trứng/phôi đi qua mốc mô khỏe trước. Từ khoảng 9 s, cho thấy đối lập lông chuyển nhiều/đều với vùng vòi hẹp nhưng còn thông, ít lông cử động yếu. Màu hồng cam cục bộ thuộc thành, chỉ một nhịp viền khi phôi sượt; không vẽ nút chặn; không ngụ ý va chạm dẫn ngay đến làm tổ. Để nhãn cách hình, đầu đường chỉ bám đúng mô. |
| Thời gian và áp lực | Phôi tiếp tục đổi hình khi trôi, sau đó mới bám và phát triển. Dùng preset có sẵn `tua-nhanh-pixel` ở góc **dưới trái cho riêng V20**, nhìn đồng thời icon/chữ/vệt quét và biến đổi thật. Không dùng số ngày tự gán. Nhịp căng tăng dần; thành phồng rộng nhưng bề dày mô mỏng hơn. |
| Rách → tia ngắn → rỉ | Giữ cận ổn định tại khe, hai mép rách mở tách cùng điểm; tia gọn và ít giọt ra ngoài ngay sau POP, chuyển dần sang vệt rỉ theo trọng lực cùng nguồn. Chỉ lùi sau khi thấy khe (~17,5 → 18,3 s). [Hình cận](mau-rach-phun-ri.png). Đây là biến chứng **có thể** xảy ra; khi đổi câu chuyện, xác minh cơ chế, dấu hiệu và câu chỉ dẫn lại bằng nguồn y khoa. |
| Nhạc chốt | Adventure, G trưởng, seed 727209, 142 BPM, 8 ô nhịp lặp. Lead/Harmony/Bass/Drums **50/35/40/35**; thông thấp dịu Lead 3420 Hz, không duck khi SFX. Tách bản nhạc và Foley, không lấy nhạc từ MP4 đã phối. Bốn stem FLAC lossless và MIDI thuộc cùng một bản; MP4 giữ đúng AAC đã duyệt. |

## Dùng mã thư viện

- [Component vòi trứng, ba nhịp lens/soạt và đường chỉ](../../../assets/thu-vien/voi-trung-v20/README.md) là lớp tách; nền, video, lời nhãn không nhập chung.
- `python -B replay.py`: kiểm SHA MP4, 28 khung RGB từ mã dựng, từng stem lossless. `python -B replay.py --frame 526 /tmp/khung.png`: xuất một khung đã dựng.
- `python -B replay.py --export /tmp/thai-ngoai-tu-cung-lam-lai.mp4`: chạy với Python/Pillow/NumPy/SciPy + FFmpeg; dựng hình từ mã và sao AAC nguyên bản. Thêm `--remix` để chạy `audio.py` từ stem gốc và Foley nếu muốn sửa mix. Encoder mới có thể cho bitstream khác MP4 đã duyệt. Dữ liệu phục hồi và mã chỉ dùng tài sản ở trong skill này; không cần giữ các thư mục clip cũ bên ngoài.
- Nguồn nội dung của video: [NHS](https://www.nhs.uk/conditions/ectopic-pregnancy/), [RCOG](https://www.rcog.org.uk/for-the-public/browse-our-patient-information/ectopic-pregnancy/), [Mayo Clinic](https://www.mayoclinic.org/diseases-conditions/ectopic-pregnancy/symptoms-causes/syc-20372088?lang=en). Tỉ lệ mô, điểm hẹp, trục camera và tốc độ tua chỉ dành cho sơ đồ dựng hình, không dùng như phép đo hay diễn tiến lâm sàng.

**Chỉ chỉnh âm:** [luồng độc lập, knob và ví dụ giữ hình](../../../references/luong-am-thanh-vid-px.md) · [47 cue chỉnh được](sound-cues.json) · [17 file hiệu ứng rời + nghe thử](../../../assets/thu-vien/sound-effect/README.md).
