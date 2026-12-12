# Macro-to-Micro Scientific Visualization

Mở từ một hiện tượng có thể nhìn thấy. Chọn đúng chỗ cần giải thích, mở mặt cắt và dẫn mắt tới tương tác tạo ra kết quả. Dừng ở cấp giải thích được nguyên nhân. Khi có ích, quay lại hình mở đầu để người xem nối điều vừa khám phá với kết quả quen thuộc.

## Từ nguồn tới hình

- **Chọn cấp theo câu hỏi.** Có thể đi từ toàn cơ thể tới cơ quan và mặt tiếp xúc, từ mô tới tế bào, hoặc từ thiết bị tới linh kiện và vật liệu. Dùng tư duy *semantic zoom*. Khi sang cấp khác, đổi lớp hình để lộ dữ kiện mới. Human Organ Atlas là ví dụ về cách giữ vùng quan sát bên trong cùng một cơ quan khi đổi độ phân giải. [Bederson và Hollan về semantic zoom](https://hci.ucsd.edu/hollan/Pubs/pad%2B%2B.pdf#page=8) · [Human Organ Atlas](https://pubmed.ncbi.nlm.nih.gov/41811956/)
- **Xác minh quan hệ trước khi vẽ.** Đối chiếu vị trí, thứ tự lớp, đường đi, chỗ tiếp xúc và trạng thái trước/sau. Chọn atlas cho giải phẫu, nghiên cứu cho cơ chế, tài liệu kỹ thuật hoặc hướng dẫn đúng mẫu cho thiết bị. Giữ đúng cấu trúc đã xác minh. Vẽ hình quy ước cho phần cần giản lược, ví dụ hCG và kháng thể; ghi rõ khi dùng sơ đồ hoặc thay đổi tỷ lệ/thời gian mà người xem dễ hiểu nhầm. [CellPAINT về minh họa dựa trên dữ liệu](https://pmc.ncbi.nlm.nih.gov/articles/PMC6456043/)
- **Vẽ mặt cắt có cấu trúc.** Giữ đường bao ngoài làm mốc. Tách các lớp có chức năng, bề mặt tương tác và lớp che. Dùng chênh màu, độ dày và mép cắt để phân biệt lớp. Mỗi chi tiết cần cho thấy một chức năng, đường đi, ranh giới hoặc quan hệ không gian. Các chi tiết chưa xác minh và không giúp giải thích có thể lược bỏ.
- **Cho cơ chế tự hiện ra bằng hành động.** Mỗi tương tác có tác nhân, đích và kết quả nhìn thấy được. Ví dụ dịch thấm qua vùng xốp, một hạt được giữ lại, hoặc xung phản xạ quay tới đầu dò. Đặt nhãn ngắn cạnh cấu trúc vào lúc hoạt động, chừa khoảng trống và dùng đầu chỉ ngắn khi đích quá nhỏ. Kiểm mỗi nhãn ở bề rộng 360 px và trong vùng hiển thị dọc. [Yue và cộng sự về tín hiệu thị giác trong hoạt ảnh y khoa](https://asmepublications.onlinelibrary.wiley.com/doi/10.1111/medu.12090) · [Mayer về chữ và hình tương ứng](https://doi.org/10.1023/A:1013184611077)

## Camera, Pixel Art và nhịp

Trước mỗi lần đổi cấp, đưa người xem tới đúng cửa vào. Giữ điểm neo, hướng và vật đang chuyển động giữa hai cảnh. Nếu cấp sau cần tranh mới, vẽ ở lưới pixel riêng và nối theo một dấu chung như vạch T, đầu dò hoặc ranh giới mô. Dùng nearest-neighbor, giữ dáng và cạnh pixel. Trong một cấp, cú máy có thể bám dòng chuyển động hoặc nhích gần vào một thay đổi tư thế đang xảy ra.

Cho người xem đủ thời gian thấy quan hệ nguyên nhân–kết quả rồi mới sang cấp kế. Đặt mốc camera, hoạt ảnh, nhãn và tiếng chính trên cùng timeline. Dùng nhạc và hiệu ứng để đánh dấu chỗ tiếp xúc, lộ lớp hoặc đổi trạng thái; giữ chiều, thứ tự và tốc độ tương đối của cơ chế khi canh nhịp. So bản tắt tiếng trước, rồi nghe bản có nhạc trên loa nhỏ.

## Ví dụ que thử thai dạng giấy

| Cấp quan sát | Điều mới lộ ra và hành động nhìn thấy được |
|---|---|
| Que bên ngoài | Nhận ra que giấy và kết quả có vạch T, C. Chọn hai vạch làm mốc để quay về cuối video. |
| Lát cắt dọc que | Thấy vùng nhận mẫu, vùng có thuốc thử đánh dấu, màng chứa T/C và miếng thấm cuối. Vệt ướt đi từ đầu nhúng qua các phần theo chiều dọc. |
| Màng xốp và vùng thuốc thử | Thấy dòng mẫu được kéo qua vật liệu xốp bằng mao dẫn. Mẫu làm thuốc thử có gắn hạt màu di chuyển. Trong mẫu có hCG, hCG liên kết với kháng thể đánh dấu. |
| Vùng vạch T | Kháng thể cố định trên vạch giữ phức hợp mang hạt màu. Hạt tích lại và tạo vạch nhìn thấy. Dùng lại vị trí T và tông màu đã xuất hiện ở cấp đầu để nối ra ngoài. |

Vạch C xác nhận quy trình chạy hợp lệ theo thiết kế que. Họ thuốc thử dùng ở C, cấu tạo cụ thể và thời điểm đọc lấy từ mẫu được chọn. Khi chưa có mẫu cụ thể, minh họa một thiết kế đã đối chiếu và giữ thời điểm đọc ở phạm vi hướng dẫn của sản phẩm. [Sơ đồ cấu trúc que của FHI 360](https://www.fhi360.org/wp-content/uploads/drupal/documents/resource-guidance-procurement-pregnancy-tests.pdf#page=57) · [Hồ sơ kỹ thuật que hCG vàng keo](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210341.pdf#page=7) · [FDA về cách đọc que thử thai](https://www.fda.gov/medical-devices/home-use-tests/pregnancy)

## Áp dụng sang chủ đề khác

- **Cơ thể và mô.** Với siêu âm, neo ở mặt đầu dò áp lên gel. Lát cắt cho thấy sóng đi và phản xạ tại các ranh giới trong cơ thể. Bước tới màn hình cho thấy máy dựng ảnh từ tín hiệu phản hồi. Khi đi sâu hơn vào đầu dò hoặc máy, chọn cấu trúc thật giúp trả lời câu hỏi. [FDA về cơ chế tạo ảnh siêu âm](https://www.fda.gov/radiation-emitting-products/medical-imaging/ultrasound-imaging)
- **Mô và tế bào.** Đi từ mặt lá đến lát cắt biểu bì, rồi cận một khí khổng để thấy hai tế bào bảo vệ viền quanh lỗ mở. Giữ lỗ mở cùng vị trí từ hình mặt lá sang lát cắt. [OpenStax về cấu tạo lá](https://openstax.org/books/biology/pages/30-4-leaves)
- **Tế bào và phân tử.** Với nhập bào qua thụ thể, đi từ toàn tế bào tới một vùng màng. Cho chất gắn đúng thụ thể rồi thấy màng lõm và tạo túi. Dùng cùng ký hiệu cho chất được theo dõi từ ngoài màng vào túi. [OpenStax về nhập bào qua thụ thể](https://openstax.org/books/biology-2e/pages/5-4-bulk-transport)

## Ghi vào shot list và kiểm bản xuất

Với mỗi cấp zoom, khai báo `scale_reveals` trong shot list. Mỗi mục có `shot` (ID cảnh), `at` (marker lúc phần mới đã thấy), `scale`, `anchor`, `reveals` (dữ kiện mới), `action` và `sources`. Có thể thêm `labels` để thống nhất tên trên hình. Trình biên dịch kiểm mốc, thứ tự, mục thiếu nguồn và mô tả trùng trong `reveals`, rồi thêm frame tương ứng vào bảng kiểm hình. Đối chiếu cơ chế với nguồn và kiểm trên các khung đã xuất.

Khi xem lại, tạm dừng ở mỗi frame được đánh dấu. Chỉ ra cấu trúc vừa lộ, vật đi từ đâu tới đâu và nó làm thay đổi điều gì. Nếu hai cấp cho thấy cùng một thông tin, ghép lại thành một cú máy trong cùng cấp.

[Shot list thực hành cho que thử thai](../../camera-shot-direction-pixel-art/examples/que-thu-thai-macro/shot-list.json) · [Trình biên dịch shot list](../../camera-shot-direction-pixel-art/scripts/tao-timeline.py)
