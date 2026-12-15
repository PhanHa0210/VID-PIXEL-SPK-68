"""Check or rebuild the approved Nấm âm đạo V15 without changing this archive."""
from __future__ import annotations
import argparse
import hashlib
import importlib
import json
import os
import runpy
import subprocess as sp
import sys
import tempfile
import types
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[2]
BGM_ARCHIVE = HERE.parent/'rut-ra-ngoai-v13'
REF = json.loads((HERE/'reference.json').read_text(encoding='utf-8'))
MASTER = HERE/REF['master']
PATH_LINE = "R=Path('../source/tao-video-pixel-art-y-khoa/assets')"

def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def original_renderer():
    # Only adapt the historical working-directory literal in memory. render.py
    # stays byte-identical to the approved source.
    source = (HERE/'render.py').read_text(encoding='utf-8')
    check(source.count(PATH_LINE) == 1, 'Không tìm được đường dẫn chuẩn trong mã gốc.')
    source = source.replace(PATH_LINE, f'R=Path({str(SKILL/"assets")!r})')
    m = types.ModuleType('render')
    m.__file__ = str(HERE/'render.py')
    sys.modules['render'] = m
    exec(compile(source, m.__file__, 'exec'), m.__dict__)
    return m

def verify():
    manifest=json.loads((HERE/'SHA256.json').read_text(encoding='utf-8'))
    for path,value in manifest.items():
        check(sha((HERE/path).read_bytes())==value, 'Tệp lệch SHA256: '+path)
    timeline=json.loads((HERE/'timeline.json').read_text(encoding='utf-8'))
    check(timeline['frames']==565 and timeline['fps']==30, 'Sai bản V15.')
    i=0
    for shot in timeline['shots']:
        check(shot['in']==i and shot['out']>i,'Lỗi ranh giới cảnh')
        i=shot['out']
    check(i==565 and all(0<=x['frame']<565 and x['sample']==1600*x['frame'] for x in timeline['events']),
          'Mốc hình/tiếng không liên tục.')
    m=original_renderer()
    for frame,value in REF['rgb24_samples'].items():
        im=m.frame(int(frame))
        check(im.size==(1080,1920) and sha(im.tobytes())==value, f'Mẫu RGB {frame} khác bản duyệt.')
    png=SKILL/REF['bg02_archive_relative_to_skill']
    with m.Image.open(png) as im:
        check(im.convert('RGB').tobytes()==m.BG.convert('RGB').tobytes() and
              sha(im.convert('RGB').tobytes())==REF['bg02_rgb24_sha256'],'BG02 lệch tệp gốc.')
    data=MASTER.read_bytes()
    check(data.index(b'moov')<data.index(b'mdat'),'Không có faststart.')
    aa=sp.check_output(['ffmpeg','-v','error','-i',str(MASTER),'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-'],text=True)
    check(aa.strip().split('=',1)[1]==REF['aac_packet_sha256'],'AAC duyệt bị thay đổi.')
    fp=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
       'stream=codec_name,width,height,nb_frames,pix_fmt,sample_rate,channels','-of','json',str(MASTER)],text=True))
    v,a=fp['streams']
    check((v['codec_name'],v['width'],v['height'],v['nb_frames'],v['pix_fmt'])==('h264',1080,1920,'565','yuv420p')
      and (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2),'Sai định dạng master duyệt.')
    print(f"OK: {len(manifest)} tệp, master/AAC gốc, BG02 gốc, {len(REF['rgb24_samples'])} mẫu RGB, 565 khung.")
    return m

def restore_bgm(folder):
    """Deduplicate through the existing approved withdrawal V13 FLAC archive."""
    folder.mkdir()
    upstream=json.loads((BGM_ARCHIVE/'reference.json').read_text(encoding='utf-8'))['pcm_s16le_stereo_44100']
    for name,checksum in REF['dry_pcm_44100'].items():
        f=BGM_ARCHIVE/'bgm'/Path(name).with_suffix('.flac')
        check(upstream[name]==checksum,'PCM khác bản nhạc V13.')
        raw=sp.check_output(['ffmpeg','-v','error','-i',str(f),'-f','s16le','-'])
        check(sha(raw)==checksum,'PCM FLAC có lỗi: '+name)
        with wave.open(str(folder/name),'wb') as w:
            w.setparams((2,2,44100,0,'NONE','not compressed'))
            w.writeframes(raw)
    print('OK: 4 stem FLAC/PCM gốc từ kho V13, không lưu bản sao.')

def mix_check(work):
    # Historical source produces mix.wav; embedded approved AAC is reused below
    # rather than updating it from a possibly different AAC encoder.
    old_argv=sys.argv[:];cwd=Path.cwd()
    try:
        os.chdir(work)
        sys.argv=[str(HERE/'mix-source-v11.py')]
        (work/'bgm-config.json').write_bytes((HERE/'bgm-config.json').read_bytes())
        runpy.run_path(str(HERE/'mix-source-v11.py'))
        check(sha((work/'mix.wav').read_bytes())==REF['original_mix_wav_sha256'],'Mix WAV khác bản gốc.')
        check((work/'timeline.json').read_bytes()==(HERE/'timeline.json').read_bytes(),'Timeline mix khác bản gốc.')
    finally:
        os.chdir(cwd)
        sys.argv=old_argv
    print('OK: mix.wav và timeline tái tạo khớp byte bản gốc.')

def render(work,m):
    cwd=Path.cwd()
    try:
        os.chdir(work)
        m.video()
        sp.run(['ffmpeg','-v','error','-y','-i','picture.mp4','-i',str(MASTER),'-map','0:v:0','-map','1:a:0',
                '-c','copy','-movflags','+faststart','-video_track_timescale','600','nam-am-dao-v15-render.mp4'],check=True)
    finally:os.chdir(cwd)
    print('MP4 tái dựng:',work/'nam-am-dao-v15-render.mp4')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,help='Thư mục mới ngoài bản lưu.')
    parser.add_argument('--verify-mix',action='store_true',help='Tái tạo các stem và bản phối PCM.')
    parser.add_argument('--render',action='store_true',help='Xuất MP4 bằng mã gốc và AAC duyệt.')
    args=parser.parse_args()
    if args.render and args.out is None:parser.error('--render cần --out.')
    if args.out:
        folder=args.out.resolve()
        if folder.exists() or HERE in folder.parents:parser.error('--out phải là đường dẫn mới ngoài bản lưu.')
        folder.mkdir(parents=True)
    m=verify()
    if args.out:
        restore_bgm(folder/'bgm')
        if args.verify_mix:mix_check(folder)
        if args.render:render(folder,m)
    else:
        with tempfile.TemporaryDirectory(prefix='nam-v15-') as tmp:
            folder=Path(tmp)
            restore_bgm(folder/'bgm')
            if args.verify_mix:mix_check(folder)

if __name__=='__main__':
    main()
