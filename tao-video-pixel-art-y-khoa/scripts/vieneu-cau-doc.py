import argparse
import json
import logging
import os
from pathlib import Path
import sys
import wave


def main():
    # Windows shell redirection can otherwise fail on Vietnamese preset names.
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Synthesize numbered Vietnamese voice-over clips.")
    parser.add_argument("script", type=Path, help="UTF-8 JSON array of objects with a speech field")
    parser.add_argument("output", type=Path, help="Folder for the numbered mono WAV clips")
    parser.add_argument("--voice", default="Ngọc Huyền")
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--runtime", type=Path,
                        help="Optional local folder with VieNeu packages and cached models")
    args = parser.parse_args()
    runtime = args.runtime
    local = Path.cwd() / ".vieneu-runtime"
    if runtime is None and local.is_dir():
        runtime = local
    if runtime is not None:
        runtime = runtime.resolve()
        packages, models = runtime / "packages", runtime / "hf"
        if not (packages / "vieneu").is_dir() or not (models / "hub").is_dir():
            parser.error("The local runtime needs packages/vieneu and hf/hub.")
        sys.path.insert(0, str(packages))
        os.environ.setdefault("HF_HOME", str(models))
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
    lines = json.loads(args.script.read_text(encoding="utf-8-sig"))
    if not lines or any(not item["speech"].strip() for item in lines):
        parser.error("Each narration line needs a non-empty speech field.")
    args.output.mkdir(parents=True, exist_ok=True)
    paths = [args.output / f"vo-{i:02d}.wav" for i in range(1, len(lines) + 1)]
    if any(path.exists() for path in paths):
        parser.error("Choose an output folder without numbered clips for this script.")
    import numpy as np
    from vieneu import Vieneu

    logging.basicConfig(level=logging.INFO)
    tts = Vieneu(mode="v3turbo", backend="onnx", precision="fp32", threads=args.threads)
    presets = {identity: label for label, identity in tts.list_preset_voices()}
    if args.voice not in presets:
        parser.error(f"Preset not found. Available presets: {', '.join(presets)}")
    print(f"Preset: {presets[args.voice]}", flush=True)
    for i, (line, out) in enumerate(zip(lines, paths), start=1):
        audio = np.asarray(tts.infer(
            line["speech"], voice=args.voice, temperature=.63, top_k=20, top_p=.92,
        ))
        if audio.ndim != 1 or audio.size == 0 or not np.isfinite(audio).all():
            raise ValueError(f"Invalid waveform at line {i}.")
        samples = np.rint(np.clip(audio, -1, 1) * 32767).astype("<i2")
        incomplete = out.with_suffix(".wav.part")
        with wave.open(str(incomplete), "wb") as wav:
            wav.setparams((1, 2, tts.sample_rate, len(samples), "NONE", "not compressed"))
            wav.writeframes(samples.tobytes())
        incomplete.replace(out)
        print(f'{i:02d} {len(audio)/tts.sample_rate:.2f}s {line["speech"]}', flush=True)


if __name__ == "__main__":
    main()
