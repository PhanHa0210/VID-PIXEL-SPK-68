# Chặn lỗi lặp: từ hình đã thấy đến MP4

Áp cổng này cho video mới có **nhân vật chủ đạo**, sửa tạo hình/chi thể/giải phẫu chính, đổi ngôn ngữ hình hoặc sửa lỗi đã bị chê lặp lại. Không cần dựng lại gate cho đổi âm hoặc chữ giữ nguyên hình; đối chiếu phần giữ nguyên trên MP4 cuối. [Cổng hình tĩnh](chuan-hinh-truoc-dien-hoat.md) và [PIX](../../kiem-thu-video-pixel-art/SKILL.md) vẫn là hai bước riêng.

## 1. Chốt nguồn nhìn thấy, không chọn theo tên file

- Mở **video đã chốt hoặc khung người dùng chỉ đích danh**. Ghi phiên bản, frame/giây, vai trò của ảnh (đã chốt hay chỉ được chọn làm tham chiếu), dáng/góc và chi tiết phải giữ. Đo scale theo đầu–vai–thân chung khi so; không lấy bụng bầu rõ ở một clip khác làm chuẩn kích thước cho thai mới.
- Ghi đúng lớp mà renderer đọc (tên/phiên bản, đường dẫn trong project, SHA-256), và phân biệt `exact` (tệp y hệt nguồn), `adapted` (ghi phần sửa, giữ dấu vết của bản gốc) và `new` (ghi nguồn nghiên cứu và lý do không dùng được lớp cũ). So **frame thực** với chuẩn, không dùng checksum để thay cho mắt. Có trong repo, trùng tên nhân vật hoặc giống palette không có nghĩa đã duyệt hình. Nếu không mở được mẫu được chỉ định, tìm lại MP4/source; báo thiếu và xin chốt tham chiếu thay, không hạ xuống một sprite cũ rồi coi là đã qua cổng.
- Bài đau bụng V1 đã đọc đúng một sprite Linh kỹ thuật nhưng không đọc pose V22/nghén làm mẫu cho frame cuối. Lớp cẳng tay mới đè lên tay gốc chưa loại bỏ. Không gọi biến thể đổi áo/pose là dùng nguyên mẫu. Nghén V21 chỉ tham khảo diễn xuất/điểm tì nếu phù hợp; phối cảnh cửa sổ chưa duyệt. Với Siêu âm V22, người dùng chọn làm tham chiếu nét/góc, không có nghĩa mọi pose hay tuổi thai của mẫu được chốt cho bài mới.

## 2. Hình tĩnh trước hoạt ảnh: hai cửa, không tự duyệt theo cảm giác

**Cửa thiết kế**: một hình đọc được cho câu hỏi, tác nhân → phản ứng → kết quả; cùng neo để người xem theo được. Lấy nguồn y khoa chính thống cho vị trí mô, quan hệ trước/sau và phrasing điều kiện. Không thêm cơ chế/hành vi chi tiết nếu nguồn chỉ mô tả triệu chứng. Chọn nền và camera sau khi chủ thể đúng: cảnh có người phải có điểm tựa hiểu được hoặc crop trên một lớp tự nhiên (bàn/đạo cụ) chứ không để hình nửa thân trôi. Khi chưa duyệt hình, chỉ dựng ảnh tĩnh và một đoạn test ngắn nếu cần, chưa dựng cả clip.

**Cửa đối chiếu trực quan**:
1. Nộp bảng **chuẩn ↔ frame hero từ đúng renderer**, cùng scale hoặc ghi rõ nơi khác; đối chiếu mặt/tóc/nét, đầu–vai–thân, mức phát triển của chủ thể, palette, tay, khoảng thở/crop. Có khung rộng, crop/zoom lớn nhất và một khung 360×640 phủ UI. Không thay bằng board vẽ tay chưa đi qua loader.
2. Với pose mới: tách lớp như mặt/thân/tay/đạo cụ. Vẽ hoặc lấy pose đủ khớp vai → khuỷu → cổ tay → ngón; **bỏ tay cũ dưới lớp pose mới** bằng compositing/mask hay cel thay toàn chi, không chồng hai dáng. So trước/tại/sau điểm tì ở đủ ba cel, kiểm bóng và occlusion. Không sửa bằng kéo giãn thân, rung máy hoặc một sprite thay màu.
3. Đặt nhãn cạnh chi tiết, neo thực; nếu cùng bố cục quá rối, bớt yếu tố hoặc thay trục dẫn mắt trước khi thêm hit. Tăng kịch tính bằng chuyển trạng thái thật (tiếp xúc, đổi hình, dòng đi/hậu quả), cộng âm/camera theo nhịp của chính việc đó; không thêm hiệu ứng vô cớ hoặc cắt sang prop không trả lời câu hỏi. Test hành động cần hiểu khi tắt tiếng.
4. Người soát nhìn bảng, ghi **đạt / cần sửa / chưa kiểm**, bằng chứng và lý do. Chỉ cần yêu cầu người dùng xem bản tĩnh khi họ đã yêu cầu duyệt hoặc đang chọn tài sản/kiểu mới có ảnh hưởng lớn. Khi lỗi lặp, dùng một lượt soát độc lập nếu có; thiếu người soát hoặc thiếu ảnh so thì ghi rõ. Nếu chưa qua gate, sửa hình trước full render, không dùng QA kỹ thuật bù.

## 3. Gắn bằng chứng vào renderer và bản xuất

Dùng [check_visual_preflight.py](../scripts/check_visual_preflight.py) khi áp cổng trên. Lưu manifest cùng source; các đường dẫn dưới project, không ghi URL tải tạm, raw chat hoặc hồ sơ cá nhân. Loader chạy `validate(manifest, project_root)` trước khi xuất full, rồi đọc chính các đường dẫn `assets[].actual.path` đã chứng thực; không có đường dẫn dự phòng âm thầm. Mọi thay đổi nguồn, pose/crop lớn hoặc mức zoom làm đổi kiểm phải cập nhật bằng chứng và băm lại; không sao chép giấy thông hành cũ.

`python -B tao-video-pixel-art-y-khoa/scripts/check_visual_preflight.py <project>/visual-preflight.json --root <project>`

| Trường JSON | Nội dung |
| --- | --- |
| `reference` | `title`, `version`, `locator` (frame/giây hay khung đã chỉ định), `approval` = `user-approved` hoặc `user-selected-reference`, `file`. |
| `has_character` | Boolean; có người thì có asset `role: "character"`, board `poses`, và xác nhận `limbs`, `expression`. |
| `assets[]` | `role`, `version`, `mode` = `exact`, `adapted`, `new`; `actual`; `base` cho exact/adapted, `change` cho adapted/new. Mỗi bản ghi tệp là object `{"path":"...", "sha256":"..."}`. |
| `proofs` | Tệp PNG `comparison` (chuẩn ↔ hero thực), `wide`, `close`, `phone` (360×640 có overlay), và `poses` nếu có người. |
| `review` | `reviewer`, `decision: "pass"`, `criteria` là object với `reference_match`, `shape_and_crop`, `visual_causality`, `social_safe`; thêm `limbs`, `expression` khi có người. Mỗi mục có `status: "pass"` và `evidence` nêu frame/so sánh, không chỉ ghi “OK”. |

Script chặn metadata/byte không khớp và hồ sơ chưa duyệt; không suy ra nét đẹp, giải phẫu, pose hay phán đoán y khoa từ ảnh. Bước sau: xem **MP4 đúng hash** ở 360 px, kiểm cùng các mốc trước–điểm–sau, nhịp nhìn khi tắt tiếng, chữ/overlay khi zoom, nghe hoặc ghi rõ chưa nghe và đo AAC. Nếu có lỗi lặp giữa hai phiên bản, ghi frame/asset đổi thật; mô tả thay đổi không thay thế bản xuất đã kiểm.

## Vì sao lấy các vai Agency này

Các vai là nguồn thiết kế công đoạn, **không cài app, không thêm runtime, không mặc định mở 7 agent**. Pin catalog [b279797](https://github.com/msitarzewski/agency-agents/tree/b279797b8f4427a466657b6e051cc329c1374a5b); app [05ee5fb](https://github.com/msitarzewski/agency-agents-app/tree/05ee5fb1dc673a18c5e29361eba257fc75e723af) chỉ phân phối và đối soát phiên bản persona, không tự kiểm hình cho VID.

- [Brand Guardian](https://github.com/msitarzewski/agency-agents/blob/b279797b8f4427a466657b6e051cc329c1374a5b/design/design-brand-guardian.md): ảnh chủ duyệt, nhận diện nhìn được và so cạnh, không dùng asset “có trong kho” làm tiêu chuẩn.
- [Visual Storyteller](https://github.com/msitarzewski/agency-agents/blob/b279797b8f4427a466657b6e051cc329c1374a5b/design/design-visual-storyteller.md) + [Short-Video Editing Coach](https://github.com/msitarzewski/agency-agents/blob/b279797b8f4427a466657b6e051cc329c1374a5b/marketing/marketing-short-video-editing-coach.md): chọn hình trả lời đúng câu hỏi, một việc mỗi nhịp, tác động nhìn thấy, máy và âm nhấn đúng lúc; không bê công cụ/dự án mẫu.
- [Evidence Collector](https://github.com/msitarzewski/agency-agents/blob/b279797b8f4427a466657b6e051cc329c1374a5b/testing/testing-evidence-collector.md): lưu file thực, frame/ảnh và kiểm tương ứng với từng nhận định; ảnh tĩnh không chứng minh chuyển động.
- [Reality Checker](https://github.com/msitarzewski/agency-agents/blob/b279797b8f4427a466657b6e051cc329c1374a5b/testing/testing-reality-checker.md): mặc định chưa đạt khi chưa thấy bằng chứng, kiểm từ bản xuất thay vì nghe lời tuyên bố. Giữ điểm chặn cho lỗi nhìn thấy ở 360.
- [Technical Artist](https://github.com/msitarzewski/agency-agents/blob/b279797b8f4427a466657b6e051cc329c1374a5b/game-development/technical-artist.md): chỉ lấy nguyên lý phân lớp/điểm nối và giới hạn kỹ thuật; không mang shader/LOD game vào video Pixel. [Clinical Evidence Agent](https://github.com/msitarzewski/agency-agents/blob/b279797b8f4427a466657b6e051cc329c1374a5b/healthcare/healthcare-clinical-evidence-agent.md): phân biệt bằng chứng, minh họa và chẩn đoán, dùng nguồn y khoa thực; không dùng persona thay chuyên môn.
