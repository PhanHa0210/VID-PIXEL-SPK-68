# Mẫu V39 · Nhau thai nuôi bé

[MP4 tham chiếu](../assets/mau-tham-chieu-v39.mp4) · [Lời đọc theo câu](loi-doc-mau-v39.json) · [Bố cục và chuyển động từ V38](mau-nhau-thai-v38.md)

Mở bằng câu **“Trong bụng mẹ, bé nhận oxy và dưỡng chất qua nhau thai.”** Tựa hai dòng **“Nhau thai nuôi bé”** xuất hiện khi mẹ bầu đưa tay lên bụng. Lời đọc đã nêu kết luận khi máy tiến vào mặt cắt. Các cảnh sau cho thấy thông tin đó diễn ra thế nào.

| Mốc | Thông tin và hình |
|---|---|
| 0–3,6 giây | Bối cảnh, câu mở và hook bám tay. Vào mặt cắt, đường chỉ xác định nhau thai. |
| 3,6–7,2 giây | Máu mẹ mang oxy và dưỡng chất đến nhau thai. |
| 7,2–17,8 giây | Hai dòng máu chảy riêng. Chú giải hai ký hiệu, rồi theo oxy và dưỡng chất đi qua lớp màng sang máu bé. |
| 17,8–24,2 giây | Tĩnh mạch rốn đưa máu giàu oxy và dưỡng chất về bé. Mở một đoạn trên chính dây rốn để thấy mạch bên trong và lùi về cùng hình. |
| 24,2–30 giây | Oxy và dưỡng chất đến bé. Cuối clip, máy quay về mẹ bầu. |

Với chủ đề khác, mở bằng một bối cảnh cụ thể của sản phụ khoa, nêu ngay kết luận có căn cứ, rồi cho một cơ chế hiện ra theo đúng diễn biến. Tựa, lời và hình cùng nói về một ý. Chỉ thêm một bước tự đối chiếu khi nó có ích cho người xem. [Nhau thai](https://my.clevelandclinic.org/health/body/22337-placenta) · [Tuần hoàn thai và tĩnh mạch rốn](https://www.stanfordchildrens.org/en/topic/default?id=blood-circulation-in-the-fetus-and-newborn-90-P02362)

## Dựng lại

Cần Pillow, NumPy và FFmpeg. Ví dụ dùng các cảnh của V38 và track âm thanh V39 đi kèm.

```sh
python examples/nhau-thai-v39/render.py --output nhau-thai-v39-render.mp4
python examples/nhau-thai-v39/render.py --still 41 --output khung-cham.png
python scripts/kiem-tra-crop.py nhau-thai-v39-render.mp4 crop.png 0.87 1.38 5.91 12.4 16.67 21.52 25.54
```

Thêm `--ffmpeg` nếu FFmpeg ở ngoài PATH. Dùng `--audio` khi đã phối lời khác hoặc `--no-audio` để thử hình. Câu chữ và mốc ký hiệu V39 nằm trong `examples/nhau-thai-v39/frame39.py`.