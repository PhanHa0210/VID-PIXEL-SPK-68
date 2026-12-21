"""Dựng mặt nạ chữ Việt 8-bit bằng Pillow và NumPy."""

import argparse
from functools import lru_cache, partial
import json
from hashlib import sha256
import math
from pathlib import Path
import sys
import unicodedata

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont, ImageOps


DEFAULT_FONT = Path(__file__).resolve().parents[1] / "assets" / "Nunito.ttf"
V05_STYLE_PATH = DEFAULT_FONT.with_name("thai-ngoai-tu-cung-style-v05.json")
VONG_TRANH_THAI_STYLE_PATH = DEFAULT_FONT.with_name("vong-tranh-thai-style.json")
DEFAULT_INK = "#fff3e2"
OUTLINE = (31, 21, 40)
LABEL_STYLES = {
    "white-black": ("#ffffff", "#000000"),
    "yellow-black": ("#ffdc70", "#000000"),
    "black-white": ("#000000", "#ffffff"),
}
LABEL_ROLES = {
    "title": ("white-black", 88),
    "critical": ("yellow-black", 80),
    "label": ("black-white", 66),
    "minor": ("yellow-black", 56),
}
TONES = frozenset("\u0300\u0301\u0303\u0309\u0323")
SAMPLES = 6


@lru_cache(maxsize=32)
def _font(path, size, weight):
    font = ImageFont.truetype(str(path), size)
    try:
        axes = font.get_variation_axes()
    except OSError:
        return font
    coordinates = [
        min(axis["maximum"], max(axis["minimum"], weight))
        if axis["name"] in (b"Weight", "Weight") else axis["default"]
        for axis in axes
    ]
    font.set_variation_by_axes(coordinates)
    return font


def nunito_weight_for_size(size):
    """Choose a Nunito weight for the fitted font size on a 1080px-wide master."""
    return int(round(np.interp(size, (42, 54, 66, 84, 102), (540, 585, 635, 715, 770))))


def nunito_outline_for_size(size):
    """Choose an outline radius in output pixels for a 1080px-wide master."""
    return 4 if size >= 72 else 3


def _components(ink):
    remaining = ink.copy()
    height, width = remaining.shape
    groups = []
    for start_y, start_x in zip(*np.nonzero(remaining)):
        if not remaining[start_y, start_x]:
            continue
        remaining[start_y, start_x] = False
        group = [(start_y, start_x)]
        for y, x in group:
            for next_y, next_x in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= next_y < height and 0 <= next_x < width and remaining[next_y, next_x]:
                    remaining[next_y, next_x] = False
                    group.append((next_y, next_x))
        if len(group) > 2:
            groups.append(np.asarray(group))
    return sorted(groups, key=len, reverse=True)


def _crop_mask(mask, origin):
    image = Image.fromarray(mask.astype("uint8") * 255)
    bounds = image.getbbox()
    if bounds is None:
        return image, origin
    x, y = origin
    return image.crop(bounds), (x + bounds[0], y + bounds[1])


def _rasterize_component(samples, shape, threshold):
    coverage = np.zeros(shape, dtype=np.int16)
    np.add.at(coverage, (samples[:, 0] // SAMPLES, samples[:, 1] // SAMPLES), 1)
    cell = coverage >= threshold
    if not cell.any():
        cell.flat[coverage.argmax()] = True
    return cell


@lru_cache(maxsize=480)
def _glyph(character, pixels, path, weight):
    font = _font(path, pixels, weight)
    sample_font = _font(path, pixels * SAMPLES, weight)
    a, b, c, d = sample_font.getbbox(character, anchor="ls")
    left, top = min(0, a) // SAMPLES - 3, b // SAMPLES - 5
    right, bottom = math.ceil(c / SAMPLES) + 3, math.ceil(d / SAMPLES) + 5
    width, height = right - left, bottom - top
    origin = (left, top)

    original = Image.new("L", (width, height))
    ImageDraw.Draw(original).text((-left, -top), character, font=font, anchor="ls", fill=255)
    standard = np.asarray(original) >= 112
    decomposed = unicodedata.normalize("NFD", character)
    marked = not TONES.isdisjoint(decomposed)
    if not marked and pixels > 14:
        return _crop_mask(standard, origin)

    detail = Image.new("L", (width * SAMPLES, height * SAMPLES))
    baseline = -top * SAMPLES
    ImageDraw.Draw(detail).text(
        (-left * SAMPLES, baseline), character, font=sample_font, anchor="ls", fill=255
    )
    if pixels <= 14:
        # Give small marks more vertical room without changing the word width or baseline.
        stretch = 1.17
        detail = detail.transform(
            detail.size, Image.Transform.AFFINE,
            (1, 0, 0, 0, 1 / stretch, baseline * (1 - 1 / stretch)),
            resample=Image.Resampling.BILINEAR,
        )
        standard = np.asarray(detail.resize((width, height), Image.Resampling.BOX)) >= 112
    if not marked:
        return _crop_mask(standard, origin)

    groups = _components(np.asarray(detail) >= 128)
    if len(groups) < 2:
        return _crop_mask(standard, origin)
    core, *marks = groups
    core_top, core_bottom = core[:, 0].min(), core[:, 0].max()
    above, below = [], []
    for mark in marks:
        if mark[:, 0].max() < core_top:
            above.append(mark)
        elif mark[:, 0].min() > core_bottom:
            below.append(mark)
        else:
            # Horns on ơ and ư belong to the glyph and stay at their original position.
            core = np.concatenate((core, mark))
    if not (above or below):
        return _crop_mask(standard, origin)

    body = _rasterize_component(core, standard.shape, 16)
    ordered_marks = (
        (sorted(above, key=lambda group: group[:, 0].max(), reverse=True), -1),
        (sorted(below, key=lambda group: group[:, 0].min()), 1),
    )
    for marks, direction in ordered_marks:
        for mark in marks:
            accent = _rasterize_component(mark, body.shape, 10)
            if direction > 0 and "\u0323" in decomposed:
                # Two one-pixel outlines still leave an empty row around dấu nặng.
                accent_rows = np.flatnonzero(accent.any(axis=1))
                last_body_row = np.flatnonzero(body.any(axis=1))[-1]
                shift = max(0, last_body_row + 4 - accent_rows[0])
                if shift:
                    extra = max(0, accent_rows[-1] + shift + 1 - body.shape[0])
                    if extra:
                        body = np.pad(body, ((0, extra), (0, 0)))
                        accent = np.pad(accent, ((0, extra), (0, 0)))
                    accent = np.roll(accent, shift, axis=0)
                body |= accent
                continue
            body_image = Image.fromarray(body.astype("uint8") * 255)
            halo = np.asarray(body_image.filter(ImageFilter.MaxFilter(3))) > 0
            for _ in range(2):
                if not np.any(accent & halo):
                    break
                edge = 0 if direction < 0 else -1
                if np.any(accent[edge]):
                    break
                accent = np.roll(accent, direction, axis=0)
            body |= accent
    return _crop_mask(body, origin)


def _compose(combined, pieces, grid, offset):
    return _compose_with_outline(combined, pieces, grid, offset, outline=OUTLINE)


def _compose_with_outline(combined, pieces, grid, offset, *, outline, outline_pixels=None):
    scale = grid if outline_pixels is not None else 1
    radius = outline_pixels if outline_pixels is not None else 1
    size = (combined.width * scale, combined.height * scale)
    ink = combined.resize(size, Image.Resampling.NEAREST) if scale != 1 else combined
    margin = max(0, radius + scale - 3 * scale)
    if margin:
        ink = ImageOps.expand(ink, border=margin)
    edge = ink.filter(ImageFilter.MaxFilter(radius*2+1))
    drop = Image.new("L", ink.size)
    drop.paste(edge, (scale, scale))
    art = Image.new("RGBA", ink.size)
    art.paste((*outline, 123), (0, 0, *ink.size), drop)
    art.paste((*outline, 248), (0, 0, *ink.size), edge)
    for mask, x, y, color in pieces:
        rgb = ImageColor.getcolor(color, "RGB")
        if scale != 1:
            mask = mask.resize((mask.width * scale, mask.height * scale), Image.Resampling.NEAREST)
        x, y = x*scale+margin, y*scale+margin
        art.paste((*rgb, 255), (x, y, x + mask.width, y + mask.height), mask)
    left, top = offset
    if scale != grid:
        art = art.resize((art.width * grid, art.height * grid), Image.Resampling.NEAREST)
    return art, (left*grid-margin, top*grid-margin)


def _plain_line(spans, line, font, grid, compose):
    a, b, c, d = font.getbbox(line, anchor="ls")
    left, top = min(a, 0) - 3, b - 3
    size = (c + 3 - left, d + 3 - top)
    origin = (-left, -top)
    combined = Image.new("L", size)
    ImageDraw.Draw(combined).text(origin, line, font=font, anchor="ls", fill=255)
    combined = combined.point(lambda shade: 255 if shade >= 112 else 0)
    pieces = []
    prefix = ""
    for text, color in spans:
        mask = Image.new("L", size)
        start = origin[0] + round(font.getlength(prefix))
        ImageDraw.Draw(mask).text((start, origin[1]), text, font=font, anchor="ls", fill=255)
        pieces.append((mask.point(lambda shade: 255 if shade >= 112 else 0), 0, 0, color))
        prefix += text
    return compose(combined, pieces, grid, (left, top))


@lru_cache(maxsize=16)
def _font_cmap(path, mtime_ns):
    with TTFont(path, lazy=True) as font:
        return frozenset(k for k,v in font.getBestCmap().items() if v not in (".notdef", None))


def validate_glyphs(text, font_path=DEFAULT_FONT):
    """Khóa glyph thật trước khi Pillow vẽ, không in ô vuông thay dấu."""
    p=Path(font_path).resolve()
    text=unicodedata.normalize("NFC",text)
    cmap=_font_cmap(p,p.stat().st_mtime_ns)
    missing=sorted({f"U+{ord(c):04X} {c}" for c in text if not c.isspace() and ord(c) not in cmap})
    if missing:
        raise ValueError(f"Font thiếu glyph: {', '.join(missing)}")
    return text


@lru_cache(maxsize=16)
def _font_digest(path, mtime_ns):
    return sha256(Path(path).read_bytes()).digest()


def _require_nunito(font_path):
    p=Path(font_path).resolve()
    ref=DEFAULT_FONT.resolve()
    if _font_digest(p,p.stat().st_mtime_ns)!=_font_digest(ref,ref.stat().st_mtime_ns):
        raise ValueError("Preset VID-PX yêu cầu đúng tệp Nunito.ttf của repo.")


def render_stamp(spans, *, size=88, grid=4, max_width=None, font_path=DEFAULT_FONT, weight=830,
                 outline=None, outline_pixels=None):
    """Return a transparent RGBA image and its (left, top) baseline offset.

    Pass one line as (text, hex color) pairs, e.g.
    (("Dưỡng chất", "#ffda8f"), (" để lớn lên", "#fff3e2")).
    Size, grid and max_width are measured in the output image's pixels.
    max_width limits the advance, with additional room for the outline.
    A callable weight receives the candidate font size in output pixels.
    An explicit hex outline overrides the renderer's default.
    An explicit outline_pixels radius is measured on the output image.
    A callable outline_pixels receives the fitted font size in output pixels.
    """
    if grid < 1 or size < grid or (max_width is not None and max_width < 1):
        raise ValueError("Cỡ chữ, lưới và chiều rộng phải là số dương hợp lệ.")
    spans = tuple((unicodedata.normalize("NFC", text), color) for text, color in spans if text)
    line = "".join(text for text, _ in spans)
    if not line.strip() or "\n" in line or "\r" in line:
        raise ValueError("Mỗi lần gọi chỉ nhận một dòng chữ.")
    path = Path(font_path).resolve()
    validate_glyphs(line, path)
    pixels = size // grid
    while True:
        fitted_weight = weight(pixels * grid) if callable(weight) else weight
        font = _font(path, pixels, fitted_weight)
        if max_width is None or font.getlength(line) * grid <= max_width:
            break
        if pixels == 1:
            raise ValueError("Dòng chữ không vừa chiều rộng đã chọn.")
        pixels -= 1

    radius = outline_pixels(pixels * grid) if callable(outline_pixels) else outline_pixels
    if radius is not None and (not isinstance(radius, int) or radius < 1):
        raise ValueError("Độ dày viền phải là số nguyên dương.")
    compose = _compose if outline is None and radius is None else partial(
        _compose_with_outline, outline=OUTLINE if outline is None else ImageColor.getrgb(outline),
        outline_pixels=radius,
    )
    if TONES.isdisjoint(unicodedata.normalize("NFD", line)):
        return _plain_line(spans, line, font, grid, compose)

    a, top, right, bottom = font.getbbox(line, anchor="ls")
    left = min(a, 0)
    pieces = []
    prefix = ""
    for text, color in spans:
        advance = round(font.getlength(prefix))
        for i, character in enumerate(text):
            if character.isspace():
                continue
            mask, (dx, dy) = _glyph(character, pixels, path, fitted_weight)
            x = advance + round(font.getlength(text[:i + 1]) - font.getlength(character)) + dx
            left, right = min(left, x), max(right, x + mask.width)
            top, bottom = min(top, dy), max(bottom, dy + mask.height)
            pieces.append((mask, x, dy, color))
        prefix += text
    left, top = left - 3, top - 3
    size = (right + 3 - left, bottom + 3 - top)
    aligned = [(mask, x - left, y - top, color) for mask, x, y, color in pieces]
    combined = Image.new("L", size)
    for mask, x, y, _ in aligned:
        combined.paste(255, (x, y, x + mask.width, y + mask.height), mask)
    return compose(combined, aligned, grid, (left, top))


def render_label(text, *, style=None, plate=False, role=None, size=None, grid=4, max_width=None,
                 font_path=DEFAULT_FONT, weight=700, outline_pixels=None):
    """Render a Vietnamese label with a role-based style and an optional rounded plate."""
    if role is None:
        preferred_style, preferred_size = "white-black", 88
    else:
        preferred_style, preferred_size = LABEL_ROLES[role]
        if plate and role in {"label", "minor"}:
            raise ValueError("Nhãn chú thích dùng chữ và viền mảnh. Thẻ nền dành cho tựa hoặc câu cần nhấn.")
    style = style or preferred_style
    size = preferred_size if size is None else size
    fill, outline = LABEL_STYLES[style]
    image, offset = render_stamp(((text, fill),), size=size, grid=grid, max_width=max_width,
                                 font_path=font_path, weight=weight, outline=outline, outline_pixels=outline_pixels)
    if not plate:
        return image, offset
    left, top, right, bottom = image.getbbox()
    content = image.crop((left, top, right, bottom))
    pad_x, pad_y = 2 * grid, grid
    width, height = content.width + 2 * pad_x, content.height + 2 * pad_y
    native = Image.new("RGBA", (math.ceil(width / grid), math.ceil(height / grid)))
    ImageDraw.Draw(native).rounded_rectangle(
        (0, 0, native.width - 1, native.height - 1), radius=2, fill=outline
    )
    art = native.resize((native.width * grid, native.height * grid), Image.Resampling.NEAREST)
    art.alpha_composite(content, (pad_x, pad_y))
    return art, (offset[0] + left - pad_x, offset[1] + top - pad_y)


def draw_label_leader(draw, points, *, grid=1):
    """Draw a thin white callout line with a one-cell black outline."""
    vertices = [(round(x), round(y)) for x, y in points]
    draw.line(vertices, fill="#000000", width=3 * grid)
    draw.line(vertices, fill="#ffffff", width=grid)


@lru_cache(maxsize=1)
def load_v05_style():
    """Load the native canvas, palette and typography from the V05 reference."""
    return json.loads(V05_STYLE_PATH.read_text(encoding="utf-8"))


def v05_weight_for_size(size):
    """Choose a Nunito weight for the fitted size on the V05 native grid."""
    return int(round(np.interp(size, (9, 13, 18, 24), (540, 595, 640, 680))))


def render_v05_label(text, *, role="label", size=None, max_width=None, style=None, plate=None, font_path=None):
    """Return a label fitted to its full visible width on the 216 × 384 canvas."""
    typography = load_v05_style()["typography"]
    settings = typography["roles"][role]
    width = settings["width"] if max_width is None else max_width
    pixels = settings["size"] if size is None else size
    color_style = settings["style"] if style is None else style
    has_plate = settings["plate"] if plate is None else plate
    font_path = font_path if font_path is not None else DEFAULT_FONT.with_name(typography["font"])
    while pixels >= 1:
        image, (x, y) = render_label(
            text, role=role, style=color_style, plate=has_plate, size=pixels,
            grid=typography["grid"], max_width=width, font_path=font_path, weight=v05_weight_for_size,
        )
        box = image.getbbox()
        if box and box[2]-box[0] <= width:
            return image.crop(box), (x+box[0], y+box[1])
        pixels -= 1
    raise ValueError("Dòng chữ không vừa chiều rộng đã chọn.")


@lru_cache(maxsize=1)
def load_vong_tranh_thai_style():
    """Load the project reference for artwork, master typography and audio."""
    return json.loads(VONG_TRANH_THAI_STYLE_PATH.read_text(encoding="utf-8"))


def render_vong_tranh_thai_label(text, *, role="label", size=None, max_width=None,
                                  style=None, plate=None, font_path=DEFAULT_FONT):
    """Return a tightly cropped PNG stamp on the 1080-wide master pixel grid."""
    _require_nunito(font_path)
    typography = load_vong_tranh_thai_style()["typography"]
    settings = typography["roles"][role]
    size = settings["size"] if size is None else size
    width = settings["width"] if max_width is None else max_width
    has_plate = settings["plate"] if plate is None else plate
    if has_plate and role not in {"title", "critical"}:
        raise ValueError("Thẻ nền dành cho tựa hoặc câu cần nhấn.")
    backing = typography["plate"]
    pad_x, pad_y = backing["padding"] if has_plate else (0, 0)
    ink, _ = render_label(text, style=style or settings["style"], size=size,
                          grid=typography["grid"], max_width=width-2*pad_x-12,
                          font_path=font_path, weight=nunito_weight_for_size,
                          outline_pixels=nunito_outline_for_size)
    ink = ink.crop(ink.getbbox())
    if has_plate:
        image = Image.new("RGBA", (ink.width+2*pad_x, ink.height+2*pad_y))
        ImageDraw.Draw(image).rounded_rectangle(
            (0, 0, image.width-1, image.height-1), radius=backing["radius"], fill=backing["fill"]
        )
        image.alpha_composite(ink, (pad_x, pad_y))
        ink = image
    if ink.width > width:
        raise ValueError("Dòng chữ không vừa chiều rộng đã chọn.")
    return ink, (0, 0)


def main():
    parser = argparse.ArgumentParser(
        description="Xuất ảnh PNG chữ Việt 8-bit. Cần Pillow và NumPy.",
        epilog='Ví dụ: python scripts/chu_pixel.py thu-chu.png "Dưỡng chất để lớn lên" '
               '--grid 4 --size 88 --max-width 630 --background "#18131d"',
    )
    parser.add_argument("output", type=Path, help="Đường dẫn PNG đầu ra")
    parser.add_argument("lines", nargs="+", help="Các dòng chữ, mỗi dòng đặt trong dấu ngoặc kép")
    parser.add_argument("--font", type=Path, default=DEFAULT_FONT, help="Tệp font, mặc định là Nunito của skill")
    parser.add_argument("--size", type=int, help="Cỡ chữ danh nghĩa trên ảnh, mặc định theo vai trò hoặc 88 px")
    parser.add_argument("--grid", type=int, help="Cạnh ô pixel trên ảnh, mặc định 4 px hoặc 2 px với --mobile-style")
    parser.add_argument("--max-width", type=int, help="Chiều ngang mỗi dòng, gồm viền và thẻ khi dùng mẫu")
    parser.add_argument("--color", default=DEFAULT_INK, help="Màu chữ dạng #RRGGBB")
    parser.add_argument("--style", choices=LABEL_STYLES, help="Cặp màu chữ và viền của dự án")
    parser.add_argument("--role", choices=(*LABEL_ROLES, "question", "context"),
                        help="Vai trò của chữ. question và context dùng với mẫu vòng tránh thai")
    parser.add_argument("--plate", action="store_true", help="Thêm nền bo góc nhẹ riêng cho mỗi dòng")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--mobile-style", action="store_true",
                      help="Dùng lưới mịn, độ đậm và viền thích ứng cho bản video rộng 1080 px")
    mode.add_argument("--v05-style", action="store_true",
                      help="Dựng Nunito cho lưới gốc 216 × 384 theo mẫu Thai ngoài tử cung V05")
    mode.add_argument("--vong-tranh-thai-style", action="store_true",
                      help="Dựng nhãn và tựa cho master 1080 px theo mẫu Vòng tránh thai")
    parser.add_argument("--background", help="Màu nền dạng #RRGGBB, mặc định trong suốt")
    args = parser.parse_args()
    try:
        if args.vong_tranh_thai_style:
            default_grid = load_vong_tranh_thai_style()["typography"]["grid"]
        elif args.v05_style:
            default_grid = load_v05_style()["typography"]["grid"]
        else:
            default_grid = 2 if args.mobile_style else 4
        grid = args.grid if args.grid is not None else default_grid
        geometry = dict(size=args.size, grid=grid, max_width=args.max_width, font_path=args.font)
        if args.mobile_style:
            geometry.update(weight=nunito_weight_for_size, outline_pixels=nunito_outline_for_size)
        if args.role in {"question", "context"} and not args.vong_tranh_thai_style:
            raise ValueError("Vai trò question và context dùng với --vong-tranh-thai-style.")
        if args.vong_tranh_thai_style:
            if grid != default_grid:
                raise ValueError("Mẫu vòng tránh thai dùng lưới chữ 2 px ở master.")
            stamps = [
                render_vong_tranh_thai_label(line, role=args.role or "title", style=args.style,
                                             plate=True if args.plate else None, size=args.size,
                                             max_width=args.max_width, font_path=args.font)
                for line in args.lines
            ]
        elif args.v05_style:
            if grid != default_grid:
                raise ValueError("Mẫu V05 dùng lưới chữ một ô trên khung gốc 216 × 384.")
            stamps = [
                render_v05_label(line, role=args.role or "title", style=args.style, plate=True if args.plate else None,
                                 size=args.size, max_width=args.max_width, font_path=args.font)
                for line in args.lines
            ]
        elif args.style or args.plate or args.role:
            stamps = [render_label(line, style=args.style, plate=args.plate, role=args.role,
                                   **geometry) for line in args.lines]
        else:
            if args.size is None:
                geometry["size"] = 88
            stamps = [render_stamp(((line, args.color),), **geometry) for line in args.lines]
        padding = grid * 3
        left = min(offset[0] for _, offset in stamps)
        right = max(offset[0] + image.width for image, offset in stamps)
        height = padding + sum(image.height + padding for image, _ in stamps)
        background = args.background or (0, 0, 0, 0)
        proof = Image.new("RGBA", (right - left + 2 * padding, height), background)
        y = padding
        for image, (x, _) in stamps:
            proof.alpha_composite(image, (padding + x - left, y))
            y += image.height + padding
        proof.save(args.output, format="PNG")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    # Windows can use a legacy encoding when redirecting the help text to a pipe.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    main()
