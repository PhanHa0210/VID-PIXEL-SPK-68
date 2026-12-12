# Mẫu V40 · Nhau thai để làm gì?

[MP4 tham chiếu](../assets/mau-tham-chieu-v40.mp4) · [Lời đọc theo câu](loi-doc-mau-v40.json) · [Chuyển động và vùng đăng V38](mau-nhau-thai-v38.md)

Tựa hỏi trực diện **“Nhau thai để làm gì?”**. Câu đầu trả lời ngay trong bối cảnh **“Trong bụng mẹ, nhau thai giúp bé nhận oxy và dưỡng chất để phát triển.”** Video giải thích vai trò cung cấp oxy và dưỡng chất, theo một đường đi có thể nhìn thấy. [Cleveland Clinic](https://my.clevelandclinic.org/health/body/22337-placenta)

| Mốc | Thông tin và hình |
|---|---|
| 0–3,6 giây | Câu hỏi xuất hiện khi tay chạm bụng. Câu trả lời đi cùng cú máy vào vùng nhau thai. |
| 3,6–7,2 giây | Máu mẹ đưa oxy và dưỡng chất tới nhau thai. |
| 7,2–17,8 giây | Máu mẹ và máu bé chảy riêng. Hai ký hiệu đi qua lớp màng từ máu mẹ sang máu bé. |
| 17,8–24,2 giây | Tĩnh mạch rốn mang máu giàu oxy và dưỡng chất về bé. Mở một đoạn dây rốn và dùng cùng hình để zoom gần rồi lùi ra. |
| 24,2–30 giây | Oxy và dưỡng chất tới bé. Máy trở lại mẹ bầu. |

Đổi chủ đề bằng cách thay bối cảnh, kết luận và cơ chế cần minh họa. Nếu tựa là một câu hỏi, mở lời bằng câu trả lời. Dùng nguồn y khoa để đối chiếu tên cấu trúc, hướng đi và câu chốt. [Tuần hoàn thai nhi](https://www.stanfordchildrens.org/en/topic/default?id=blood-circulation-in-the-fetus-and-newborn-90-P02362)

## Dựng lại

Cần Pillow, NumPy và FFmpeg. Ví dụ dùng hình từ V38/V39 và track âm thanh V40 đi kèm.

```sh
python examples/nhau-thai-v40/render.py --output nhau-thai-v40-render.mp4
python examples/nhau-thai-v40/render.py --still 41 --output khung-cham.png
python scripts/kiem-tra-crop.py nhau-thai-v40-render.mp4 crop.png 0.87 1.38 2.78 5.91 16.67 21.52 25.54
```

Thêm `--ffmpeg` nếu FFmpeg ở ngoài PATH. Dùng `--audio` khi đã phối lời khác hoặc `--no-audio` để thử hình. Tựa và đoạn chữ trả lời của V40 nằm trong `examples/nhau-thai-v40/render.py`.