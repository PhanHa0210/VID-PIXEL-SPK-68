"""Kiểm tra hoặc khôi phục dự án V13 trong thư mục mới, không ghi lên bản lưu."""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = json.loads((ROOT / 'reference.json').read_text(encoding='utf-8'))
TIMELINE = json.loads((ROOT / 'timeline.json').read_text(encoding='utf-8'))

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify(condition, message):
    if not condition:
        raise RuntimeError(message)

def prepare(folder):
    work = folder / 'rut-ra-ngoai-v13'
    work.mkdir(parents=True)
    shutil.copytree(ROOT/'deps', folder/'source'/'tao-video-pixel-art-y-khoa')
    for filename in ('render.py', 'timeline.json', 'bgm-config.json', 'text-bounds.json'):
        shutil.copyfile(ROOT/filename, work/filename)
    bgm = work / 'bgm'
    bgm.mkdir()
    for name, checksum in REPORT['pcm_s16le_stereo_44100'].items():
        pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i',
            str(ROOT/'bgm'/Path(name).with_suffix('.flac')), '-f', 's16le', '-'])
        verify(sha(pcm) == checksum, f'PCM khác nguồn: {name}')
        import wave
        with wave.open(str(bgm/name), 'wb') as w:
            w.setparams((2, 2, 44100, 0, 'NONE', 'not compressed'))
            w.writeframes(pcm)
    for midi in (ROOT/'bgm').glob('*.mid'):
        shutil.copyfile(midi, bgm/midi.name)
    # Giữ nguyên cấu hình gốc trong kho; trỏ đường dẫn lịch sử về thư mục mới trong bản làm việc.
    cfg = json.loads((work/'bgm-config.json').read_text(encoding='utf-8'))
    files = cfg['files']
    files['stems'] = {k:'bgm/'+Path(v).name for k,v in files['stems'].items()}
    for k in ('mix','midi'):
        files[k]='bgm/'+Path(files[k]).name
    (work/'bgm-config.json').write_text(json.dumps(cfg, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for f in [files['mix'],files['midi'],*files['stems'].values()]:
        verify((work/f).is_file(), f'Thiếu đầu vào: {f}')
    return work

def check_saved():
    manifest = json.loads((ROOT / 'SHA256.json').read_text(encoding='utf-8'))
    for name,checksum in manifest.items():
        verify(sha((ROOT/name).read_bytes())==checksum, f'Khác bản lưu: {name}')
    frames = TIMELINE['frames']
    verify(frames == REPORT['frames'] and TIMELINE['fps'] == 30, 'Số khung hoặc fps lệch')
    last = 0
    for shot in TIMELINE['shots']:
        verify(last == shot['in'] < shot['out'], 'Mốc cảnh không liên tục')
        last = shot['out']
    verify(last == frames, 'Thiếu cảnh cuối')
    for cue in TIMELINE['events']:
        verify(0<=cue['frame']<frames and cue['sample']==cue['frame']*1600, f'Lệch âm: {cue}')
    print(f"OK: {len(manifest)} tệp; {frames} khung, {len(TIMELINE['shots'])} đoạn, {len(TIMELINE['events'])} mốc âm.")

def inspect(work):
    # Chạy trực tiếp bằng thư mục mẫu vừa khôi phục, không dựa vào đường dẫn của máy dựng.
    import importlib.util
    cwd = Path.cwd()
    try:
        os.chdir(work)
        spec=importlib.util.spec_from_file_location('v13',work/'render.py')
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for key,v in REPORT['rgb24_samples'].items():
            im=module.frame(int(key))
            verify(im.size==(1080,1920) and sha(im.tobytes())==v, 'Lệch RGB ở khung '+key)
        module.audio()
        verify(sha(Path('mix.wav').read_bytes())==REPORT['mix_wav_sha256'], 'Bản phối khác nguồn')
        verify(Path('timeline.json').read_bytes()==(ROOT/'timeline.json').read_bytes(), 'Timeline khác nguồn')
    finally:
        os.chdir(cwd)
    print(f"OK: 5 bản PCM, {len(REPORT['rgb24_samples'])} mẫu RGB, toàn bộ mix.wav và timeline giống nguồn.")

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, help='Thư mục mới để khôi phục mã và các lớp nhạc')
    cli.add_argument('--render', action='store_true', help='Xuất MP4 trong bản làm việc vừa tạo')
    args=cli.parse_args()
    check_saved()
    if args.out is None:
        if args.render:
            cli.error('Phải chỉ định --out khi dùng --render.')
        with tempfile.TemporaryDirectory(prefix='vid-v13-') as tmp:
            inspect(prepare(Path(tmp)))
        return
    dest=args.out.resolve()
    if dest.exists() or ROOT in dest.parents:
        cli.error('Chọn đường dẫn chưa tồn tại ở ngoài thư mục mẫu.')
    work=prepare(dest)
    print('Dự án đã khôi phục:', work)
    if args.render:
        subprocess.run([sys.executable, '-B', 'render.py','video','audio'], cwd=work, check=True)
        print('MP4:', work / REPORT['export']['file'])

if __name__ == '__main__':
    main()
