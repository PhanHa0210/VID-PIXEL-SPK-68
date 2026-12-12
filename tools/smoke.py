"""Exercise the packaged music, beat, mix, renderer and output checks."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
CAMERA = ROOT / "camera-shot-direction-pixel-art/scripts"
SOUND = ROOT / "rhythmic-sfx-pixel-art/scripts"
VIDEO = ROOT / "tao-video-pixel-art-y-khoa"


def run(script, *args):
    subprocess.run([sys.executable, "-B", str(script), *map(str, args)], check=True)


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    parser.add_argument("--chipgen", type=Path, default=ROOT / ".tools/chipgen/skills/chipgen/scripts/chipgen.js")
    parser.add_argument("--sfx-tool", type=Path, default=ROOT / ".tools/sfx-tool/bin/sfx-tool.js")
    parser.add_argument("--out", type=Path, default=ROOT / "output/smoke")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    cmd = ["node", str(args.chipgen), "music", "--mood", "adventure", "--key", "C",
           "--bars", "8", "--bpm", "142", "--seed", "663611", "--sr", "48000", "--out", str(out)]
    generated = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8")
    bgm = Path(json.loads(generated.stdout)["files"]["mix"])
    analysis = out / "beat.json"
    timeline = out / "timeline.json"
    shot = out / "shot-list.json"
    score = out / "score.json"
    ffmpeg_args = ("--ffmpeg", args.ffmpeg)
    sfx_args = ("--sfx-tool", args.sfx_tool, *ffmpeg_args)
    run(SOUND / "phan-tich-bgm.py", bgm, analysis, *sfx_args,
        "--bpm", 142, "--first-beat", 0, "--downbeat-index", 0, "--key", "C major")
    write(shot, {"fps": 30, "frames": 60, "canvas": [1080, 1920],
                  "music": {"bpm": 142, "meter": 4, "offset_s": 0, "source_offset_s": 0},
                  "markers": {"cham": {"beat": 3, "offset_frames": 3}},
                  "shots": [{"id": "hook", "in": 0, "out": 60, "move": "push-in",
                             "goal": "Giữ cú chạm ở khung đã vẽ.", "anchor": "Bàn tay",
                             "subject": "Tay và bụng", "framing": "Cận", "angle": "Nghiêng",
                             "rest": "Giữ điểm chạm", "hits": ["cham"]}]})
    run(CAMERA / "tao-timeline.py", shot, timeline, "--beat-analysis", analysis)
    write(score, {"id": "smoke", "seed": 663611,
                  "patterns": {"cham": [{"family": "gel", "db": 0, "length": .14, "at": "0", "layer": "lead"}]},
                  "events": [{"id": "cham", "marker": "cham", "pattern": "cham", "timing": "locked"}]})
    run(SOUND / "phoi-theo-nhip.py", score, timeline, analysis, bgm, out / "mixes", *sfx_args, "--profiles", "c")
    video = out / "smoke.mp4"
    run(VIDEO / "examples/nhau-thai-v27/render.py", "--frames", 60, "--output", video,
        "--audio", out / "mixes/c/mix.wav", *ffmpeg_args)
    run(CAMERA / "kiem-tra-ban-xuat.py", video, timeline, out / "proof.png", *ffmpeg_args)


if __name__ == "__main__":
    main()
