# Chỉnh âm mà không dựng lại hình

[Nhạc nền riêng](../assets/thu-vien/nhac-nen/README.md) · [Sound effect đã dùng](../assets/thu-vien/sound-effect/README.md) · [Bản V20 lưu đủ mã](../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/README.md).

1. **Tạo nhạc nền**: mood, key (cố định hoặc Random), BPM, số ô nhịp, seed là thông số sinh nhạc của Chipgen. Xuất **manifest + từng stem**. Nếu thay mood/key/bars/seed trong clip V20, giữ **142 BPM** rồi cấp `source_manifest` của bản mới. Đổi BPM thật sự phải sửa timeline hình và tiếng; script không giả vờ remux lệch beat. Dùng [lệnh Chipgen và quy tắc chung](am-thanh-tham-chieu.md); không gọi bộ sinh nhạc nếu chỉ đổi mix.
2. **Phối âm**: đặt `stem_gains` theo `p1` = Lead, `p2` = Harmony, `bass`, `drums`; có `loop`, mức toàn nhạc `bgm_gain`, độ sáng từng stem `stem_lowpass_hz`, mức hiệu ứng chung `fx_gain`, từng tiếng `cue_gains`, `fades_ms.in/out`, và `duck_db`. Giá trị `duck_db: 0` giữ nhạc đều (bản V20 đã duyệt); số âm áp duck chỉ vào cue được đánh dấu, không tự chọn vì có tiếng động. Không đổi các thông số còn lại khi không được yêu cầu. Fades là fade đầu/cuối tổng clip; trần peak là gain master tuyến tính cố định cho toàn đoạn, không tự hạ từng nhịp. Có thể đặt trần master bằng `master_linear_gain`.
3. **Kết xuất audio-only**: script không import renderer hình. `--buses` xuất BGM, Foley đã cân gain và Foley dry thành file tách. `--remux` giữ nguyên bitstream H264 và thay đúng tiếng, chọn file đích mới. `--effects` chỉ xuất các tiếng đại diện đã lập danh mục, không trộn vào MP4.

**Ví dụ yêu cầu: “Lead lên 55%, tiếng POP rách to thêm khoảng 2 dB, nhạc vẫn đều.”** Không khởi chạy bộ vẽ. Đặt JSON:

```json
{"stem_gains":{"p1":0.55},"cue_gains":{"pop-rach":1.26},"duck_db":0}
```

Từ thư mục mã V20, nếu dùng bản Git thì ghép lại MP4 nguồn trước:

```sh
python -B replay.py --materialize /tmp/VID-PX-Tai-Sao-Thai-Ngoai-Tu-Cung-V20-1080p.mp4
python -B audio.py /tmp/mix-v20 --settings /tmp/chinh-am.json --buses \
  --remux /tmp/VID-PX-Tai-Sao-Thai-Ngoai-Tu-Cung-V20-1080p.mp4 /tmp/v20-chinh-am.mp4
```

1,26 là mức vào Foley xấp xỉ +2 dB trước làm mềm/giới hạn đỉnh, không hứa +2 dB tuyệt đối ở toàn đoạn. Kiểm clip ở đoạn có tiếng chỉnh và so hash H264; không đặt preset của bài này làm mặc định chung. Mã tương thích timeline V20, các bài khác có thể tái dùng stem/tiếng hoặc áp cấu trúc tách hai bus với mốc riêng.


## Đổi seed/tempo theo yêu cầu — ví dụ Nghén 22/12/2026
- Khi chỉ đổi seed, key hay stem gain ở cùng tempo, tái tạo đúng manifest cho seed yêu cầu, giữ stem SFX độc lập, cue & nguyên bitstream hình. Đối chiếu hash luồng H.264 trước/sau remux. Không gắn nhãn seed mới lên nhạc khác hay chỉ đổi cao độ/mức âm.
- Khi người dùng đổi BPM, quy đổi mốc hình và tiếng theo cùng tỷ số tempo (142→150 là 150/142; 30fps: frame đích = round(frame nguồn × 142/150)). Giữ pitch nếu đổi nhịp không phải đổi key; tốt nhất sinh BGM trực tiếp tại BPM và key yêu cầu, retime riêng SFX nếu cần. Kiểm số khung, duration, cue sample và AAC thực tế; không speed riêng nhạc làm lệch hình.
- Mỗi lớp SFX mới phải có hành động hoặc thay đổi hình phù hợp. Kiểm tiếng đáp trên phách lẻ theo chuyển động, ưu tiên rõ nhịp và loại âm hợp vật liệu. Kiểm true peak / loudness sau AAC; nêu rõ nếu chưa nghe phát liên tục.
- [Adventure G seed 537474 / 150 BPM](../assets/thu-vien/nhac-nen/README.md#adventure-g--537474--150-bpm-tham-khảo-nghén): preset tham khảo, không thay mặc định 142 BPM hay mọi bài khác. Tỷ lệ stem lead 43%, harmony 35%, bass 40%, drums 35%, không duck; chỉ là mức phối của bài đã thử, giữ khả năng chỉnh độc lập.

## Khi nghe nền át tiếng động

Đo riêng BGM/Foley trước master và cửa sổ quanh cue, không suy tỷ lệ gain từ LUFS của cả MP4. Ưu tiên giảm bus/cue phụ chồng tiếng, chọn biến thể theo vật liệu, hoặc cắt đuôi khi cụm nhanh; không tự đổi nhạc/seed hay duck. V4 Đau bụng kinh là ví dụ **riêng bài đã duyệt**: BGM −5 dB, SFX +2 dB so V3, 25/30/35/30 các stem, 103 cue giữ nguyên, no duck. BGM −26,8 LUFS, SFX −20,2 LUFS trước master, AAC −17,9 LUFS/−1,5 dBTP. Không đặt con số này làm mặc định. [Mã V4](../examples/ma-dung-da-luu/dau-bung-kinh-v4/README.md) · [chọn họ âm và kiểm cue](../../rhythmic-sfx-pixel-art/references/hanh-dong-va-sfx.md).
