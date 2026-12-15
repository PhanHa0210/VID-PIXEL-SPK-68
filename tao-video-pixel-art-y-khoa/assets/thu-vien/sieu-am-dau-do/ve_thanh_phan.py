"""Vẽ lớp siêu âm đầu dò V7, độc lập với video và thư mục dự án.

Chỉ cần Pillow, NumPy, SciPy. Tất cả tọa độ đều ở lưới gốc; góc tính bằng radian.
Hàm vẽ thay đổi ảnh PIL truyền vào và trả tọa độ neo theo đúng khung hình.
Không vẽ tiêu đề, chữ, nền hoặc khung camera. Không dùng ảnh bệnh nhân.

Ví dụ:
    im = canvas()
    neo = covered_tip(im, (72, 300), angle=.19)
    rim = sleeve(im, neo['tip'], angle=.19, progress=.8)
    nozzle = gel_bottle(im, (110, 258), squeeze=.4)
    at = gel_motion(im, nozzle, neo['gel'], progress=.5)

Dùng reference_layers() để lấy đúng 8 bản PNG chuẩn trong bộ tài sản.
Tái xuất mới: python ve_thanh_phan.py --out THU_MUC_MOI
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
__all__ = ['canvas', 'covered_tip', 'distal_tube', 'sleeve', 'gel_bottle', 'gel_drop', 'gel_motion', 'monitor', 'cart', 'reference_layers']

def canvas(size=(360, 640)):
    """Trả về ảnh RGBA trong suốt."""
    return Image.new('RGBA', size)

def _unit(v):
    return min(1.0, max(0.0, float(v)))

def _over(im, layer):
    if im.mode == 'RGBA':
        im.alpha_composite(layer)
    else:
        im.paste(layer, (0, 0), layer)

def curve(start, *segments):
    points = [start]
    for x1, y1, x2, y2, xe, ye in segments:
        x0, y0 = points[-1]
        for step in range(1, 23):
            t = step / 22
            k = 1 - t
            points.append((k ** 3 * x0 + 3 * k * k * t * x1 + 3 * k * t * t * x2 + t ** 3 * xe, k ** 3 * y0 + 3 * k * k * t * y1 + 3 * k * t * t * y2 + t ** 3 * ye))
    return points

def stroke(draw, points, fill, width):
    points = [(round(x), round(y)) for x, y in points]
    draw.line(points, fill=fill, width=width, joint='curve')
    radius = (width - 1) // 2
    for x, y in (points[0], points[-1]):
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill)

def cv(a, *args):
    return list(curve(a, *args))

def line(d, pts, c, w=1):
    d.line(pts, fill=c, width=w, joint='curve')

def poly(d, pts, c, o=None, w=1):
    d.polygon(pts, fill=c)
    if o:
        line(d, pts + [pts[0]], o, w)

def rr(d, rect, r, c, outline=None, w=1):
    d.rounded_rectangle(rect, radius=r, fill=c, outline=outline, width=w)

def oval(d, x, y, a, b, c, o=None, w=1):
    d.ellipse((x - a, y - b, x + a, y + b), fill=c, outline=o, width=w)

@lru_cache(maxsize=1)
def sonodata():
    rng = np.random.default_rng(881)
    y, x = np.mgrid[0:91, 0:130]
    r = np.sqrt((x - 65) ** 2 + (y + 9) ** 2)
    sector = (r < 95) & (r > 13) & (abs(x - 65) < (y + 9) * 0.91)
    u = ((x - 65) / 35) ** 2 + ((y - 54) / 22) ** 2
    sac = ((x - 63) / 18) ** 2 + ((y - 53) / 13) ** 2
    val = 38 + 92 * np.exp(-((r - 19) / 3) ** 2) + 33 * np.exp(-((r - 27) / 3) ** 2) + 65 * np.exp(-((u - 0.82) / 0.5) ** 2)
    val += 22 * np.sin(y * 0.28 + 0.01 * (x - 60) ** 2)
    val[sac < 1.02] *= 0.12
    val += 136 * np.exp(-((sac - 1) / 0.19) ** 2)
    v = np.hypot(x - 71, y - 54)
    val += 140 * np.exp(-((v - 3.5) / 1.15) ** 2)
    val += 122 * np.exp(-((x - 61) ** 2 / 12 + (y - 58) ** 2 / 8))
    val *= np.clip(0.95 + rng.normal(0, 0.3, val.shape), 0.17, 1.6)
    val = np.clip(val, 0, 241)
    low = gaussian_filter(val, 2.1) * 0.53 + 15 + rng.normal(0, 16, val.shape)
    return (val, low, sector)

def lp(d, p, c, w):
    stroke(d, p, c, w)

def covered_tip(im, tip, angle=0.0, k=1.0, wire=False, gel_at=34.0):
    """Đầu dò toàn thân. Trả về neo đầu ống, chân dây, chỗ gel chạm và điểm nối tay cầm."""
    if k <= 0:
        raise ValueError('k phải dương')
    d = ImageDraw.Draw(im)
    v = (math.cos(angle), math.sin(angle))
    n = (-v[1], v[0])
    tx, ty = tip

    def pts(z):
        return [(round(tx + k * (s * v[0] + u * n[0])), round(ty + k * (s * v[1] + u * n[1]))) for s, u in z]

    def p(z, c, o=None, w=1):
        poly(d, pts(z), c, o, w)

    def l(z, c, w=1):
        line(d, pts(z), c, max(1, round(w * k)))
    if wire:
        a0 = pts([(174, 0)])[0]
        cx = a0[0]
        cy = a0[1]
        end = cv(a0, (cx + 24, cy + 15, cx + 54, cy + 1, cx + 72, cy + 15), (cx + 117, cy + 35, cx + 123, cy + 18, cx + 129, cy + 28))
        lp(d, end, '#385968', max(3, round(5 * k)))
        lp(d, end, '#84a7ad', max(1, round(2 * k)))
    p([(161, -5), (174, -4), (178, -2), (178, 3), (173, 5), (160, 5)], '#6e8b92', '#3b5362', max(1, round(2 * k)))
    p([(83, -7), (105, -12), (125, -14), (144, -12), (159, -9), (165, -6), (165, 6), (156, 10), (139, 13), (116, 12), (99, 10), (85, 6)], '#bad0c6', '#36535b', max(1, round(2.1 * k)))
    p([(100, -9), (126, -12), (147, -9), (159, -6), (150, -3), (122, -4), (106, 0)], '#edf1cf')
    p([(107, 3), (135, 5), (159, 0), (163, 2), (159, 7), (139, 11), (121, 10), (106, 7)], '#779e9a')
    for z in (118, 126, 134, 142):
        l([(z, 5), (z + 3, 8)], '#547d82', 1)
    p([(5, -8), (64, -7), (83, -7), (98, -4), (98, 4), (86, 7), (11, 8), (5, 7), (1, 5), (0, 0), (1, -5)], '#edf0d2', '#4b7777', max(1, round(2 * k)))
    p([(7, 3), (84, 2), (97, 1), (97, 4), (84, 6), (10, 7), (4, 6)], '#a0c3b7')
    l([(9, -5), (64, -5), (79, -5)], '#fffcdf', 2)
    p([(1, -5), (7, -7), (12, -7), (12, 6), (5, 7), (2, 5), (0, 1)], '#77afa7', '#3e686e', max(1, round(1.4 * k)))
    l([(2, -2), (4, -5), (8, -5)], '#b5e2c3')
    return {'tip': tuple(tip), 'cable': pts([(174, 0)])[0], 'gel': pts([(gel_at, -8)])[0], 'grip': pts([(98, 0)])[0]}

def distal_tube(im, tip):
    """Đầu ống ở mặt cắt. Di chuyển tip theo quỹ đạo; không ghép tay cầm vào bên trong."""
    imd = ImageDraw.Draw(im)
    x, y = tip

    def pt(z):
        return [(round(x + u), round(y + v)) for u, v in z]
    q0 = [(-8, 1), (-10, 5), (-10, 17), (-9, 43), (-9, 67), (-8, 220), (8, 220), (9, 67), (9, 43), (10, 17), (10, 5), (8, 1), (4, -2), (-4, -2)]
    poly(imd, pt(q0), '#edf0cf', '#42636d', 3)
    poly(imd, pt([(-7, 14), (-6, 34), (-6, 113), (-2, 220), (-7, 220), (-8, 67), (-9, 32), (-9, 14)]), '#fcf8d6')
    poly(imd, pt([(3, 14), (8, 13), (8, 66), (8, 220), (2, 220), (3, 66)]), '#8bb4aa')
    cap = [(-9, 8), (-8, 4), (-4, 1), (4, 1), (8, 4), (9, 8), (8, 16), (-8, 16)]
    poly(imd, pt(cap), '#7eb1a8', '#4b7777', 2)
    line(imd, pt([(-5, 6), (-3, 4), (3, 4), (5, 6)]), '#c8e6c6', 2)
    line(imd, pt([(-11, 80), (-11, 19), (-11, 5), (-8, 1), (-4, -3), (4, -3), (8, 0), (11, 5), (11, 19), (11, 80)]), '#8abdb0', 1)
    return tuple(tip)

def sleeve(im, tip, angle=0.0, k=1.0, progress=1.0, pulse=0.0):
    """BCS cùng tip, góc và tỉ lệ với đầu dò; trả tâm vòng cuộn. progress và pulse từ 0 đến 1."""
    if k <= 0:
        raise ValueError('k phải dương')
    x, y = tip
    progress = _unit(progress)
    d = ImageDraw.Draw(im)
    cs = math.cos(angle)
    sn = math.sin(angle)

    def pp(a, b):
        return (round(x + k * (a * cs - b * sn)), round(y + k * (a * sn + b * cs)))
    rim = 6 + 91 * progress
    edge = [(-7, -3), (-7, 3), (-4, 7), (1, 10), (rim - 2, 10), (rim + 1, 7), (rim + 1, -7), (rim - 2, -10), (1, -10), (-4, -7)]
    a = canvas(im.size)
    e = ImageDraw.Draw(a)
    p0 = [pp(*pt) for pt in edge]
    e.polygon(p0, fill=(203, 239, 214, 100))
    e.line(p0 + [p0[0]], fill=(83, 149, 137, 255), width=2, joint='curve')
    for u in range(1, 3):
        e.line([pp(4, -8 + u), pp(max(8, rim - 7), -8 + u)], fill=(242, 255, 230, 170), width=1)
    _over(im, a)
    d = ImageDraw.Draw(im)
    thick = 2 + _unit(pulse)
    outer = [pp(rim + thick * math.cos(theta), 11 * math.sin(theta)) for theta in np.linspace(0, 2 * math.pi, 27)]
    line(d, outer, '#437c75', 4)
    line(d, outer, '#a9d5b6', 2)
    inner = [pp(rim + 1 + 1.5 * math.cos(theta), 8 * math.sin(theta)) for theta in np.linspace(-1.5, 1.5, 14)]
    line(d, inner, '#eef8d2', 2)
    return pp(rim, 0)

def gel_bottle(im, nozzle, squeeze=0.0, angle=-0.43):
    """Chai gel. Vòi rót cố định tại nozzle khi bóp 0→1; trả neo phát giọt."""
    d = ImageDraw.Draw(im)
    pulse = _unit(squeeze)
    ang = angle + 0.1 * pulse
    cs = math.cos(ang)
    sn = math.sin(ang)
    x = round(nozzle[0]) + round(2 * sn)
    y = round(nozzle[1]) - round(2 * cs)

    def pt(a, b):
        a = a * (1 - 0.08 * pulse)
        return (round(x + cs * a - sn * b), round(y + sn * a + cs * b))

    def p(z, c, o=None, w=1):
        poly(d, [pt(*a) for a in z], c, o, w)

    def l(z, c, w=1):
        line(d, [pt(*a) for a in z], c, w)
    shape = [(-13, -62), (-9, -65), (10, -65), (15, -62), (17, -56), (17, -31), (15, -25), (11, -21), (9, -19), (8, -14), (-8, -14), (-9, -19), (-12, -22), (-16, -26), (-18, -33), (-18, -55), (-16, -60)]
    p(shape, '#a8d5d2', '#496f7e', 2)
    p([(-15, -60), (-9, -63), (10, -63), (14, -58), (14, -48), (-15, -48)], '#deefe1')
    p([(-15, -47), (-1, -49), (14, -46), (14, -33), (12, -25), (7, -20), (-7, -20), (-13, -25), (-15, -31)], '#91c3c1')
    p([(9, -61), (14, -57), (15, -51), (15, -31), (13, -25), (8, -20), (5, -20), (8, -31), (8, -49)], '#66a5aa')
    l([(-14, -56), (-14, -47), (-14, -30), (-10, -25)], '#edf5e4', 2)
    l([(-15, -47), (-6, -47), (3, -49), (12, -47)], '#ecf5d8', 1)
    p([(-16, -43), (13, -43), (14, -28), (12, -26), (-14, -26), (-16, -29)], '#edf0d7', '#8cb5a9', 1)
    p([(-15, -42), (13, -42), (14, -38), (-15, -38)], '#ee91ac')
    for q0 in range(2):
        l([(-10, -34 + q0 * 4), (0, -34 + q0 * 4)], '#7aaca7')
    p([(6, -35), (9, -31), (8, -29), (5, -29), (4, -31)], '#78bcb6')
    p([(-10, -18), (10, -18), (10, -12), (7, -10), (-7, -10), (-10, -12)], '#417f97', '#3c6579', 2)
    for q0 in (-7, -3, 1, 5):
        l([(q0, -17), (q0, -12)], '#81b8bf', 1)
    p([(-5, -10), (5, -10), (4, -5), (3, -2), (2, 1), (0, 2), (-2, 0), (-3, -4), (-5, -7)], '#79b4ba', '#446e83', 1)
    l([(-2, -8), (-1, -5), (-1, -1)], '#c4e1d7')
    return pt(0, 2)

def gel_drop(im, anchor, stretch=0.65, impact=None):
    """Vẽ giọt gel rơi, hoặc lan khi impact khác None. Mỗi trạng thái nằm trong 0–1."""
    x, y = anchor
    d = ImageDraw.Draw(im)
    if impact is None:
        u = _unit(stretch)
        w = 3.7 + 1.7 * (1 - u)
        h = 5 + 5 * u
        poly(d, [(x, y - h), (x + w, y - 2), (x + w + 1, y + 2), (x + 2, y + 5), (x - 3, y + 4), (x - w, y + 1)], '#96d5bf', '#4f968a')
        line(d, [(x - 1, y - h + 2), (x - 1, y - 3), (x + 1, y - 1)], '#f0ffe0', 1)
    else:
        u = _unit(impact)
        z = round(4 + 7 * u)
        oval(d, x, y, z, 2, '#a4daca', '#719f91')
        line(d, [(x + 2 - z, y - 1), (x - 1, y - 2), (x + z - 2, y - 1)], '#edfccc', 1)
        if u < 2 / 3:
            for sign in (-1, 1):
                px = x + sign * round(6 + 14 * u)
                py = y - round(8 * u)
                oval(d, px, py, 2, 2, '#b3efd7', '#75b3a2')
    return tuple(anchor)

def gel_motion(im, nozzle, target, progress):
    """Quỹ đạo 0→1 từ vòi đến điểm chạm, 1→2 giọt bẹt và lan tại đích. Trả neo hiện tại."""
    u = _unit(progress)
    x = nozzle[0] + (target[0] - nozzle[0]) * u
    y = nozzle[1] + (target[1] - nozzle[1]) * u * u
    return gel_drop(im, (x, y), u, None if progress < 1 else progress - 1)

def monitor(im, xy, w=192, clarity=1.0, stand=True):
    """Đặt góc trên trái của phần hiển thị tại xy. Tăng clarity từ 0→1; trả neo túi thai."""
    if w < 30:
        raise ValueError('Chiều rộng tối thiểu là 30 px')
    x, y = xy
    on = _unit(clarity)
    clear, hazy, sector = sonodata()
    d = ImageDraw.Draw(im)
    h = round(w * 0.67)
    rr(d, (x - 7, y - 7, x + w + 7, y + h + 9), 7, '#507383', '#345563', 3)
    rr(d, (x, y, x + w, y + h), 4, '#122737', '#86acaa', 1)
    a = clear * on + hazy * (1 - on)
    yy, xx = np.mgrid[0:91, 0:130]
    fluid = ((xx - 63) / 17) ** 2 + ((yy - 53) / 12) ** 2 < 0.93
    a = np.where(fluid, (7 + 2 * np.sin(xx * 0.6 + yy * 0.54)) * on + hazy * (1 - on), a)
    a = np.where(sector, a * (0.8 + 0.1 * on), 0)
    rgb = np.stack((11 + a * 0.9, 24 + a * 0.93, 35 + a * 0.96), axis=-1)
    img = Image.fromarray(np.uint8(rgb)).resize((w - 7, h - 8), Image.Resampling.NEAREST)
    im.paste(img, (x + 4, y + 3))
    d.line((x + 11, y + h + 4, x + w - 14, y + h + 4), fill='#5d8990', width=2)
    for j in range(5):
        d.line((x + 4, y + 8 + j * 6, x + 6, y + 8 + j * 6), fill='#789b9d')
    d.rectangle((x + w - 7, y + h + 2, x + w - 4, y + h + 5), fill='#96ebbd')
    if stand:

        def dx(v):
            return round(v * w / 192)
        d.rounded_rectangle((x + w // 2 - dx(12), y + h + dx(7), x + w // 2 + dx(12), y + h + dx(32)), radius=2, fill='#82a6a3', outline='#567e86', width=2)
        d.rounded_rectangle((x + dx(52), y + h + dx(30), x + dx(140), y + h + dx(36)), radius=3, fill='#a2c4b9', outline='#52797b', width=2)
    return (round(x + 4 + 63 / 129 * (w - 7)), round(y + 3 + 53 / 90 * (h - 8)))

def cart(im, xy, w=115, clarity=0.0):
    """Xe máy siêu âm V7; trả về neo túi thai trên màn hình cùng vị trí cổng dây."""
    x, y = xy
    if w < 30:
        raise ValueError('Chiều rộng tối thiểu là 30 px')
    d = ImageDraw.Draw(im)
    h = round(w * 0.64)
    cw = w / 115

    def at(x0, y0):
        return (x + round(cw * x0), y + round(cw * y0))

    def p(points, c, o=None):
        poly(d, [at(*z) for z in points], c, o, 2 if o else 1)
    p([(48, 57), (62, 57), (64, 80), (45, 80)], '#809f9e', '#465f6a')
    p([(8, 115), (95, 115), (105, 135), (86, 139), (17, 139), (13, 135)], '#a8c3bb', '#53757d')
    p([(28, 89), (86, 89), (87, 130), (28, 130)], '#acc9bf', '#597987')
    p([(86, 88), (109, 83), (108, 119), (87, 130)], '#799b9d', '#587c84')
    p([(4, 78), (22, 66), (96, 67), (113, 79), (106, 100), (6, 98)], '#d7e6d2', '#526c76')
    p([(8, 83), (107, 84), (104, 93), (10, 92)], '#90b3ad')
    p([(21, 73), (29, 69), (92, 69), (99, 75), (93, 82), (18, 81)], '#5e858a', '#516e78')
    for z in range(6):
        for j in range(2):
            u = at(26 + 8 * z, 73 + 4 * j)
            d.rectangle((u[0], u[1], u[0] + max(1, round(4 * cw)), u[1] + max(1, round(2 * cw))), fill='#c7d9ca')
    p([(75, 73), (83, 72), (87, 75), (84, 79), (76, 79), (73, 76)], '#e4e8cd', '#577783')
    for u in [21, 87]:
        xx, yy = at(u, 137)
        oval(d, xx, yy, max(2, round(5 * cw)), max(2, round(5 * cw)), '#406275', '#314f64')
        oval(d, xx, yy, 2, 2, '#9ab4b2')
    return {'sac': monitor(im, (x, y), w, clarity, False), 'port': at(114, 84)}

def reference_layers():
    """Trả về dict tên tệp → ảnh RGBA ở tư thế mặc định của thư viện."""
    layers = {}

    def add(name, size, draw, *args, **kwargs):
        im = canvas(size)
        draw(im, *args, **kwargs)
        layers[name + '.png'] = im
    add('dau-do-nguyen-than', (203, 53), covered_tip, (14, 26))
    add('bcs-lop-bao-trong', (203, 53), sleeve, (14, 26))
    add('dau-ong-do-mat-cat', (39, 244), distal_tube, (19, 11))
    add('chai-gel-nghieng', (55, 74), gel_bottle, (46, 69))
    add('giot-gel', (52, 52), gel_drop, (26, 24))
    sheet = canvas((208, 156))
    for i in range(12):
        cell = canvas((52, 52))
        gel_drop(cell, (26, 24), i / 6, None if i < 6 else (i - 6) / 6)
        sheet.alpha_composite(cell, (52 * (i % 4), 52 * (i // 4)))
    layers['giot-gel-cham-atlas.png'] = sheet
    add('man-hinh-sieu-am', (213, 179), monitor, (10, 10))
    add('man-hinh-sieu-am-cho', (213, 179), monitor, (10, 10), clarity=0)
    return layers
if __name__ == '__main__':
    import argparse
    from pathlib import Path
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, required=True)
    out = cli.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    layers = reference_layers()
    if any(((out / n).exists() for n in layers)):
        cli.error('Dùng thư mục đầu ra mới để tránh ghi đè tệp có sẵn.')
    for name, image in layers.items():
        image.save(out / name)
