# Cổng chuẩn hình trước diễn hoạt — VID-PX

## 1. Tìm mẫu đúng trước khi vẽ
- Tra thư viện và bản người dùng đã duyệt theo vật, góc nhìn, tình trạng giải phẫu và chỗ tương tác; ghi ID/phiên bản, đường dẫn, checksum. Không tự thay nếu đã có mẫu chuẩn.
- Khi thiếu hình, tìm nhiều ảnh tham chiếu y khoa/đời thường đáng tin cậy. Ghi nguồn, tuổi thai, góc nhìn, vật liệu và các đặc điểm bắt buộc. Ảnh tham chiếu chỉ để nghiên cứu; kiểm quyền sử dụng trước khi lấy làm tài sản.
- Với tài sản mới khó, tạo bảng mẫu tĩnh theo kiểu Pixel của các bài đã duyệt, cân đối và tự nhiên. Ưu tiên phác bằng ảnh mẫu đẹp rồi chuyển thể, không lấy các hình khối tạm bợ làm bản cuối. Không sao chép hình méo của bản nháp.

## 2. Phối cảnh và tính địa phương (bắt buộc khi vẽ bối cảnh mới)
- Chốt điểm nhìn trước khi vẽ: vị trí người quan sát/camera (đang đứng hoặc ngồi, tầng nào, cao bao nhiêu so với sàn/cửa), hướng nhìn, đường chân trời, trục phối cảnh và khoảng cách thực tế. Một cảnh nhìn từ cửa sổ phải cùng cao độ với khung cửa, tầm mắt, hướng chiếu sáng và vật che; không lấy ảnh mặt tiền thẳng, ảnh chụp drone hay phong cảnh toàn cảnh rồi đặt sau cửa nếu góc không khớp.
- Với video đời thường cho tệp Hà Nội, đối chiếu hình tham khảo hiện đại đúng địa phương và loại không gian (ngõ/khu dân cư/chung cư/nhà phố). Năm cụ thể do người dùng yêu cầu thì tìm tham chiếu cùng giai đoạn; không suy diễn một địa chỉ nếu không có căn cứ. Kiểm các dấu hiệu thực tế như chiều cao liền kề, nhà ống, ban công, cây và các đồ dùng hiện đại tùy khu vực, không mặc định phong cảnh quê hoặc skyline du lịch.
- Nếu góc nhìn chưa thuyết phục, làm lại bản tĩnh ở đúng khung camera; không cứu hình bằng crop, lặp/mirror ảnh, kéo giãn cạnh hoặc che bằng hiệu ứng. Giữ cảnh trong và cảnh ngoài là các lớp riêng, có chiều sâu hợp lý. Nền phải phục vụ chủ thể, không lấn nét mặt hay hành động.
- Bài Nghén 22/12/2026 là ví dụ *chưa chốt cảnh*: dù ảnh nhà phố phù hợp Hà Nội hơn, người dùng vẫn thấy góc nhìn qua cửa sổ chưa thật. Không lưu ảnh cửa sổ V21 thành asset chuẩn, không coi việc tìm ảnh thật là bằng chứng tự động đạt phối cảnh.

## 3. Duyệt hình trước khi dựng chuyển động

Với tài sản chủ đạo hoặc lỗi đã lặp, đi qua [cổng tham chiếu và bằng chứng](cong-tham-chieu-va-bang-chung.md): đọc khung đích thật, khóa chính tệp loader dùng; so cạnh cùng tỷ lệ cả trước và sau thay pose/crop/zoom. PNG trong thư viện chỉ chứng minh đã lưu, không chứng minh đúng mẫu hoặc đẹp.
| Kiểm | Điều kiện đạt |
|---|---|
| Giải phẫu | đúng vị trí, tỷ lệ, đường nối, lớp trước/sau, đặc điểm theo tuổi thai; phần giản lược không đổi ý nghĩa |
| Nhân vật | mặt tự nhiên, khớp/cẳng tay/bàn tay hợp lý, đủ ngón nhìn thấy theo góc, chân và điểm tì đúng; không trông nổi hoặc gãy khớp |
| Tỷ lệ và nét | đường bao rõ, bóng theo cùng nguồn sáng, mềm/bầu bĩnh khi phù hợp, không biến phôi hoặc thai thành hình dị dạng; không khối xấu, không méo khi zoom |
| Nhận diện và thẩm mỹ | nhất quán palette, độ chi tiết, đường viền, nhân vật và phom giải phẫu chuẩn; so cạnh mẫu đã duyệt |
| Bố cục | kiểm 360×640, khung thường, cận nhất, tối thiểu khung đầu–chạm–kết; mặt/chủ thể, điểm chạm, chuyển động chính và nội dung chữ tránh overlay TikTok/Reels |
| Khả năng diễn hoạt | tách lớp nền, mô, chi thể, đạo cụ, vật liệu, lớp che, hiệu ứng; khóa điểm neo; các tư thế chính chứ không kéo giãn 1 ảnh |

Tất cả mục áp dụng phải đạt. Lỗi hình: quay lại hình tĩnh, không bù bằng zoom/rung, âm thanh hay chữ. Nếu phần cơ thể không thuộc nội dung, ưu tiên cỡ cảnh hợp lý bỏ phần thừa hơn việc vẽ thêm để lấp khung; phải vẫn có ngữ cảnh và điểm tựa tự nhiên. Với vật chủ đạo mới chưa có mẫu, đặc biệt giải phẫu khó hoặc mẫu cần dùng về sau, gửi bảng hình gọn để người dùng duyệt trước khi dựng toàn video; mẫu quen thuộc có thể kiểm nội bộ để tránh ngắt luồng.

## 4. Thử hành động rồi chạy toàn clip
Dựng đoạn tương tác khó nhất, kiểm trước–tại–sau, đúng nhịp và nhìn hiểu khi tắt tiếng. Với phản ứng cơ thể, xác định nguyên nhân, biểu hiện đặc trưng và kết quả trước khi chia pose; ví dụ buồn nôn khi ngửi mùi ưu tiên nhăn mặt, đưa tay che miệng, cúi người, giữ khó chịu, không tạo tia đi từ miệng khiến nhầm với hắt hơi. Đây là ví dụ để đọc diễn xuất, không quy định mọi video phải dùng cùng chuỗi pose. Camera và SFX hỗ trợ hành động, không che lỗi. Sau đó mới khóa toàn bộ. PIX post-render vẫn bắt buộc; lưu bản kiểm và mẫu đã chốt, không đưa ảnh bị từ chối thành mặc định.

## Minh chứng tối thiểu
Bảng tham chiếu (URL/phiên bản), contact sheet màu 360×640 với góc thường và cận, 3 tư thế chính, overlay social-safe, trạng thái từng mục đạt/cần sửa/chưa kiểm. Ghi kết quả thật, không xem chỉ số kỹ thuật là chất lượng mỹ thuật.
