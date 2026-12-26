import argparse
import io
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


def decode_frame(ffmpeg, video, time):
    args = [
        ffmpeg, "-hide_banner", "-v", "error", "-nostdin", "-ss", str(time),
        "-i", str(video), "-an", "-frames:v", "1", "-f", "image2pipe",
        "-c:v", "png", "pipe:1",
    ]
    png = subprocess.run(args, check=True, stdout=subprocess.PIPE).stdout
    if not png:
        raise ValueError(f"No frame at {time:g} s in {video}")
    with Image.open(io.BytesIO(png)) as frame:
        frame = frame.convert("RGB")
        if abs(frame.width / frame.height - 9 / 16) > .005:
            raise ValueError(f"Use the 9:16 master. Found {frame.width} × {frame.height}.")
        return ImageOps.fit(frame, (540, 960), Image.Resampling.LANCZOS)


def preview_frame(frame, *, top, bottom, right, controls_top):
    """Shade a reference UI footprint to check essential pixels."""
    height=frame.height
    width=frame.width
    shade=(15,13,25,144)
    layer=Image.new("RGBA",frame.size)
    draw=ImageDraw.Draw(layer)
    draw.rectangle((0,0,width,top-1),fill=shade)
    draw.rectangle((0,bottom,width,height),fill=shade)
    draw.rectangle((right,controls_top,width,bottom-1),fill=shade)
    draw.rectangle((67,212,412,574),outline=(117,236,202,210),width=2)
    return Image.alpha_composite(frame.convert("RGBA"),layer).convert("RGB")


def reels_preview(frame):
    # 14% head and 35% foot refer to the Meta Reels guide. Right rail is a
    # conservative estimate for buttons, not an exact UI reconstruction.
    return preview_frame(frame,top=134,bottom=624,right=441,controls_top=306)


def tiktok_preview(frame):
    # Deliberately reserve extra space for the page name and a longer caption.
    return preview_frame(frame,top=171,bottom=580,right=423,controls_top=306)


def build_proof(ffmpeg, video, times, font_path):
    frames = [decode_frame(ffmpeg, video, time) for time in times]
    if font_path:
        font = ImageFont.truetype(font_path, 16)
    else:
        font = ImageFont.load_default(size=15)
    width = 205
    margin = 12
    label_height = 28
    rows = [
        ("9:16 · video gốc", lambda im: im),
        ("4:5 · cắt giữa", lambda im: im.crop((0, 142, 540, 817))),
        ("1:1 · cắt giữa", lambda im: im.crop((0, 210, 540, 750))),
        ("Cắt 5% mỗi mép", lambda im: im.crop((27, 48, 513, 912))),
        ("Reels · vùng che tham chiếu", reels_preview),
        ("TikTok · mô phỏng caption dài", tiktok_preview),
    ]
    tiles = [
        [ImageOps.contain(operation(frame), (width, 520), Image.Resampling.LANCZOS)
         for frame in frames]
        for _, operation in rows
    ]
    proof = Image.new(
        "RGB",
        ((width + margin) * len(times) + margin,
         sum(row[0].height for row in tiles) + (len(rows) + 1) * label_height + margin),
        "#171522",
    )
    draw = ImageDraw.Draw(proof)
    for i, time in enumerate(times):
        draw.text((margin + i * (width + margin), 7), f"{time:.2f} s", font=font, fill="#b1ead9")
    y = label_height
    for (label, _), row in zip(rows, tiles):
        draw.text((margin, y + 4), label, font=font, fill="#fff1df")
        for i, tile in enumerate(row):
            proof.paste(tile, (margin + i * (width + margin), y + label_height))
        y += label_height + row[0].height
    return proof


def main():
    parser = argparse.ArgumentParser(description="Create a vertical social video crop proof.")
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("times", type=float, nargs="+", help="Sample timestamps in seconds")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--font")
    args = parser.parse_args()
    proof = build_proof(args.ffmpeg, args.video, args.times, args.font)
    proof.save(args.output, quality=94)


if __name__ == "__main__":
    main()

