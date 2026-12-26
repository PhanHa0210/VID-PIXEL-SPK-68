# PRE-FLIGHT kho mẫu VID-PX

Chạy trước khi vẽ bất cứ component/asset mới hoặc đổi hình/thông số hình của component cũ. Không chờ đến khi video đã render mới tra mẫu.

1. Liệt kê component cần cho cơ chế: anatomy, nhân vật, dụng cụ, BG, title/chữ, label/leader, HUD/tua, FX, tiếng, mã chuyển động. Tra tên/đồng nghĩa trong [thư viện tài sản](thu-vien-tai-san.md), `scripts/component_pixel.py`/registry, `assets/thu-vien/*/README.md`, catalog bản duyệt `examples/ma-dung-da-luu` và các overlay đã chốt. Đừng coi tìm không thấy ở một folder local là kho không có.
2. Mở **file/renderer thực** và hình/MP4 đã duyệt ở khung liên quan; kiểm phiên bản, view, vị trí, màu/nét, tỷ lệ, variant và phạm vi sử dụng. Ưu tiên bản canonical/chốt mới nhất đúng loại. Bản thử nghiệm không thay mặc định. Nếu có mẫu phù hợp nhưng thiếu file/sha, khôi phục hoặc báo thiếu; không tự thay bằng hình tự vẽ.
3. Lập mapping trước render: tên component, kết quả tìm kiếm (mẫu/chưa có), nhóm/đường dẫn chính xác + SHA, phiên bản/chốt nào, mode `exact`/`adapt documented parameters`/`new`, tham số thay có căn cứ, source proof, frame proof. Nếu dùng mẫu, gọi/import chính code hoặc ghép đúng layer; chỉ đổi tham số mà API và bài cho phép, không vẽ imitation. Nếu không có mẫu phù hợp, ghi các nơi đã tra và lý do; làm mẫu mới theo cổng hình tĩnh. Không promote draft làm mẫu.
4. Trước full render, soi reference và khung dự kiến cạnh nhau ở 360 và cận; kiểm điểm neo, variant, đúng hình/nhịp và safe zone. Bắt buộc bản kết quả thực có cùng asset và checksum. Dùng cổng hình/PIX đang có; fail các dòng chưa xác minh. Không đổi template chung khi chỉ sửa một bài.

Ví dụ đã chốt: **HUD tua nhanh**. Nhóm `tua-nhanh-pixel`, `assets/thu-vien/tua-nhanh-pixel/ve_thanh_phan.py` gọi qua `component_pixel.nhom`. README mặc định `compact`, `position='top-left'`, neo native (54,142) = master (162,426); chữ trong HUD 15 px native. Tinh trùng sống V8 (đã duyệt; archive `examples/ma-dung-da-luu/tinh-trung-song-v8/render.py`) dùng đúng module, `hud(...position='top-left')`, `scrub(...safe_box=(0,0,360,640), side_bands=((0,83),(264,360)),scan_y=(0,639))` và avoid_boxes bảo vệ nội dung. Đổi label/ngày/tuần theo API và y khoa của bài; không tự tạo pill khác hoặc đổi sang thử nghiệm bottom-left của Thai ngoài V16. Khi HUD không phù hợp một pha giải thích, tắt tại mốc về nhịp thật hoặc căn camera để mẫu mặc định không che mô; không tùy tiện đổi góc. Dành khoảng cho chữ và kiểm crop social trên MP4 thực.

Bảng mapping mẫu (điền đường dẫn local/repo thật, không dùng tên chung):
| Component | Nhóm / phiên bản duyệt | Mã/asset và SHA | Mode và tham số | Proof reference → preflight |
|---|---|---|---|---|
| HUD tiến thời gian | tua-nhanh-pixel / TT sống V8 | exact ve_thanh_phan.py, hash thật | exact compact, top-left; chỉ label mốc | khung MP4 V8 và khung cảnh mới |
| Tử cung nghỉ | tu-cung-am-dao-nghi / bản canonical V6 | asset/mask chính xác | exact silhouette, chỉnh lớp nội bộ có căn cứ | wide/cận/360 |
| Component chưa có | tra registry + examples + overlays | nguồn tham chiếu hợp lệ | new; lý do không có mẫu phù hợp | hình tĩnh đã soi trước animate |

Giữ các quy tắc text, clinical, audio/camera và static gate hiện có; cổng kho mẫu không thay chúng.
