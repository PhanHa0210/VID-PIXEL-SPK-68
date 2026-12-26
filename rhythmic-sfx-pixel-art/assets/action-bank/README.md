# Action Foley · bank nguyên bản bổ sung VID-PX

48 dry WAV PCM16 mono 48kHz: 6 nhóm, 24 vai trò × soft/firm. Tất cả là original non-musical procedural Foley tạo nội bộ, không lấy sample từ reference, không chứa BGM. [Manifest](manifest.json) ghi family/action/variant, seed, SHA, length, peak/RMS, onset sample 10%-peak (mốc gần onset), gain đề xuất, nhãn sử dụng. Onset proxy không phải đỉnh diễn biến: với strain-rise/flow, chọn mốc bắt đầu hoặc crest đúng cảnh và ghi riêng. Dùng mức gain theo clip; soft/firm cũng đổi timbre/duration, không chỉ gain.

- strain: stretch, squeeze, strain-rise, release
- liquid: drip, flow, splash, absorb
- separation: tear, peel, break, unfold
- contact: slip, dry-friction, soft-touch, stop
- bio: pulse, contract, pain-accent, pressure-release (cue minh họa, không là audio lâm sàng)
- navigation: tick, accel, reveal, lock (tra UI/pixel-lock/dash đã duyệt trước; đây là lựa chọn thêm)

`wav/` trong kho local/Library có 48 file mới thật (tổng ~1,39 MB); Git lưu generator và manifest chính xác thay vì nhân 48 WAV. Trên checkout mới, chạy `python ensure_bank.py --out wav` để tái tạo và kiểm toàn bộ SHA, tên dạng `family__role__variation.wav`. Không đổi hay xóa 384 WAV trong bank mặc định; V4 vẫn có generator 3 seed original và 93 Foley. Tra [định tuyến hành động](../../references/hanh-dong-va-sfx.md) và lấy SHA manifest trước khi mix. Nếu cần bank mới, dùng đường dẫn mới trống, không ghi đè WIP.

```sh
python generate_foley.py --out /tmp/vid-foley --manifest /tmp/vid-foley-manifest.json --preview /tmp/vid-foley-audition.wav
python test_foley.py
```

NumPy/SciPy, không mạng; preview dry 48 vai theo thứ tự manifest, mỗi đoạn cách 160ms, không nhạc. Test tái tạo SHA, PCM, headroom, DC, độ dài, fade/zero sample và độ khác soft/firm. Không thay thế thử nghe trên loa nhỏ/mono cùng hình.

Khi mix vào score/cue riêng của episode, đọc file và mốc onset, map source-start sample + reference-sample đến frame hành động; đặt lead trước/tail sau nếu có lý do. Không sửa engine/score mặc định để ép mọi clip dùng bank này.
