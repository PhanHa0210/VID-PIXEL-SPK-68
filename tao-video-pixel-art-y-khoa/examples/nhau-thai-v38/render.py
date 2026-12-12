import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


PROJECT = Path(__file__).resolve().parent
APPROVED = PROJECT.parents[1] / 'assets' / 'mau-tham-chieu-v38.mp4'
TOTAL_FRAMES = 900
FPS = 30

sys.path.insert(0, str(PROJECT / 'src'))


def picture(index):
    from visuals import frame

    return frame(index)


def choose_encoder(ffmpeg, requested):
    result = subprocess.run([ffmpeg, '-hide_banner', '-encoders'],
                            capture_output=True, text=True, check=True)
    encoders = {line.split()[1] for line in result.stdout.splitlines()
                if line.startswith(' V') and len(line.split()) > 1}
    choices = ('libx264', 'h264_mf') if requested == 'auto' else (requested,)
    for encoder in choices:
        if encoder in encoders:
            return encoder
    raise ValueError('FFmpeg cần có bộ mã hóa ' + ' hoặc '.join(choices))


def encode(output, ffmpeg, encoder, count, audio, use_approved_audio, frame_fn=picture):
    cmd = [ffmpeg, '-hide_banner', '-loglevel', 'warning', '-nostdin', '-y',
           '-f', 'rawvideo', '-pixel_format', 'rgb24', '-video_size', '432x768',
           '-framerate', str(FPS), '-i', 'pipe:0']
    if audio:
        cmd += ['-i', str(audio)]
    cmd += ['-map', '0:v:0']
    if audio:
        cmd += ['-map', '1:a:0']
        cmd += ['-c:a', 'copy'] if use_approved_audio else ['-c:a', 'aac', '-b:a', '256k']

    pixels = 'nv12' if encoder == 'h264_mf' else 'yuv420p'
    cmd += ['-vf', f'scale=1080:1920:flags=neighbor:out_color_matrix=bt709:out_range=tv,format={pixels}',
            '-c:v', encoder, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    if encoder == 'h264_mf':
        cmd += ['-hw_encoding', '0', '-rate_control', 'quality', '-quality', '88', '-b:v', '9M']
    else:
        cmd += ['-crf', '18', '-preset', 'medium']
    cmd += ['-t', f'{count / FPS:.9f}', '-movflags', '+faststart', str(output)]

    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as process:
        try:
            with process.stdin as pipe:
                for index in range(count):
                    pipe.write(frame_fn(index).tobytes())
                    if index and index % 150 == 0:
                        print(f'Đã vẽ {index}/{count} khung', flush=True)
        except BrokenPipeError as exc:
            raise RuntimeError('FFmpeg dừng khi nhận khung hình, kiểm tra thông báo ở trên.') from exc
        if process.wait():
            raise RuntimeError('FFmpeg dừng khi xuất video, kiểm tra thông báo ở trên.')


def main(*, frame_fn=picture, reference=APPROVED, version=38):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
    sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    from PIL import Image

    parser = argparse.ArgumentParser(description=f'Dựng lại mẫu video nhau thai V{version}.')
    parser.add_argument('-o', '--output', type=Path, help='Đường dẫn MP4 hoặc PNG khi dùng --still.')
    parser.add_argument('--ffmpeg', default=os.environ.get('FFMPEG'),
                        help='Đường dẫn FFmpeg. Mặc định dùng biến FFMPEG hoặc PATH.')
    parser.add_argument('--encoder', default='auto', choices=('auto', 'libx264', 'h264_mf'))
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--audio', type=Path, help='Dùng đường âm thanh đầu tiên từ tệp khác.')
    source.add_argument('--no-audio', action='store_true', help='Xuất bản xem thử tắt tiếng.')
    frames = parser.add_mutually_exclusive_group()
    frames.add_argument('--frames', type=int, help='Chỉ xuất N khung đầu để kiểm tra nhanh.')
    frames.add_argument('--still', type=int, help='Xuất một khung PNG, đánh số từ 0.')
    args = parser.parse_args()

    if args.still is not None:
        if not 0 <= args.still < TOTAL_FRAMES:
            parser.error('--still cần nằm trong khoảng 0–899.')
        output = args.output or Path(f'nhau-thai-v{version}-{args.still:03}.png')
        output.parent.mkdir(parents=True, exist_ok=True)
        frame_fn(args.still).resize((1080, 1920), Image.Resampling.NEAREST).save(output)
        print(output.resolve())
        return

    count = args.frames if args.frames is not None else TOTAL_FRAMES
    if not 1 <= count <= TOTAL_FRAMES:
        parser.error('--frames cần nằm trong khoảng 1–900.')
    output = args.output or Path(f'nhau-thai-v{version}-render.mp4')
    audio = None if args.no_audio else args.audio or reference
    if audio and not audio.is_file():
        parser.error(f'Không tìm thấy tệp âm thanh {audio}.')
    if output.resolve() == reference.resolve() or (audio and output.resolve() == audio.resolve()):
        parser.error('Chọn tên đầu ra khác tệp âm thanh và mẫu đã duyệt.')
    ffmpeg = args.ffmpeg or shutil.which('ffmpeg')
    if not ffmpeg:
        parser.error('Dùng --ffmpeg để chỉ đường dẫn đến FFmpeg.')
    try:
        encoder = choose_encoder(ffmpeg, args.encoder)
        output.parent.mkdir(parents=True, exist_ok=True)
        encode(output, ffmpeg, encoder, count, audio, audio == reference, frame_fn)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        parser.exit(1, str(exc) + '\n')
    print(output.resolve())


if __name__ == '__main__':
    main()
