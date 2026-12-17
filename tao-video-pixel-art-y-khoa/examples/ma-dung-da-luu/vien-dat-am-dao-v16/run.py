"""Kiểm tra hoặc tái dựng đúng mẫu Viên đặt âm đạo V16; không thay đổi archive."""
from __future__ import annotations

from argparse import ArgumentParser
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import os
import subprocess as sp
import tempfile
import types
import wave

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[2]
REF = json.loads((HERE / "reference.json").read_text(encoding="utf-8"))
MASTER = HERE / REF["master"]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _replace(source, before, after):
    if source.count(before) != 1:
        raise RuntimeError("Mã archive không còn khớp điểm nối: " + before)
    return source.replace(before, after, 1)


@lru_cache(maxsize=1)
def original_renderer():
    f = HERE / "render.py"
    source = f.read_text(encoding="utf-8")
    assert sha(f.read_bytes()) == REF["source_render_sha256"]
    source = _replace(source, "P.parent/'tre-kinh-khi-co-thai-v1/render.py'",
                      "P/'replay_helpers.py'")
    bg = (HERE / REF["native_bg_rgba_png"]).resolve()
    source = _replace(source, "P/'bg-v9-ttkc-reference-match.png'", f"Path({str(bg)!r})")
    m = types.ModuleType("_archive_vien_dat_v16_renderer")
    m.__file__ = str(f)
    exec(compile(source, str(f), "exec"), m.__dict__)
    return m


def _mix_source():
    f = HERE / "mix.py"
    text = f.read_text(encoding="utf-8")
    assert sha(f.read_bytes()) == REF["source_mix_sha256"]
    lines = text.splitlines(keepends=True)
    # Use the archived renderer's state in this private namespace; don't replace a user import.
    assert sum(line.startswith("from render import ") for line in lines) == 1
    code = "".join(line for line in lines if not line.startswith("from render import "))
    m = original_renderer()
    env = dict(m.__dict__)
    return f, code, env


@lru_cache(maxsize=1)
def dry_score():
    """Exact synthesized V16 dry Foley and cue metadata; no WAV output or BGM."""
    f, code, env = _mix_source()
    mark = "# Revert ONLY BGM"
    assert code.count(mark) == 1
    exec(compile(code.split(mark, 1)[0], str(f), "exec"), env)
    s = env["S"]
    s.setflags(write=False)
    return s, tuple(sorted(env["events"], key=lambda x: x["frame"]))


def restore_bgm(folder):
    folder.mkdir()
    for stem, checksum in REF["dry_pcm_48000"].items():
        name = f"chip_adventure_C_325784_{stem}"
        p = HERE / "bgm" / f"{name}.flac"
        raw = sp.check_output(["ffmpeg","-v","error","-i",str(p),"-f","s16le","-"])
        if sha(raw) != checksum:
            raise RuntimeError("Stem FLAC sai SHA256: " + name)
        with wave.open(str(folder / f"{name}.wav"), "wb") as w:
            w.setparams((2,2,48000,0,"NONE","not compressed"))
            w.writeframes(raw)


def verify():
    assert sha(MASTER.read_bytes()) == REF["master_sha256"]
    assert sha((HERE / REF["native_bg_rgba_png"]).read_bytes()) == REF["bg_png_sha256"]
    assert sha((SKILL/"assets/thu-vien/vong-tranh-thai/tu-cung-mat-cat.png").read_bytes()) == REF["linked_shared_uterus_png_sha256"]
    assert sha((SKILL/"assets/thu-vien/nam-am-dao-v15/ve_thanh_phan.py").read_bytes()) == REF["linked_candida_code_sha256"]
    timeline = json.loads((HERE/"timeline.json").read_text(encoding="utf-8"))
    assert timeline["frames"] == REF["frames"] and timeline["music"]["seed"] == 325784
    assert all(e["sample"] == e["frame"]*1600 for e in timeline["events"])
    m = original_renderer()
    for i, expected in REF["rgb24_samples"].items():
        assert sha(m.frame(int(i)).tobytes()) == expected, f"Mẫu RGB {i} sai"
    sp.run(["ffmpeg","-v","error","-xerror","-i",str(MASTER),"-f","null","-"],check=True)
    print(f"OK: V16 MP4 gốc, full decode, {len(REF['rgb24_samples'])} RGB frames và timeline.")


def verify_mix(work):
    stems = work / "bgm"
    restore_bgm(stems)
    f, source, env = _mix_source()
    source = _replace(source, "P.parent/'vien-dat-am-dao-v13'/'bgm-config.json'", "P/'bgm-recipe-v13.json'")
    source = _replace(source, "P/'bgm'/f'chip_adventure_C_325784_{inst}.wav'",
                      f"Path({str(stems)!r})/f'chip_adventure_C_325784_{{inst}}.wav'")
    prior = Path.cwd()
    try:
        os.chdir(work)
        exec(compile(source,str(f),"exec"),env)
    finally:
        os.chdir(prior)
    assert sha((work/"mix-325784.wav").read_bytes()) == REF["audio_mix_wav_sha256"]
    print("OK: 4 stem PCM gốc, WAV bản phối trước AAC đúng SHA256.")


def render(work):
    prior=Path.cwd()
    try:
        os.chdir(work)
        original_renderer().video()
        sp.run(["ffmpeg","-y","-v","error","-i","picture.mp4","-i",str(MASTER),"-map","0:v:0","-map","1:a:0",
                "-c","copy","-movflags","+faststart","-video_track_timescale","600","vien-dat-v16-replay.mp4"],
               check=True)
    finally:
        os.chdir(prior)
    print(work/"vien-dat-v16-replay.mp4")


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--verify-mix",action="store_true")
    p.add_argument("--render",action="store_true")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    verify()
    if a.render and a.out is None:p.error("--render cần --out.")
    if a.out is not None:
        work=a.out.resolve()
        if work.exists() or HERE in work.parents:p.error("--out phải là đường dẫn mới, ngoài archive.")
        work.mkdir(parents=True)
        if a.verify_mix:verify_mix(work)
        if a.render:render(work)
    elif a.verify_mix:
        with tempfile.TemporaryDirectory(prefix="vien-dat-v16-") as folder:verify_mix(Path(folder))


if __name__ == "__main__":main()
