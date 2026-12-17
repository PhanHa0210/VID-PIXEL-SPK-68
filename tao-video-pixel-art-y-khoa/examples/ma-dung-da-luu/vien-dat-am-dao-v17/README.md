# Viên đặt âm đạo / Hoạt động thế nào? — V17 đúng phom

[Bản MP4 1080p](VID-PX-Vien-Dat-Am-Dao-Hoat-Dong-The-Nao-V17-1080p.mp4) · [mã hình gốc](render.py) · [kiểm bản xuất](export-qc.json). Đây là bản cuối gửi sau khi đổi **toàn bộ mặt cắt** sang Nấm âm đạo V15 như đã yêu cầu. Không dùng phom cũ V16 để nhái bản này. Với cảnh mới, tham khảo [phom CTC nghỉ](../../../references/mau-mat-cat-tu-cung-am-dao-nghi.md) khi phù hợp góc.

- Lấy đúng `nhom('tu-cung-am-dao-v15').mat_cat()` và `mat_na_long_am_dao()`. Viên dừng ở (182,464), nhãn mảng bám đúng điểm dưới (163,443) trong lưới 360×640; chuyển động/hoạt chất nằm trong âm đạo, không chiếu xuyên CTC.
- V17 giữ nguyên âm thanh V16. [Timeline, BGM 325784, Foley và ban đầu kỹ thuật](../vien-dat-am-dao-v16/README.md) dùng lại từ kho V16, không chép thêm. [Nhóm vỉ/viên, hạt tan, tua và nền dẫn xuất](../../../assets/thu-vien/vien-dat-am-dao-v16/README.md) dùng chung và nền tĩnh đúng như mẫu; không ghi đè BG02.
- `Mảng nấm` nhãn ở cảnh cận, đủ đọc, trỏ đúng mảng phía dưới; không dùng cái tan của viên để ám chỉ mảng trắng biến mất tức thì. Tham chiếu nhịp POP → nghỉ → vút, giải phóng hạt có điểm tới rồi tua giảm 1–4 ở kho kỹ thuật V16.

Kiểm bằng `python -B ../replay_v17.py vien-dat-am-dao-v17`; thêm `--out /tmp/vien-dat-am-dao-v17-replay.mp4` để dựng hình và ghép lại AAC master.
