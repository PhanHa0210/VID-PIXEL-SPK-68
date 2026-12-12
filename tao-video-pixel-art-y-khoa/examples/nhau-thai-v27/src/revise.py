from functools import lru_cache

import numpy as np
from PIL import Image

import camera

s, m = camera.s, camera.m
DARK = (24, 15, 29)
frame = camera.frame


@lru_cache(maxsize=90)
def shade(center_y, level, title):
    half_width, half_height = (2.17, 1.) if title else (2.44, .82)
    yy, xx = np.ogrid[:m.HD[1], :m.HD[0]]
    distance = ((xx-m.S*85)/(m.S*60*half_width))**2 + ((yy-m.S*center_y)/(m.S*36*half_height))**2
    a = np.uint8(level*np.clip(1-distance, 0., 1.)**2)
    color = Image.new('RGBA', m.HD, DARK)
    color.putalpha(Image.fromarray(a))
    return color
