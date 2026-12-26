# Map cue hành động (tùy chọn)

Bản đồ tách từ timeline/render/performance hiện có, không thay engine. `reference_sample` là offset của nhấn đại diện trong WAV từ đầu file (onset manifest khi phù hợp; xác định crest nếu strain/flow). Mốc phát cue và điểm đại diện là hai giá trị khác nhau. Điền `camera_arrive_frame` chỉ khi chủ ý cho máy tới đích đúng hit; nếu follow liên tục không cần.

```json
{
  "fps": 30, "sample_rate": 48000, "duration_frames": 60,
  "events": [
    {"id": "contact", "role": "impact", "visual_frame": 12,
      "source_start_sample": 19000, "reference_sample": 200,
      "anchor": "điểm tì", "visible_change": "vật mềm biến dạng",
      "cue_id": "contact__soft-touch__firm.wav", "camera_arrive_frame": 12,
      "rms_window_ms": 100}
  ]
}
```

```sh
python scripts/kiem-tra-cue-hanh-dong.py plan.json --bgm bgm.wav --sfx sfx.wav --report audit.json
```

Hai WAV phải cùng sample rate/độ dài timeline, PCM16. `min_margin_db` chỉ khai báo cho hit chủ đích cần nổi (ví dụ 3dB thử nghiệm); nếu không có, RMS chỉ báo để chọn. Cần kiểm MP4/AAC thực tế, mắt và ears riêng; báo cáo script **không** chứng minh đã xem/nghe phát liên tục. Nếu chỉ có MP4, không giả tách SFX/BGM để đo.
