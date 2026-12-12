# Giọng nữ miền Bắc và phụ đề

Dùng VieNeu-TTS v3 Turbo khi người dùng chọn repo này hoặc cần giọng Việt tự nhiên chạy trên máy. **Ngọc Huyền**, **Trúc Ly** và **Đoan Trang** là các lựa chọn nữ miền Bắc thiên về giọng đọc tự nhiên. Khi người dùng yêu cầu lồng tiếng, preset ưu tiên là Ngọc Huyền. Ưu tiên preset người dùng chỉ định và kiểm tra tên với danh sách giọng của bản SDK đang dùng. [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS/blob/main/README.vi.md) · [Bảng giọng của mô hình](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo#-preset-voices-23)

1. Viết một câu hoàn chỉnh cho mỗi ý trong kịch bản. Đọc thử tên riêng, từ viết tắt và thuật ngữ. Có thể ghi “ô xi” ở bản cho máy đọc và giữ “oxy” trên hình.
2. Dùng môi trường Python riêng, cài `vieneu==3.8.7` để lặp lại bản SDK đã dùng cho V27, hoặc dùng bản tương thích theo README chính thức. Lần chạy đầu tải mô hình ONNX và bộ mã hóa âm thanh công khai. Với clip ngắn, thử CPU FP32 trước. Thu theo từng đoạn liền ý bằng cùng một preset, giữ nhịp ngắt tự nhiên giữa các câu của đoạn.
3. Tạo JSON UTF-8 gồm một mảng các mục có trường `speech`. Chạy `python scripts/vieneu-cau-doc.py loi-doc.json thu-am --voice "Ngọc Huyền"`. Kiểm tra số câu và nghe các từ quan trọng trước khi phối.
4. Đo từ âm tiết đầu đến âm tiết cuối của từng WAV, chừa hơi tự nhiên, và đánh dấu các cụm từ dẫn chuyển động, chẳng hạn “qua màng” và “về bé”. Dùng chính các mốc đó cho chữ, chuyển động và hiệu ứng. Giữ khoảng nghỉ đủ cho mắt theo hình. Nếu câu dài hơn cảnh, ưu tiên sửa lời hoặc nới nhịp hình.
5. Dùng một lớp phụ đề chính đọc được trên điện thoại. Giữ tên cấu trúc ở sát hình minh họa và dành khoảng trống riêng cho phụ đề. Đọc khi tắt tiếng, nghe khi nhìn hình và chạy lại kiểm tra crop.
6. Phối hiệu ứng theo vai trò. Đặt tiếng lướt theo cú máy và tiếng chạm ngắn theo đúng khung vật đi qua hoặc tới đích. Có thể dùng hai sắc âm liên quan để người xem nhận ra hai vật xuyên cảnh. Kiểm tra trong bản phối có lời, kể cả khi gộp mono. Nếu hiệu ứng chìm, tăng tiếng ở mốc cần nhấn và giảm dải cạnh tranh với giọng khi hai âm chồng nhau. Chừa độ động giữa các mốc.

Xuất MP4 có chữ trên hình và WAV giọng riêng nếu người dùng sẽ tự phối. Kèm SRT khi họ cần sửa chữ hoặc thời điểm hiện trong phần mềm dựng.

Máy đã dựng bản mẫu có thể dùng lại thư viện và bộ nhớ đệm mô hình từ thư mục `.vieneu-runtime` trong dự án. Script tự tìm thư mục này ở thư mục đang chạy, hoặc nhận đường dẫn qua `--runtime`. Dùng cùng hệ điều hành và phiên bản Python đã nạp thư viện. Khi giải nén skill trên máy khác, cài VieNeu theo bước 2.
