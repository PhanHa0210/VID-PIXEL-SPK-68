# Video và mã nguồn đã lưu · từ 17/12/2026

Tra theo **đúng phiên bản**. MP4 bản giao lưu ở Library, cùng mã dựng tổng (ZIP riêng, hoặc bản lưu độc lập trong Git) nếu kiểm được. Không cần tách từng chi tiết; chỉ đưa vào kho mẫu mặc định khi người dùng duyệt riêng. Không thay vai trò của [mã dựng và âm thanh đã tối ưu](ma-dung-va-am-thanh-da-toi-uu.md) cho các bài cũ.

**Phân loại:** có cặp nếu tìm và đối chiếu được MP4 với mã đúng bản. “Chưa xác minh mã tổng” không khẳng định bản nguồn chưa từng tồn tại. Ngày theo giờ Việt Nam. Chỉ giữ bản cuối/mới nhất liên quan; bản Nghén V21 là tạm. Các đề đã tạm gác hoặc chưa qua duyệt (ví dụ bản ngón tay, khí hư riêng cho thai kỳ, que thử một vạch đang tạm dừng) không thêm làm mẫu tại đây.

## Có cả video và mã nguồn

### Tinh trùng sống được bao lâu? · 24–25/12
V8 đã được anh duyệt. Bản dựng cuối và mã tổng đã đối chiếu SHA; chỉ dùng bài này làm tham chiếu nhịp/đường đi đúng ngữ cảnh, không ghi đè asset mặc định hoặc lưu V1–V7 làm mẫu. Tách tên vị trí, HUD thời gian và kết quả để hình thở; giữ thuần cơ chế mô phỏng.

- MP4: `VID-PX-Tinh-Trung-Song-Bao-Nhieu-Ngay-Trong-Am-Dao-V8-1080p.mp4` (19,2 s; 576f; H264/AAC 1080×1920 @ 30). SHA-256 `5a0224cc6faabb7073a9630ac976a83f417f2ac8669a60909fdfa97761a54a70`.
- Mã tổng: [README và renderer V8](../examples/ma-dung-da-luu/tinh-trung-song-v8/README.md) trong repo; bản lưu độc lập `VID-PX-Tinh-Trung-Song-V8-Checkpoint.zip`. SHA-256 `6cb8c2bceed22f1e4c24c45d5c75a0a2a51efdeeef3a8d0a638c72e21babad28`. Có README/lệnh dựng, render.py, mix_existing.py, timeline, lớp TC–CTC–ÂĐ, mã động TT V13, BG07, Nunito, component tua, stem/SFX đã có, proof và PIX QA. Repo lưu code, timeline và bằng chứng tĩnh; materialize dependency kiểm SHA từ tài sản canonical có sẵn. Không đính lại MP4/ZIP, stem hoặc WAV trùng vào Git.
- Proof: `VID-PX-Tinh-Trung-Song-V8-Decoded-360.png` (ảnh từ MP4 giao).
- Tối ưu rút ra: cho nhóm chủ thể đã ở đúng vùng giải phẫu có **hai nhịp vận động** ngắn, giữ title rồi khóa và **một** push-in mượt. Nhãn “Trong âm đạo” trước; “Một số đã vượt qua”/CTC khi chuyển bám nhóm đã đi qua rồi “Trong tử cung”. Cất nhãn vị trí trước HUD ngày, tắt HUD trước kết quả lớn; không đè chữ lên mục đang theo dõi. Từng cá thể ngừng/quẫy yếu lệch nhịp; camera cuối tăng cận và giữ, không kéo lùi nếu làm mất đích/nhịp. Đây là lựa chọn có chủ đích, không bắt buộc hai cụm/bốn cá thể cho bài khác.
- Giới hạn khoa học: “Sau vài giờ” nhiều TT giảm/ngừng di động trong âm đạo, không phải mọi TT chết hay tránh thai an toàn; “Có thể sống 3–5 ngày” ở đường sinh dục sâu hơn khi thuận lợi, không phải đúng hạn mọi TT chết. Motion stop là minh họa giảm di động, không xác định khả năng sống. Không biến số nhóm/mốc nhịp thành thống kê sinh học.
- Bản phối riêng của bài: Adventure G 537474, 150 BPM, 25/30/35/30 (lead/harmony/bass/drums), no duck; 73 lớp cue từ file WAV có sẵn. Không quy thành preset bắt buộc. Rebuild theo README bằng audio hiện có; bản giao giữ nguyên AAC V7. PIX kiểm 5.184 vị trí tâm trong mask, nhiều khung đã đọc ở cỡ 360, HUD/sub, camera tăng dần, decode đầy đủ; không xác nhận đã nghe/phát liên tục thời gian thực.

### Bao cao su mắc lại · 23/12
Bản cuối hiện hành; chưa biến cả clip thành mẫu mặc định. Cùng một góc cận từ kích ứng sang giả định tinh dịch tràn; không lùi rồi zoom lại. Sub trực tiếp. Có renderer, lớp vẽ, timeline, nhạc/SFX và QA.

- MP4: `VID-PX-Bao-Cao-Su-Mac-Lai-V11-1080p.mp4` (18.00 s).
- Mã tổng: `VID-PX-Bao-Cao-Su-Mac-Lai-V11-Ma-Nguon.zip`.

### Tại sao lại nghén khi có thai? · 22/12
Chốt tạm; phối cảnh cửa sổ chưa duyệt làm mẫu. Pose vẽ theo frame, camera theo hạt GDF15, dây chú thích theo hạt dẫn đầu; dùng như tham khảo diễn hoạt, không lấy nền cửa sổ làm chuẩn.

- MP4: `VID-PX-Tai-Sao-Lai-Nghen-Khi-Co-Thai-V21-537474-150BPM-1080p.mp4` (17.83 s).
- Mã tổng: `VID-PX-Nghen-V21-Ma-Nguon-Tong-Tham-Khao.zip`.

### Tại sao thai ngoài tử cung? · 17/12
V20 đã duyệt; mẫu độc lập trong Git. Có renderer, bản phối, dry stems, timeline và replay.py; MP4 hai phần ghép đúng SHA đã giao.

- MP4: `VID-PX-Tai-Sao-Thai-Ngoai-Tu-Cung-V20-1080p.mp4` (26.20 s).
- Mã tổng: [README và replay.py](../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/README.md) trong Git main `1a7bed2`.

## Có MP4, chưa xác minh được mã tổng

### Tại sao lại có khí hư? · 21/12
Bản chung V9 mới nhất đã gửi; không nhầm bài khi có thai. Vệt dịch trong/trắng, cổ tử cung, thành âm đạo và tế bào cũ theo một mặt cắt; Adventure G 487480 của bài.

- MP4: `VID-PX-Tai-Sao-Lai-Co-Khi-Hu-V9-1080p.mp4` (18.80 s).
- Mã tổng: Có MP4 và proof 360 px, chưa tìm lại đúng mã dựng V9. ZIP Khí hư V9 PNG/SVG là carousel DES.

### Gel bôi trơn hoạt động thế nào? · 21/12
V16 mới nhất đã gửi, chưa chốt riêng toàn bài. Ba nhịp giọt, màng gel lan rồi giảm ma sát; dùng để xem hình, không dùng làm mặc định.

- MP4: `VID-PX-Gel-Boi-Tron-V16-1080p.mp4` (14.40 s).
- Mã tổng: Có MP4. Kho có vài component tham chiếu; chưa tìm lại mã dựng tổng V16.

### Tránh thai hằng ngày hoạt động thế nào? · 18/12
V12 đã chốt. Foil bật 2–5; cận lớp dịch và hai cú zoom ép–nhả; dùng làm khung tham chiếu, không gán mốc sống cứng.

- MP4: `VID-PX-Tranh-Thai-Hang-Ngay-Hoat-Dong-The-Nao-V12-1080p.mp4` (25.97 s).
- Mã tổng: Lúc đó đã báo lưu mã dựng ở kho làm việc; chưa tìm lại mã tổng trong workspace hiện tại, Library hay Git main.

### Mấy tuần thì có tim thai? · 18/12
V20 Viewport đã gửi; mẫu hiệu ứng tua đã lưu riêng. Tua toàn màn hình nối vào nhịp tim 2–5, cùng khung; tránh dùng nhầm bản V20 không có hậu tố.

- MP4: `VID-PX-May-Tuan-Thi-Co-Tim-Thai-V20-Viewport-1080p.mp4` (16.60 s).
- Mã tổng: Thư viện tua có phần dùng chung, chưa tìm lại mã dựng tổng đúng bản hậu tố Viewport.

### Quan hệ khi có thai, tại sao ra máu? · 18/12
V24 mới nhất đã gửi, chưa chốt làm mẫu nguyên bài. Nhịp giọt còn đủ, bỏ khoảng trống; cảnh cảnh báo là nhánh riêng, không suy diễn tiến triển.

- MP4: `VID-PX-Quan-He-Khi-Co-Thai-Tai-Sao-Ra-Mau-V24-1080p.mp4` (20.90 s).
- Mã tổng: Có MP4 đúng 20,9 s; chưa tìm lại được mã dựng tổng V24.

### Sau quan hệ bao lâu thì có thai? · 17/12
V12 đã gửi; dùng làm đối chiếu góc máy. Cùng góc máy theo tiến trình; phân biệt mốc theo quan hệ và theo rụng trứng.

- MP4: `VID-PX-Sau-Quan-He-Bao-Lau-Thi-Co-Thai-V12-1080p.mp4` (31.67 s).
- Mã tổng: Có MP4 V12; chưa tìm lại mã dựng tổng đúng V12 trong workspace hiện tại, Library hay Git main.

## Phục hồi và kiểm nhanh

- Trong thư viện dự án đã được cấp quyền, tìm đúng tên và phiên bản đã ghi. Không để ID riêng hay URL tải tạm vào Git công khai. Đối chiếu tên và checksum nếu cần ghép lại.
- Nghén V21: gói tổng đã ghép trên V17: V18 là âm, V19 camera, V20 cửa sổ/nhãn GDF15, V21 cửa sổ Hà Nội. Không xóa năm nguồn gốc; ZIP tổng có README, danh sách nguồn, renderer, tài sản, stem, SFX và bản AAC.
- BCS V11: chạy lệnh dựng/phối trong README của ZIP. Mặt cắt nghỉ V6 và chuẩn chữ là mẫu chung riêng; đoạn vẽ BCS và hiệu ứng của video vẫn là mã của bài, không thay mặc định.
- Thai ngoài tử cung V20: dùng `replay.py --materialize` để ghép MP4 gốc từ Git, không mã hóa lại. Học kỹ thuật trên bản sao; không sửa snapshot.
