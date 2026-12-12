"""Create sequential contact sheets from exact source-frame indices."""
import argparse
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont

TILE = (108, 192)
COLUMNS = 8
PER_PAGE = 56
LABEL = 23
FONT = Path(__file__).resolve().parents[1] / 'assets' / 'Nunito.ttf'
PTS = re.compile(rb'pts_time:([-\d.e+]+)')

def positive(raw):
    value = int(raw)
    if value < 1:
        raise argparse.ArgumentTypeError('Expected a positive integer.')
    return value

def interval(raw):
    try:
        a, b = (int(s) for s in raw.split(':'))
    except ValueError as exc:
        raise argparse.ArgumentTypeError('Use START:END, e.g. 73:124.') from exc
    if a < 0 or b < a:
        raise argparse.ArgumentTypeError('Expected 0 <= START <= END.')
    return a, b

def frames(ffmpeg, video, start, end, step):
    width, height = TILE
    rule = f"between(n,{start},{end})*not(mod(n-{start},{step}))"
    filters = (f"select='{rule}',scale={width}:{height}:force_original_aspect_ratio=decrease:"
               f"flags=area,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x161923,showinfo")
    command = [ffmpeg, '-nostdin', '-hide_banner', '-v', 'info', '-i', str(video),
               '-map', '0:v:0', '-an', '-vf', filters, '-fps_mode', 'passthrough',
               '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    p = subprocess.run(command, check=True, capture_output=True)
    labels = PTS.findall(p.stderr)
    count = len(range(start, end + 1, step))
    size = width * height * 3
    if len(p.stdout) != count * size or len(labels) != count:
        got = len(p.stdout) // size
        raise ValueError(f'Wanted {count} frames from {start}:{end}, decoded {got}. Check video length.')
    for index, (position, timestamp) in enumerate(zip(range(start, end + 1, step), labels)):
        offset = index * size
        im = Image.frombytes('RGB', TILE, p.stdout[offset:offset + size])
        yield position, float(timestamp), im

def sheet(items, path):
    width, height = TILE
    rows = (len(items) + COLUMNS - 1) // COLUMNS
    background = Image.new('RGB', (COLUMNS * (width + 5), rows * (height + LABEL)), '#141820')
    font = ImageFont.truetype(str(FONT), 13)
    draw = ImageDraw.Draw(background)
    for i, (index, timestamp, im) in enumerate(items):
        x, y = i % COLUMNS * (width + 5), i // COLUMNS * (height + LABEL)
        background.paste(im, (x, y))
        draw.text((x + 4, y + height + 3), f'f{index:04} {timestamp:.3f}s', fill='#fff2df', font=font)
    background.save(path, quality=94)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path)
    parser.add_argument('output', type=Path, help='Use a .jpg or .png destination.')
    parser.add_argument('--range', dest='ranges', action='append', required=True, type=interval)
    parser.add_argument('--step', type=positive, default=1)
    parser.add_argument('--ffmpeg', default='ffmpeg')
    args = parser.parse_args()
    if args.output.suffix.lower() not in {'.jpg', '.jpeg', '.png'}:
        parser.error('Output needs a .jpg or .png suffix.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pages = 0
    pending = []
    total = sum(len(range(a, b + 1, args.step)) for a,b in args.ranges)
    try:
        for start, end in args.ranges:
            for item in frames(args.ffmpeg, args.video, start, end, args.step):
                pending.append(item)
                if len(pending) == PER_PAGE:
                    pages += 1
                    target = args.output if total <= PER_PAGE else args.output.with_stem(f'{args.output.stem}-{pages:02d}')
                    sheet(pending, target)
                    pending.clear()
        if pending:
            pages += 1
            target = args.output if total <= PER_PAGE else args.output.with_stem(f'{args.output.stem}-{pages:02d}')
            sheet(pending, target)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            parser.exit(1, exc.stderr.decode('utf-8', 'replace').splitlines()[-1] + '\n')
        parser.exit(1, f'{exc}\n')
    print(f'{total} frames, {pages} page(s).')

if __name__ == '__main__':
    main()
