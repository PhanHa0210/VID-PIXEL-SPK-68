---
name: camera-shot-direction-pixel-art
description: Đạo diễn góc máy, cỡ cảnh, chuyển động và chuyển cảnh cho video pixel art dọc của dự án sản phụ khoa. Dùng để lập shot list, timeline theo beat, chọn macro zoom, push-in, pull-out, tracking, pan, reveal, parallax hoặc match cut và kiểm bản 9:16 sau render.
---

# Camera & Shot Direction cho video pixel art

Dùng cùng skill dựng video sản phụ khoa, skill vẽ từng khung và bộ phối âm hiện có. Chạy cục bộ bằng Python, Pillow và FFmpeg. Các công thức camera nhận ảnh và lớp đã vẽ ở lưới pixel gốc. Có thể dùng trực tiếp trong renderer hiện tại.

Dùng [Vòng tránh thai hoạt động thế nào?](../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md) làm mẫu mặc định. Định vị vật chính ở bìa, tiến và bám cùng trục vào mặt cắt, giữ máy ở lần thấy rõ kết quả. Với hai trạng thái, mở hai ô theo cùng điểm neo và cùng cỡ, rồi dành cú lùi hoặc tiến chốt cho chi tiết cần thấy. Chọn đích của cú máy trước khi đặt tiếng lướt, tiếng khóa hoặc tiếng nhấn của hành động.

## Từ nội dung tới shot list

Trước khi khóa cỡ cảnh, đặt overlay vùng che social tại khung đầu, đỉnh và cuối mỗi zoom/lắc: kiểm biên mặt/chủ thể, đạo cụ, hành động, điểm tiếp xúc hoặc vật được theo dõi. Nếu dáng dưới không phục vụ câu chuyện, crop ở cỡ cảnh hợp lý, giữ điểm tựa và phối cảnh tự nhiên. Không thu nhỏ toàn cảnh vào một ô để né UI; ưu tiên đổi neo, lia hoặc bố trí các lớp. Với bối cảnh mới, đối chiếu vị trí camera và phối cảnh tại [cổng chuẩn hình](../tao-video-pixel-art-y-khoa/references/chuan-hinh-truoc-dien-hoat.md).

1. Viết câu hỏi và chuỗi hành động người xem phải theo được. Chọn mốc giải phẫu, vật nối, khoảng nhìn và chiều trên màn hình trước khi chuyển cỡ cảnh. Ghi định hướng ở khung đầu và sau mỗi lần nhìn gần hơn.
2. Tự chọn góc và cỡ theo thông tin cần lộ. Dùng trung cảnh nghiêng để thấy người, dụng cụ và điểm tì cùng lúc. Dùng cận ngang hoặc lát cắt khi cần phân biệt hai lớp mô. Dùng macro khi cùng một chi tiết còn quá nhỏ. Khóa máy khi hình có đủ chuyển động hoặc cần so sánh đồng thời. [Cách chọn góc, góc nhìn và chuyển cảnh](references/cach-chon-goc.md)
3. Trước khi render, lập các cảnh liên tiếp với mục đích, đối tượng, cỡ cảnh, góc nhìn, điểm neo, điều cần giữ, khung vào, khung ra, mốc hành động và preset. Một chuyển động máy chính trong mỗi cảnh. Một điểm dừng được xác định theo hành động giúp người xem theo kịp. [Bảng phân cảnh siêu âm](examples/sieu-am-v08/phan-canh.md)
4. Khi đã có BGM, lấy tempo và vị trí nhịp đầu từ file nhạc hoặc stem. Khai báo từng nhấn trong `motion_phrases` để renderer và SFX nhận cùng số khung. Với cụm tiến từng nấc, đặt `camera_step` ngay trên hit để máy chạm đích đúng lúc hình và tiếng nhấn. Giữ cỡ đã đạt đến nhịp kế. [Hoạt ảnh theo nhịp](references/hoat-anh-theo-nhip.md) · [Định dạng và lệnh dựng](references/tich-hop-engine.md)

Khi zoom qua các cấp quan sát, đưa camera về cùng một điểm neo trước khi đổi lớp hình. Ghi điều mới lộ ra bằng `scale_reveals` để kiểm từng cú zoom trên bản xuất. [Quy trình Macro-to-Micro](../tao-video-pixel-art-y-khoa/references/macro-to-micro.md)

Mỗi cảnh làm rõ một hành động khi tắt tiếng. Giữ mốc giải phẫu và hướng di chuyển qua các cỡ cảnh. Với cú nhấn nhiều nấc, bám cùng đối tượng và cùng điểm chạm trong một cú máy: mỗi tiếng trụ có một nấc tiến rồi giữ ngắn, không zoom trả giữa các nhịp. Khung khóa chỉ dùng khi cần dẫn mắt; bỏ khi điểm chạm đã đọc rõ. Chuyển động máy có đích, không rung chỉ vì có âm. Đặt chữ ở khoảng trống, chiếu lại đầu đường chỉ theo vật. [Ba nấc soạt của Thai ngoài tử cung V20](../tao-video-pixel-art-y-khoa/references/mau-thai-ngoai-tu-cung-v20.md). Dành thời gian đọc sau khi máy tới đích. [Mẫu bám đường đi trong vòi](../tao-video-pixel-art-y-khoa/references/mau-tinh-trung-gap-trung-v11.md) · [Mẫu bám lớp lót và dòng chảy](../tao-video-pixel-art-y-khoa/references/mau-ngay-co-kinh-v9.md)

Kiểm kích thước và vị trí của vật mốc ngay trước và sau cú cắt vào mặt cắt. Với hai ô so sánh, giữ trục dòng, tỷ lệ và mốc tương ứng để phần khác biệt dễ thấy. Với clip lặp, kiểm ảnh đầu/cuối gồm cả chữ và vật phụ. [Mẫu siêu âm và que thử](../tao-video-pixel-art-y-khoa/references/chuan-san-xuat-sieu-am-que-thu.md)

Khi tiến hoặc lùi trong hai ô, dùng một chuyển động chung và giữ nhãn đứng yên trên màn hình. Cập nhật đầu đường chỉ theo tọa độ đã chiếu của vật. Sau khi kết quả đã rõ, có thể lấy chuyển động cuối làm đà lùi máy. Với cụm tiến nhanh ở cảnh kết, khoanh đối tượng trước rồi cho mỗi nấc máy tới đúng một hit trên cùng điểm bám. [Mẫu vòng tránh thai nội tiết](../tao-video-pixel-art-y-khoa/references/mau-vong-tranh-thai.md)

Khi biến chứng làm vùng quan sát thay đổi, giữ đúng nơi sự cố bắt đầu. Nếu điểm đổi trạng thái nhỏ hoặc dễ nhầm, giữ cận đến lúc thấy rõ nó và hướng hậu quả; sau đó mới lùi để lộ xung quanh ([V20](../tao-video-pixel-art-y-khoa/references/mau-thai-ngoai-tu-cung-v20.md)). Có thể lùi sớm như [V05](../tao-video-pixel-art-y-khoa/references/mau-thai-ngoai-tu-cung.md) nếu mắt vẫn đọc được nguyên nhân. Dừng đúng chỗ để đọc cảnh báo, không dùng một quy tắc lùi cho mọi cảnh.

## Dựng và kiểm

- Chọn từ [thư viện chín preset](assets/camera-presets.json). Ghim tọa độ của chủ thể và tính camera ở số thực. Lấy mẫu nearest-neighbor trên khung đầu ra, giữ hai trục cùng tỷ lệ và lớp giải phẫu theo cùng hệ tọa độ. Duy trì pixel sắc, không motion blur, rung ngẫu nhiên, nghiêng vô cớ hay kéo méo sprite.
- Kiểm một đoạn thử có đủ khung trước, đúng lúc và sau khi nối hai cảnh. Sau khi xuất, chạy [kiểm bản MP4](scripts/kiem-tra-ban-xuat.py) để đối chiếu 9:16, fps, số khung, audio và tạo bảng khung xem trước. Xem bản 360 px với vùng che social, rồi xem liền đoạn có tiếng để kiểm điểm bám, chuyển cảnh và nhịp. Sửa lỗi tại shot hoặc mốc đang gây ra lỗi trước khi trả bản xuất.

## Đi từ thân áo vào mô

Khi người xem cần đường bao để định hướng, giữ nó qua cả cú xoay và mở/đóng lớp. Khung khóa điểm chỉ là tín hiệu tạm thời, không phải hình dạng mặt cắt. Phân nhịp khóa, đà máy, đến đích; xem [bổ sung VID-PX](../tao-video-pixel-art-y-khoa/references/bo-sung-vid-px-tu-cac-ban-da-duyet.md).

### Zoom của góc nhìn, không phải lắc chủ thể

Khi feedback chỉ rõ một cảnh, gắn camera vào cue **của đúng cảnh đó**. Trong [Căng tức ngực V21](../tao-video-pixel-art-y-khoa/references/mau-nguc-cang-tuc-khi-co-thai-v21.md), các pop mô tuyến 2–4–1 điều khiển zoom vào và nhả ra toàn cảnh; đoạn máu bắt đầu có hai cú nhấn khác. Ghép chữ sau camera, chiếu lại điểm đầu dây chỉ.

## Điều khiển máy bằng biến đổi nhìn thấy

Bám một landmark thật qua cận và lia; chốt điểm đến bằng trạng thái mới cần lộ, không phải tự động dịch máy trên mọi phách. Có thể dùng ease-in/out, đà tới đích đúng hit rồi giữ, hoặc follow liên tục theo mặt trước của dòng/hạt/sóng. Tác động mạnh chỉ punch/rung ngắn nếu cơ chế đọc rõ hơn; thấm, lan, chảy và biến dạng mềm ưu tiên máy ổn định hoặc bám mượt. [Câu hành động và SFX](../rhythmic-sfx-pixel-art/references/hanh-dong-va-sfx.md). Kiểm đủ hình trước–lúc–sau ở cùng landmark.

## Giữ chính vùng biến đổi trong social-safe
Theo [case V11](../tao-video-pixel-art-y-khoa/references/bai-hoc-v11-hanh-dong-am-camera.md): trước khi render cận, chiếu bbox thật của vùng hoạt động + bộ phận liền kề quan trọng qua camera, overlay UI social và kiểm mọi frame. Không chỉ kiểm tracker center. Reframe/giảm scale trước khi xuất; kick ngắn theo hit rồi settle. Nhịp đi theo cơ chế, không zoom/rung vì thiếu thay đổi vật liệu.
