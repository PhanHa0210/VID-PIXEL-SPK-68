# Cơ sở thiết kế và đo kiểm

## Nhịp, onset và tông

- `sfx-tool analyse` đọc nhịp và tông từ âm thanh thật. Bộ phân tích bổ sung theo dõi độ tăng phổ ở ba dải để phân biệt trầm, thân tiếng và tiếng sáng. Dãy onset được giữ riêng với beat grid. Beat gần onset là đầu mối kiểm pha. Các độ trễ ở đây dùng để chấm hình, không phải mô phỏng tốc độ sóng. [Beat tracking](https://librosa.org/doc/main/generated/librosa.beat.beat_track.html) · [Beat có thay đổi tempo](https://librosa.org/doc/latest/auto_tutorials/03-advanced/plot_dynamic_beat.html)
- Downbeat tự ước lượng bằng năng lượng xung trầm theo vị trí ô nhịp và có điểm tin cậy. Trường hợp nguồn rõ như Chipgen có thể đặt phách đầu. Với nhạc rubato hoặc có đổi tempo, nhập dãy beat đo trước bằng `--beats` để nội suy phân nhịp theo từng khoảng. Tông và tông gần nhất đi kèm độ tin cậy; nếu quá sát nhau, ưu tiên vật liệu gõ hoặc xác minh tông từ nguồn. [Âm nhạc và groove trong game](https://gdcvault.com/play/1035504/Fascinating-Rhythm-Bending-the-Power)
- Phách 1/2, 1/4, 1/8 và 1/16 là phân số của **một beat**, không quy về tên nốt. Âm thanh đặt theo sample, hình làm tròn một lần về frame. Phần rất ngắn dưới một khung dùng làm nảy tiếng hoặc đuôi, vẫn đặt hành động chính vào khung nhìn thấy được. [Swing grid](https://www.steinberg.help/r/groove-agent/6.0/en/halion/topics/percussion_agent_style_player_r.html?contentId=gfmoagqz1VKHet0DSOkL6g)

## Màu âm và đồng bộ

- Học từ game audio cách dùng nhiều biến thể cùng họ và tránh lặp biến thể gần nhất. Dùng pitch, cutoff, envelope và seed để giữ cùng chất liệu nhưng thay biểu cảm. Các nốt trụ và nốt đáp có thể là chủ âm, bậc ba, bậc năm hoặc nốt dẫn trong tông thực tế. Những SFX Chipgen loại noise/transition được xử lý như màu gõ. [Wwise Project Adventure](https://www.audiokinetic.com/download/documents/WwiseProjectAdventure_en.pdf#page=17)
- Tiếng chạm, vỡ, bật và đổi hướng phải gắn với điểm thay đổi trên hình. Một tiếng lướt dẫn tới sự kiện và một tiếng chạm ở thời điểm tiếp xúc là hai vai khác nhau. Cùng một cụm có thể lặp motif ở mô, mạch điện và màn hình bằng các màu âm khác nhau, với trọng âm và khoảng nghỉ thay đổi. [Đồng bộ nghe nhìn theo loại kích thích](https://pubmed.ncbi.nlm.nih.gov/18717383/) · [Nhận thức đồng bộ giữa các giác quan](https://www.ncbi.nlm.nih.gov/books/NBK92837/)
- Đăng mạng xã hội của dự án dùng mức phối riêng, quanh −15 LUFS, chừa đỉnh thực quanh −1,85 dBTP ở WAV. Đo thật stereo và mono rồi kiểm lại sau encode. LUFS và dBTP là hai phép đo khác nhau. [EBU R 128](https://tech.ebu.ch/publications/r128/)

## Đối chiếu hai video mẫu trong dự án

| Nguồn | Thời lượng | BPM ước lượng | Onset phát hiện |
|---|---:|---:|---:|
| SnapReels 1854279469109424 | 29,31 giây | 147,65 | 240 |
| demo_mosquito_bite | 28,00 giây | 126,00 | 223 |
| BGM siêu âm: Adventure, seed 663611 | 27,44 giây | 142,00 | 133 |

Hai video mẫu là track đã trộn. Số onset ở bảng gồm cả nhạc và SFX. Phách đầu tự dò của hai mẫu có độ tin cậy thấp. Dùng chúng để tham khảo nhịp nhanh, các cụm tiếng đáp và khoảng lặng giữa câu. BGM siêu âm đo được C major, pha đầu 0,061 giây. Shot list và ba bản A/B/C dùng cùng nguồn này.

Các đoạn mô, dây và hình siêu âm dùng hiệu ứng tổng hợp tại chỗ. Các tham chiếu thẩm mỹ được chuyển thành cue, màu âm và bố cục nhịp mới.
