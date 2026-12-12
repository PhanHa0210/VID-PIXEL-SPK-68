# Mẫu nhau thai V38

[MP4 chuẩn](../assets/mau-tham-chieu-v38.mp4) · [Lời đọc gốc theo câu](loi-doc-mau-v27.json)

V38 là bản tham chiếu cho bố cục trên mạng xã hội và chuyển động liền cảnh. [Mẫu V39](mau-nhau-thai-v39.md) dùng cùng bố cục, với cách mở lời mới. Tựa lớn hai dòng lấy cỡ V27. Bản phối lấy nhịp của V28, còn lời Ngọc Huyền đã cân lại theo từng câu. Chủ đề mới dùng nhịp và nguyên tắc bố cục của mẫu cùng một kịch bản, hình và đường chuyển động riêng.

| Mốc V38 | Hành động nhìn thấy và cách dựng |
|---|---|
| 0–2,1 giây | Cảnh mẹ bầu áo tím trong nắng. Tay nhấc từ đùi, khung theo lòng bàn tay, chạm khoảng 1,37 giây rồi mới zoom vào bụng. |
| 2,1–7,2 giây | Mở toàn cảnh thai và nhau thai. Hạt theo máu mẹ đến nhau. Máy tiến vào đúng vùng nhau thai trước khi sang mặt cắt màng. |
| 7,2–17,8 giây | Hai dòng máu riêng, một màng giữa hai dòng. Dấu tròn bạc hà và dấu thoi vàng đi qua màng. Màu, hình và tên giữ nhất quán. |
| 17,8–24,2 giây | Một hình giải phẫu liên tục. Mở một đoạn trên chính dây rốn để thấy tĩnh mạch, zoom gần rồi lùi. Đầu chú thích tĩnh mạch trỏ vào lòng mạch, đầu chú thích dây rốn trỏ vào phần bao. Hạt không nhảy sang một cảnh dây rốn khác. |
| 24,2–30 giây | Hai hạt lần lượt đến bé. Từ khoảng 28,7 giây, khung thu về qua bụng rồi trở lại cùng cảnh mẹ bầu. |

## Đặt chữ và hành động

- Bố cục một vùng đọc chính. Tựa lớn màu kem, xanh bạc hà và vàng, nằm dưới mặt và trên vùng tay hoạt động. Phụ đề ngắn theo lời, đứng yên trong từng cụm. Dùng viền pixel vừa đủ tương phản để dấu tiếng Việt còn rõ sau nén.
- Chừa phần dưới cho tên kênh và caption. Chừa cột nút bên phải. So phần chữ, lòng bàn tay, chú thích, đường đi và điểm đến của hạt với phạm vi nội dung x = 135–825, y = 425–1150 trên khung 1080 × 1920. Các dải che là mô phỏng tham chiếu. [Reels](https://business-auth.facebook.com/business/ads-guide/update/video/instagram-reels/outcome-engagement/post) · [TikTok](https://ads.tiktok.com/resources/help/article/tiktok-auction-in-feed-ads?lang=en-GB)

## Dựng lại

Cần Python có Pillow và NumPy, cùng FFmpeg có libx264 hoặc h264_mf. Lệnh chạy từ thư mục skill hoặc gọi bằng đường dẫn tuyệt đối.

```sh
python examples/nhau-thai-v38/render.py --output nhau-thai-v38-render.mp4
python examples/nhau-thai-v38/render.py --still 41 --output khung-cham.png
python scripts/kiem-tra-crop.py nhau-thai-v38-render.mp4 crop.png 0.87 1.38 5.91 16.67 21.52 23.07 25.54
```

Thêm `--ffmpeg` khi FFmpeg ở ngoài PATH. Đặt `--no-audio` để thử hình, hoặc `--audio` để ghép bản phối khác. Bản dựng mặc định sao chép AAC từ MP4 mẫu. Mã hình V38 dùng lại mô-đun tọa độ và ảnh thai trong ví dụ V27 đi kèm. Tựa, phụ đề và ký hiệu ở `examples/nhau-thai-v38/src/social_text.py`, tay ở `opening.py`, và chuyển động trong cùng cảnh giải phẫu ở `visuals.py`. Các số đo ở ví dụ gắn với mẫu nhau thai, nên thiết lập lại mốc và tọa độ sau khi đổi chủ đề.
