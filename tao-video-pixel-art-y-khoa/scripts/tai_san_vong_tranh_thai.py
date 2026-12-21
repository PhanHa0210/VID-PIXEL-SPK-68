"""Native Pixel Art layers and effects from the hormonal IUD reference."""

from math import sin
import random

from PIL import Image, ImageDraw

W, H = 360, 640
SIZE = (W, H)
DARK = "#573550"
SKY = "#e3f1e9"



def curve(start, *segments):
    points = [start]
    for x1, y1, x2, y2, xe, ye in segments:
        x0, y0 = points[-1]
        for step in range(1, 23):
            t = step / 22
            k = 1 - t
            points.append((k**3*x0 + 3*k*k*t*x1 + 3*k*t*t*x2 + t**3*xe,
                           k**3*y0 + 3*k*k*t*y1 + 3*k*t*t*y2 + t**3*ye))
    return points


def stroke(draw, points, fill, width):
    points = [(round(x), round(y)) for x, y in points]
    draw.line(points, fill=fill, width=width, joint="curve")
    radius = (width - 1) // 2
    for x, y in (points[0], points[-1]):
        draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=fill)


def masked_layer(canvas, shape, colors, patches, seed):
    mask = Image.new("L", SIZE)
    ImageDraw.Draw(mask).polygon(shape, fill=255)
    layer = Image.new("RGB", SIZE, colors[0])
    draw = ImageDraw.Draw(layer)
    for patch, color in patches:
        draw.polygon(patch, fill=color)
    rng = random.Random(seed)
    left, top, right, bottom = mask.getbbox()
    for _ in range(1350):
        x, y = rng.randrange(left, right), rng.randrange(top, bottom)
        width = rng.choice((1, 1, 2, 3))
        color = rng.choice(colors[1:])
        draw.rectangle((x, y, x+width, y+rng.choice((0, 0, 1))), fill=color)
    canvas.paste(layer, mask=mask)


def background():
    image = Image.new("RGB", SIZE, SKY)
    draw = ImageDraw.Draw(image)
    draw.ellipse((-65, 100, 425, 560), fill="#eaf4e8")
    draw.ellipse((-24, 140, 384, 514), fill="#f0f4e6")
    draw.polygon([(0, 485), (360, 515), (360, 640), (0, 640)], fill="#dcece4")
    for y in range(30, H, 21):
        for x in range(11 + (y % 4) * 3, W, 21):
            if (x < 65 or x > 295) and 130 < y < 516:
                draw.rectangle((x, y, x+1, y+1), fill="#bddbd2")
    return image


def uterus_base(*, shadow=True):
    """Draw the reference anatomy at native scale on transparent RGBA."""
    image = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(image)
    for side in (0, 1):
        def mirror(x, y):
            return (W - x, y) if side else (x, y)

        tube = curve((104, 223), (80, 200, 60, 198, 45, 207), (34, 214, 31, 231, 40, 237))
        tube = [mirror(x, y) for x, y in tube]
        for width, color in [(17, DARK), (13, "#bd607b"), (9, "#e58e93"), (3, "#f7b7a7")]:
            stroke(draw, [(x, y - (2 if width == 3 else 0)) for x, y in tube], color, width)
        for j in range(4):
            frond = curve((40, 230), (35+j*3, 233+j, 37+j*5, 240+j*2, 42+j*4, 242+j*3))
            stroke(draw, [mirror(x, y) for x, y in frond], "#934b76", 6)
            stroke(draw, [mirror(x, y-1) for x, y in frond], "#e4959b", 3)
        a, b = sorted((mirror(37, 0)[0], mirror(69, 0)[0]))
        draw.ellipse((a, 247, b, 275), fill="#c67c83", outline=DARK, width=2)
        draw.ellipse((a+2, 249, b-5, 269), fill="#f1b495")
        for dx, dy, r in [(7, 8, 3), (17, 4, 4), (21, 14, 2), (11, 16, 2)]:
            x, y = a+dx, 251+dy
            draw.ellipse((x-r, y-r, x+r, y+r), fill="#fae0ad", outline="#b96583")

    canal = curve((135, 362), (134, 397, 146, 428, 145, 462), (144, 484, 132, 498, 135, 518),
                  (151, 529, 206, 530, 226, 517), (224, 493, 215, 480, 215, 460),
                  (215, 426, 230, 396, 225, 361))
    masked_layer(image, canal, ("#bc6985", "#ca7790", "#ad627f", "#db8d94"), [
        ([(144, 370), (177, 385), (168, 515), (140, 512), (153, 462)], "#d18d9c"),
        ([(182, 376), (215, 382), (206, 456), (219, 512), (190, 521)], "#a45579"),
    ], 182)
    draw.line(canal, fill=DARK, width=2, joint="curve")
    lumen = curve((167, 381), (165, 418, 164, 435, 164, 460), (164, 484, 157, 501, 155, 515),
                  (166, 524, 195, 525, 205, 515), (204, 501, 198, 483, 197, 462),
                  (196, 434, 197, 412, 193, 382))
    draw.polygon(lumen, fill="#703852")
    for j in range(6):
        y = 426+j*13
        draw.line([(157, y+2), (168, y), (174, y+2)], fill="#a75d77", width=2)
        draw.line([(202, y+4), (193, y+2), (187, y+4)], fill="#96536e", width=2)

    uterus = curve((86, 239), (85, 206, 113, 180, 162, 184), (201, 182, 254, 181, 271, 223),
                   (289, 266, 258, 308, 232, 332), (217, 346, 222, 372, 218, 388),
                   (213, 406, 197, 414, 180, 407), (165, 414, 146, 409, 141, 392),
                   (134, 373, 142, 350, 126, 333), (102, 310, 80, 277, 86, 239))
    if shadow:
        shade = [(x+4, y+5) for x, y in uterus]
        draw.polygon(shade, fill="#aec8bd")
    inner_shade = curve((145, 198), (210, 187, 259, 203, 264, 229),
                        (276, 279, 242, 316, 221, 336), (204, 353, 214, 379, 204, 397),
                        (191, 405, 181, 400, 179, 385), (156, 348, 166, 303, 145, 198))
    light = curve((91, 235), (101, 204, 128, 187, 178, 194),
                  (174, 223, 118, 227, 117, 266), (119, 307, 147, 320, 150, 353),
                  (143, 353, 140, 336, 124, 319), (102, 293, 88, 267, 91, 235))
    masked_layer(image, uterus, ("#d7838d", "#e5999b", "#cc7585", "#d08993"), [
        (inner_shade, "#bf6c85"), (light, "#ed9d9b"),
    ], 737)
    draw.line(uterus, fill=DARK, width=3, joint="curve")
    stroke(draw, curve((96, 229), (112, 203, 139, 190, 168, 192), (191, 190, 215, 191, 231, 200)),
           "#f9bcb0", 3)
    for side in (-1, 1):
        for j in range(4):
            offset = j*6
            path = curve((180+side*(87-offset), 252+offset),
                         (180+side*(83-offset), 280+offset, 180+side*(53-offset//2), 317, 180+side*(45-offset//2), 330+offset))
            stroke(draw, path, "#b66681" if side == 1 else "#ed9d9b", 2)
    cavity = curve((99, 222), (115, 218, 128, 220, 138, 221), (163, 217, 194, 210, 222, 217),
                   (237, 218, 250, 215, 261, 221), (253, 228, 234, 228, 227, 242),
                   (217, 265, 200, 296, 193, 322), (188, 347, 192, 367, 187, 393),
                   (184, 399, 177, 402, 172, 395), (167, 367, 172, 345, 165, 320),
                   (155, 290, 142, 270, 129, 243), (119, 227, 109, 229, 99, 222))
    draw.polygon(cavity, fill="#793f64")
    draw.line(cavity, fill="#f1b0a5", width=5, joint="curve")
    draw.line(curve((105, 222), (129, 222, 153, 224, 175, 218), (202, 212, 236, 221, 255, 221)),
              fill="#f9d0b7", width=2)
    draw.line(curve((152, 279), (164, 292, 175, 333, 173, 348), (170, 363, 174, 377, 175, 397)),
              fill="#a85e7a", width=2)
    return image


def mucus_overlay():
    """Draw the reference cervical mucus on its own registered layer."""
    image = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(image)
    mucus = curve((174, 338), (177, 334, 181, 333, 185, 337), (186, 357, 186, 373, 185, 387),
                  (186, 393, 182, 401, 179, 402), (175, 400, 173, 393, 173, 385),
                  (176, 366, 174, 353, 174, 338))
    masked_layer(image, mucus, ("#a6d0bc", "#89b5ac", "#bbe0c2", "#9dc6bc"), [], 6)
    draw.line(curve((177, 340), (180, 354, 175, 374, 177, 388), (177, 394, 178, 398, 180, 399)),
              fill="#d4eace", width=2)
    return image


def iud_overlay():
    """Draw the device and retrieval threads on a registered layer."""
    image = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(image)
    # A reservoir along the stem and two fine retrieval threads.
    draw.line(curve((180, 286), (177, 304, 185, 328, 180, 355), (177, 382, 181, 411, 176, 431)),
              fill="#704a61", width=1)
    draw.line(curve((181, 286), (184, 307, 179, 331, 181, 360), (185, 387, 181, 414, 186, 432)),
              fill="#895a71", width=1)
    stroke(draw, [(157, 231), (180, 235), (204, 231)], "#52445b", 10)
    stroke(draw, [(157, 230), (180, 233), (204, 230)], "#f3e8c9", 6)
    stroke(draw, [(180, 234), (180, 287)], "#52445b", 11)
    stroke(draw, [(179, 233), (179, 288)], "#fff4d6", 7)
    draw.rounded_rectangle((174, 246, 184, 277), radius=3, fill="#66a99d", outline="#435e67", width=2)
    draw.line((176, 249, 176, 273), fill="#d0e2bb", width=2)
    draw.line((181, 252, 181, 274), fill="#478978", width=1)
    return image


def uterus_plate(*, mucus=False, iud=False):
    """Assemble anatomy with the optional reference overlays in z-order."""
    image = uterus_base()
    if mucus:
        image.alpha_composite(mucus_overlay())
    if iud:
        image.alpha_composite(iud_overlay())
    return image


def sperm(draw, x, y, phase, scale=1.0, lean=0., bright=True):
    head = "#fff3c6" if bright else "#e6dcc4"
    shadow = "#d2b889" if bright else "#b79caf"
    tail = []
    for i in range(23):
        s = i / 22
        wobble = sin(phase - s * 7.7) * s * 6.4
        tail.append((x + (s * lean + wobble) * scale, y + (3 + s*22) * scale))
    stroke(draw, tail, "#563b60", max(1, round(3*scale)))
    stroke(draw, tail, "#eadac6" if bright else "#c9aeb1", max(1, round(1.2*scale)))
    a, b = 3.7*scale, 5.3*scale
    xy = (round(x-a), round(y-b), round(x+a), round(y+b))
    draw.ellipse(xy, fill=shadow, outline="#563b60", width=max(1, round(scale)))
    draw.ellipse((round(x-a+.8*scale), round(y-b+.7*scale), round(x+a-1.5*scale), round(y+b-2*scale)),
                 fill=head)
    if scale > 1.1:
        draw.point((round(x-1), round(y-3)), fill="#fffaed")


def burst(draw, x, y, amount, color="#fff1be"):
    if amount <= 0:
        return
    radius = round(6 + (1-amount)*11)
    for dx, dy in [(-1, -1), (1, -1), (-1, 0), (1, 0)]:
        end = radius + 2 + round(amount*4)
        draw.line((round(x+dx*radius), round(y+dy*radius*.74),
                   round(x+dx*end), round(y+dy*end*.74)), fill=color, width=1 + (amount > .6))


def sperm_arrival(draw, x, y, phase, accent, lean=0., scale=1.):
    """Draw a swimming pose plus the appearance accent at the current head."""
    sperm(draw, x, y, phase, scale, lean)
    burst(draw, x, y-1, accent, "#fff0b1")
    if accent > .45:
        for side in (-1, 1):
            px = round(x + side*(8+(1-accent)*7))
            py = round(y+4)
            draw.rectangle((px, py, px+1, py+1), fill="#fff2c6")


def release_particles(draw, cx, cy, direction, age):
    """Draw the reference particle accent at a movable point for 21 frames."""
    if not 0 <= age < 21:
        return
    time = age / 20
    phase = time * time * (3 - 2 * time)
    x = round(cx + direction * (3 + phase * 18))
    y = round(cy - phase * 5)
    accent = max(0., 1-age/10)
    size = 2 + round(3*accent)
    draw.polygon([(x, y-size), (x+size, y), (x, y+size), (x-size, y)], fill="#ffc98c")
    draw.polygon([(x, y-size+2), (x+size-2, y), (x, y+size-2), (x-size+2, y)], fill="#ffefbc")
    draw.point((x, y-1), fill="#fff9dc")
    for dx, dy in [(2, -7), (3, 7), (8, 2), (5, -4), (10, -4)]:
        px = round(x + direction * (dx + phase*6))
        py = round(y + dy*(1+phase*.65))
        radius = 1 if accent > .42 else 0
        draw.rectangle((px, py, px+radius, py+radius), fill="#fff1ba" if radius else "#deb881")
    if accent:
        radius = 6 + round((1-accent)*10)
        angles = (290, 65) if direction > 0 else (115, 245)
        draw.arc((x-radius, y-radius, x+radius, y+radius), *angles, fill="#e8b976", width=1)
    burst(draw, x, y, accent, "#fff2ba")


def corner_frame(draw, x, y, radius, light):
    for dx in (-1, 1):
        for dy in (-1, 1):
            bx, by = round(x+dx*radius), round(y+dy*radius)
            path = [(bx, by-dy*10), (bx, by), (bx-dx*10, by)]
            draw.line(path, fill="#614657", width=4)
            draw.line(path, fill=light, width=2)
