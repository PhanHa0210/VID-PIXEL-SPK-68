# Thư viện nhạc nền VID-PX

## Adventure G · 727209 · 142 BPM (Thai ngoài tử cung V20)

Đây là nhạc **chưa có hiệu ứng**: [Pulse 1 Lead](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/bgm/chip_adventure_G_727209_pulse1_lead.flac), [Pulse 2 Harmony](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/bgm/chip_adventure_G_727209_pulse2_harmony.flac), [Bass](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/bgm/chip_adventure_G_727209_triangle_bass.flac), [Drums](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/bgm/chip_adventure_G_727209_noise_drums.flac), [MIDI](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/bgm/chip_adventure_G_727209.mid). Bốn FLAC khớp PCM của stem gốc; không tải âm nền bằng cách lọc từ MP4 đã phối.

[Preset/mức chốt V20](../../../examples/ma-dung-da-luu/thai-ngoai-tu-cung-v20/bgm-config.json) · [luồng chỉnh âm](../../../references/luong-am-thanh-vid-px.md) · [các mẫu đã lưu trước đó](../../../references/ma-dung-va-am-thanh-da-toi-uu.md). Chọn theo bài và theo yêu cầu, không mặc định lấy V20 cho clip khác.


## Adventure G · 537474 · 150 BPM (tham khảo Nghén)

Chipgen tạo trực tiếp Adventure, G major, 150 BPM, seed 537474, 16 bars, 48 kHz. Nhạc chưa trộn SFX: [Lead](adventure-g-537474-150/chip_adventure_G_537474_pulse1_lead.flac), [Harmony](adventure-g-537474-150/chip_adventure_G_537474_pulse2_harmony.flac), [Bass](adventure-g-537474-150/chip_adventure_G_537474_triangle_bass.flac), [Drums](adventure-g-537474-150/chip_adventure_G_537474_noise_drums.flac), [MIDI](adventure-g-537474-150/chip_adventure_G_537474.mid), [preset](adventure-g-537474-150/preset.json).

Phối tham khảo ở bài Nghén: lead 43%, harmony 35%, bass 40%, drums 35%, không duck. Đây là nhạc tham khảo được người dùng chọn; không thay preset mặc định. Không lưu cảnh cửa sổ hay toàn V21 làm mẫu chuẩn vì người dùng chỉ chốt tạm video và chưa duyệt góc nhìn.

## Adventure C · seed 684271 / 684277 / 684289 · 150 BPM (đau bụng kinh V4)

Ba seed procedural **original** độc lập, 8 bars, 48 kHz, 4 stem rời. [Sinh bank từ mã giữ nguyên](../../../examples/ma-dung-da-luu/dau-bung-kinh-v4/README.md#tái-tạo-bank-âm-thanh-riêng) · [Mã phát âm](../../../examples/ma-dung-da-luu/dau-bung-kinh-v4/audio_new.py) · [Danh mục SHA](../../../examples/ma-dung-da-luu/dau-bung-kinh-v4/source/new-audio/MANIFEST.json). Chỉ lưu code và hash tính từ WAV, không nhân bản WAV đầy đủ sang Git; tái tạo offline từ seed. Bản V4 dùng 684271, stem Lead 25% / Harmony 30% / Bass 35% / Drums 30%, BGM bus 56,23% (−5 dB so baseline), SFX bus 125,89% (+2 dB), không duck. Đo BGM −26,8 LUFS, SFX −20,2 LUFS trước master. So độ nổi cue với bed trên clip mới trước khi chốt; không mặc định ép mọi video theo công thức này.
