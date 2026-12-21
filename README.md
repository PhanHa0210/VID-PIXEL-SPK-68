# Skill video Pixel Art sản phụ khoa

Bộ skill hỗ trợ viết kịch bản, vẽ mặt cắt và hoạt ảnh, dựng góc máy theo nhạc, phối BGM và SFX, đặt chữ tiếng Việt và kiểm video dọc. Mẫu chính là [Vòng tránh thai hoạt động thế nào?](tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md). Khán giả mặc định là phụ nữ Việt Nam 20–35 tuổi ở Hà Nội.

## Cài và thử

Cần Python 3.12, Node.js 18 trở lên, Git và FFmpeg có H.264 và AAC. Đặt FFmpeg trong PATH hoặc truyền đường dẫn qua `--ffmpeg`. Mở terminal tại thư mục chứa README rồi chạy:

```powershell
python tools/setup.py
.\.venv\Scripts\python.exe -B tools/smoke.py
```

Trên macOS hoặc Linux, dùng `python3.12 tools/setup.py` và `.venv/bin/python -B tools/smoke.py`. Lệnh cài tải các gói Python và hai công cụ âm thanh vào thư mục cục bộ. Lệnh kiểm tra tạo BGM, phân tích lưới beat, biên dịch timeline, phối SFX, dựng 60 khung có tiếng và kiểm MP4 ở `output/smoke/`. Có thể dùng bản Chipgen và SFX Tool đã cài bằng tham số `--chipgen` và `--sfx-tool`. [Chipgen](https://github.com/888wing/8bit-music-generator) · [SFX Tool](https://github.com/OpenRootdev/sfx-tool)

Nếu dùng lồng tiếng, chạy `python tools/setup.py --voice` để cài VieNeu trong môi trường riêng. Lần tạo giọng đầu tải mô hình. Script và preset nữ Bắc **Ngọc Huyền** được mô tả trong hướng dẫn. Video mặc định chỉ dùng BGM và SFX. [Hướng dẫn giọng](tao-video-pixel-art-y-khoa/references/giong-bac-va-phu-de.md)

## Bắt đầu bài mới

Mở chính thư mục này làm workspace trong Codex rồi gửi chủ đề, thông tin muốn làm rõ và yêu cầu riêng về nhạc hoặc chữ nếu có. Quy trình nằm trong [AGENTS.md](AGENTS.md) và [skill sản xuất](tao-video-pixel-art-y-khoa/SKILL.md). Codex đọc brief, kiểm nguồn, lên luồng hình, dựng và kiểm video trong workspace. Lệnh kiểm tra ở trên dựng ví dụ có sẵn.

| Phần | Nơi tra |
|---|---|
| Khán giả và nhân vật | [Audience Direction](audience-character-direction/SKILL.md) · [Character Design](character-design-pixel-art-y-khoa/SKILL.md) |
| Lát cắt, sprite, font và hiệu ứng dùng lại | [Thư viện tài sản](tao-video-pixel-art-y-khoa/references/thu-vien-tai-san.md) |
| Góc máy và âm thanh theo beat | [Camera](camera-shot-direction-pixel-art/SKILL.md) · [Rhythmic SFX](rhythmic-sfx-pixel-art/SKILL.md) |
| Chữ, giải phẫu, tiếng và vùng che Reels/TikTok | [PIX – kiểm thử bắt buộc](kiem-thu-video-pixel-art/SKILL.md) · [Chuẩn chữ](tao-video-pixel-art-y-khoa/references/chuan-chu-vid-px.md) |

Các video ví dụ dự án nằm trong `tao-video-pixel-art-y-khoa/assets/`. Mẫu chính là bài vòng tránh thai, kèm ví dụ siêu âm, que thử thai, phôi làm tổ, thai ngoài tử cung, nhau thai và [Thai lớn lên khi vòng hết hạn V7](tao-video-pixel-art-y-khoa/references/mau-vong-het-han-v7.md). Giấy phép font đi cùng tệp font. Các công cụ bên ngoài được tải từ kho nguồn riêng.

Hai hồ sơ [Cách tinh trùng gặp trứng V11](tao-video-pixel-art-y-khoa/references/mau-tinh-trung-gap-trung-v11.md) và [Ngày có kinh V9](tao-video-pixel-art-y-khoa/references/mau-ngay-co-kinh-v9.md) đi kèm video gốc và bảng cue.

## Đưa lên Git

Tạo repo trống trên GitHub rồi chạy từ thư mục này. Thay URL bằng repo của bạn.

```sh
git remote add origin https://github.com/TEN-TAI-KHOAN/TEN-REPO.git
git push -u origin main
```
