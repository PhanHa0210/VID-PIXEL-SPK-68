# Mẫu Thai ngoài tử cung V05

Bản tham chiếu **16,9 giây**, 9:16, 30 fps, Battle 142 BPM, chỉ nhạc và SFX. Dùng bài này cho cách minh họa biến chứng, hậu quả và câu chỉ dẫn. Giữ cách dẫn mắt từ toàn cảnh vào điểm neo, tăng lực theo diễn biến rồi lùi ra khi kết quả đã rõ. Dùng [mẫu vòng tránh thai](mau-vong-tranh-thai.md) để đặt nét vẽ, chữ và nhịp nền cho video mới. [MP4 tham chiếu](../assets/mau-thai-ngoai-tu-cung-v05.mp4) · [Timeline theo khung](../assets/mau-thai-ngoai-tu-cung-v05-timeline.json)

## Chuẩn nét vẽ và chữ

- **Lưới hình.** Vẽ 216 × 384, phóng 5× bằng nearest-neighbor lên 1080 × 1920. Dùng nền kem, mảng mô cam hồng, vùng sáng ngà và viền mận tối. Bắt đầu từ mảng lớn và bậc cạnh rõ. Thêm vân mô có chọn lọc theo hướng khối để vẫn nhận ra từng lớp khi zoom. [Preset lưới và bảng màu](../assets/thai-ngoai-tu-cung-style-v05.json)
- **Tựa và chú thích.** Dùng Nunito trên lưới gốc một ô, ghép chữ sau camera. Mốc tựa căn trái là x = 36, y = 71 trên lưới 216 × 384. Tựa chính đen viền trắng, cụm cần nhấn vàng trên thẻ đen. Chú thích cấu trúc đen viền trắng, nhãn phụ có thể vàng viền đen. Các dòng tựa dùng khoảng hở khoảng 5 ô và được rà theo hộp chữ thật. [Preset chữ](../assets/thai-ngoai-tu-cung-style-v05.json)
- **Dấu và nét chữ.** Viền mặc định một ô gốc. Chữ nhỏ tự giảm độ đậm sau khi căn chiều ngang. Kiểm dấu, viền, khoảng hở và vùng che ở 360 px. Khi nhãn dày dấu vẫn khó đọc sau khi chỉnh cỡ hoặc bố cục, dựng nhãn đó ở lớp chữ mịn với `--mobile-style` và viền 3–4 px trên master. [Công cụ chữ](../scripts/chu_pixel.py)

Dùng `render_v05_label(..., role="title")` trong renderer. Khi dựng PNG chữ riêng, dùng:

```text
python scripts/chu_pixel.py tua.png "Thai ngoài" --v05-style --role title
python scripts/chu_pixel.py tu-khoa.png "tử cung" --v05-style --role critical
```

## Các đoạn đáng đối chiếu

| Mốc V05 | Cách dùng ở bài mới |
|---|---|
| **0–2,43 giây** · Toàn cảnh, bắt đúng vị trí thai làm tổ ở vòi trứng rồi tiến vào đó. | Định vị vấn đề bằng một điểm bám dễ thấy. Đặt tiếng lướt vào lúc máy tiến và tiếng khóa khi tới vị trí. |
| **2,43–7,6 giây** · Mặt cắt lộ túi thai và thành vòi. Thành vòi căng theo từng đợt. | Cho thấy vật và cấu trúc chịu tác động trong cùng khung. Dùng các đợt thay đổi nhìn thấy được để tạo căng thẳng. Đặt nhãn tại lớp vừa lộ và giữ đủ lâu để đọc. |
| **7,6–9,73 giây** · Thành vòi vỡ, máy bật lùi một nấc, rồi theo máu chảy và tụ phía dưới. | Đồng bộ tiếng vỡ với đúng khung mô đổi trạng thái. Khi hậu quả nằm ngoài cỡ cảnh hiện tại, lùi để cho thấy nó đi tới đâu. Đặt tiếng dòng chảy và giọt tụ theo chuyển động thật trên hình. |
| **9,73–14 giây** · Giữ hậu quả đủ lâu, sau đó hiện dấu hiệu nguy hiểm và câu chỉ dẫn cấp cứu. | Dành nhịp đọc riêng cho thông tin cần hành động ngay. Giữ câu chỉ dẫn liền mạch, rõ chủ thể và đủ thời gian xem ở cỡ điện thoại. |
| **14–16,9 giây** · Lùi khỏi mặt cắt theo cùng điểm bám và trở về bố cục mở đầu. | Nối cảnh kết bằng vị trí đã nhận ra từ đầu để người xem nhớ nơi sự việc xảy ra. |

## Tiêu chí dùng lại

- **Hình và camera.** Giữ cùng điểm neo qua cảnh toàn, mặt cắt và cảnh lùi. Vẽ quan hệ nguyên nhân–hậu quả trong cùng trục quan sát. Nếu dùng nhấn camera khi tăng áp lực, cho nó bám đúng vật và trở về khung ổn định ở đoạn cần đọc.
- **Nhịp và SFX.** Tổ chức thành câu gồm dồn căng, tiếng trụ tại điểm đổi trạng thái, rồi các tiếng đáp của hậu quả. Chọn âm sắc phù hợp mức nghiêm trọng. Nếu cần một cụm dễ nhớ, kết hợp cách đặt các nhấn hình và âm cùng khung của [siêu âm V22](chuan-san-xuat-sieu-am-que-thu.md#mốc-tham-chiếu-siêu-âm-v22).
- **Rà thông tin.** Vỡ vòi trứng có thể gây chảy máu trong và cần được cấp cứu. Cụm “máu chảy ra ổ bụng” trong mẫu chỉ hướng chảy trên mặt cắt. Kiểm nội dung y khoa, tình huống áp dụng và thông điệp hành động riêng cho từng đề tài. [UCLH](https://www.uclh.nhs.uk/patients-and-visitors/patient-information-pages/ectopic-pregnancy) · [NHS về dấu hiệu khi vỡ](https://www.nhs.uk/conditions/ectopic-pregnancy/symptoms/)
