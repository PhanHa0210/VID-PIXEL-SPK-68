# PIX · cổng kiểm duyệt nội bộ VID-PX

Không tạo subagent riêng. VID-PX chịu trách nhiệm chạy đúng quy trình mỗi bản mới hoặc sửa. Hễ người dùng nhắc sử dụng bộ skill, phải có bằng chứng đã đọc và dùng đúng thành phần chứ không chỉ ghi “đã áp dụng skill”.

## Trước render
1. Chốt một câu hỏi, nguồn y khoa có thể kiểm và hành động trả lời bằng hình. Xác minh danh mục mẫu: tài sản chính, phiên bản, đường dẫn/hash, trạng thái đã chốt hoặc thử. Không dùng mẫu cũ thay mẫu đã chốt mới; nếu chỉ có MP4 và thiếu mã lớp, nói rõ và duyệt ảnh thay thế trước.
2. Áp [chuẩn chữ](../../tao-video-pixel-art-y-khoa/references/chuan-chu-vid-px.md). Kiểm Nunito đúng tệp, NFC, glyph tiếng Việt, hộp dấu/viền/thẻ, vị trí chú thích. So khung mở và khung cận nhất ở 360×640, không dùng chữ để cứu hình sai.
3. Duyệt chuyển động chính, điểm bám, thứ tự track vuông → một cú zoom liên tục → hành động; kiểm timeline cùng âm thanh. Khi tua dùng UI mẫu toàn màn hình, số mốc đúng ý nghĩa và không nhảy lùi. Nếu không cần số, không đoán số.

## Sau render
Chạy checklist chính; lấy hình từ MP4 đã mã hóa (không dùng PNG renderer thay). So hết clip một lượt tắt tiếng và một lượt có tiếng ở cỡ điện thoại; so trước/trong/sau điểm tiếp xúc, zoom, tua, cảnh cuối và khung đông chữ. Đo âm AAC, so cue, kiểm UI che. Chữ và hành động chính nằm trong vùng an toàn; phần nền được tràn. Lưu ảnh proof, timeline, nguồn và kết quả đo âm cùng report. Nếu sửa gì, kiểm lại MP4 mới và cập nhật hash.

Với preset mặc định, chạy từ repo:

~~~sh
python kiem-thu-video-pixel-art/scripts/pix_gate.py video.mp4 pix-report.json --init
# Exit 2 là chưa duyệt. Điền kết quả thật và bằng chứng vào từng nhóm trong report.
python kiem-thu-video-pixel-art/scripts/pix_gate.py video.mp4 pix-report.json
~~~

Nhóm: source_and_anatomy, silent_story, text_and_social_safe, camera_and_time, sound_and_rhythm, continuous_playback. Chỉ đánh dấu pass khi đã kiểm thật. Ghi vị trí lỗi và cách sửa nếu fail, pending nếu chưa kiểm. Không gộp pass kỹ thuật vào pass thị giác/âm thanh. Cổng kiểm tra decode, preset, faststart, hash, đủ nhóm và bằng chứng; nó không tự đánh giá chất lượng hình, khoa học hay âm thanh. Nếu không có thiết bị nghe/xem phát liên tục, báo rõ giới hạn và giữ pending; chỉ có thể giao dưới dạng bản để duyệt, không ghi đã qua kiểm đầy đủ. Đối với brief khác preset, kiểm thông số theo brief và ghi phương pháp thay thế trong báo cáo. Không sửa hay giả mạo report để vượt cổng.
