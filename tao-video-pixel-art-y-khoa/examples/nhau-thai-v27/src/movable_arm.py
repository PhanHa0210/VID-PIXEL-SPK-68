from functools import lru_cache

import numpy as np
from PIL import Image, ImageFilter

from art import WORK

WIDTH, HEIGHT = 216, 384
FPS = 30
TOUCH = 41 / FPS
REST = WORK
TAU = np.pi / 180
CONTACT_ARM = np.array(((44., 204.), (46., 249.), (127., 210.), (170., 212.)))
FOREARM = CONTACT_ARM[2] - CONTACT_ARM[1]
HAND = CONTACT_ARM[3] - CONTACT_ARM[2]
FINAL_FOREARM_ANGLE = np.arctan2(FOREARM[1], FOREARM[0]) / TAU
FINAL_HAND_ANGLE = np.arctan2(HAND[1], HAND[0]) / TAU
X, Y = np.meshgrid(np.arange(WIDTH), np.arange(HEIGHT))
PIXEL = np.stack((X, Y), axis=-1).astype(float)

# Controls for elbow, forearm angle and finger angle in degrees.
# The fingers pull clear of the lap, hover above the belly edge and dip first.
BEATS = np.array((
    (0.,   46.5, 253.,  45.,  30.),
    (.18,  46.5, 253.,  45.,  30.),
    (.43,  47.,  252.,  32.,  25.),
    (.69,  48.5, 249.,   2.,  17.),
    (.96,  48.,  246., -35.,   3.),
    (1.08, 48.,  246., -35.,   4.),
    (1.24, 47.,  247., -30.,   7.),
    (TOUCH,46.,  248., -29.,  10.),
    (1.43, 46.,  248., -28.,   8.),
    (47/FPS, 46., 249., FINAL_FOREARM_ANGLE, FINAL_HAND_ANGLE),
))


def trajectory(t):
    if t <= BEATS[0, 0]:
        return BEATS[0, 1:]
    if t >= BEATS[-1, 0]:
        return BEATS[-1, 1:]

    idx = np.searchsorted(BEATS[:, 0], t, side='right') - 1
    u = (t - BEATS[idx, 0]) / (BEATS[idx + 1, 0] - BEATS[idx, 0])
    values = BEATS[:, 1:]
    before = max(0, idx - 1)
    after = min(len(BEATS) - 1, idx + 2)
    step = values[idx+1] - values[idx]
    vel_in = tangent(values[idx] - values[before], step)
    vel_out = tangent(step, values[after] - values[idx+1])
    return (values[idx] + step * u*u*(3-2*u) +
            vel_in*u*(1-u)**2 - vel_out*u*u*(1-u))


def tangent(before, after):
    return np.where(before*after > 0,
                    np.sign(before)*np.minimum(np.abs(before), np.abs(after)), 0.)


def point_on_bone(point, length, angle):
    return point + length * np.array((np.cos(angle * TAU), np.sin(angle * TAU)))


def bone_points(t):
    ex, ey, forearm_angle, hand_angle = trajectory(t)
    shoulder = CONTACT_ARM[0]
    elbow = np.array((ex, ey))
    wrist = point_on_bone(elbow, np.linalg.norm(FOREARM), forearm_angle)
    fingertip = point_on_bone(wrist, np.linalg.norm(HAND), hand_angle)
    return np.stack((shoulder, elbow, wrist, fingertip))


def skin_matte(image):
    red, green, blue = np.moveaxis(np.asarray(image).astype(int), -1, 0)
    skin = ((red > 104) & (red - green > 13) & (red - blue > 27) &
            (Y >= 192) & (Y <= 357) & (X >= 16) & (X <= 180))
    return Image.fromarray(skin.astype('uint8') * 255)


@lru_cache(maxsize=1)
def layers():
    contact = Image.open(REST / 'pose-2.png').convert('RGB')
    contact_mask = skin_matte(contact)
    background = contact.copy()
    covered = (np.asarray(contact_mask.filter(ImageFilter.MaxFilter(5))) > 0) & (X > 38)
    for key in ('0', 'mid', '1'):
        replacement = Image.open(REST / f'pose-{key}.png').convert('RGB')
        occupied = np.asarray(skin_matte(replacement).filter(ImageFilter.MaxFilter(5))) > 0
        background.paste(replacement, mask=Image.fromarray(covered & ~occupied))
        covered &= occupied

    # Every archive pose hides a small crescent beside the elbow. Sample the
    # same fold higher on the blouse for this piece of the exposed background.
    shared = covered & (X > 54) & (Y > 222)
    patch = np.asarray(background).copy()
    patch[shared] = patch[(Y[shared] - 26), (X[shared] + 3)]
    background = Image.fromarray(patch)

    alpha = np.asarray(contact_mask.filter(ImageFilter.MaxFilter(3)).filter(
        ImageFilter.GaussianBlur(.20))).astype(float) / 255
    alpha *= np.where(X < 63, np.clip((Y - 203) / 9, 0, 1), 1.)
    texture = np.dstack((np.asarray(contact)*alpha[:, :, None], alpha))
    return contact, np.asarray(background, dtype=float), texture


def sample(x, y, texture):
    x = x.clip(0, WIDTH-1.001)
    y = y.clip(0, HEIGHT-1.001)
    ix, iy = x.astype(int), y.astype(int)
    fx, fy = (x-ix)[:, :, None], (y-iy)[:, :, None]
    top = texture[iy, ix]*(1-fx) + texture[iy, ix+1]*fx
    bottom = texture[iy+1, ix]*(1-fx) + texture[iy+1, ix+1]*fx
    return top*(1-fy) + bottom*fy


def direction(a, b):
    delta = b - a
    length = np.linalg.norm(delta)
    unit = delta / length
    return length, unit, np.array((-unit[1], unit[0]))


def inverse_arm(destination):
    estimates, distances = [], []
    for (a, b), (c, d) in zip(zip(destination, destination[1:]),
                              zip(CONTACT_ARM, CONTACT_ARM[1:])):
        span, along, normal = direction(a, b)
        source_span, source_along, source_normal = direction(c, d)
        offset = PIXEL - a
        longitudinal = offset @ along
        transverse = offset @ normal
        distance = np.hypot(longitudinal-longitudinal.clip(0, span), transverse)
        mapped = (c + (longitudinal*source_span/span)[:, :, None]*source_along +
                  transverse[:, :, None]*source_normal)
        estimates.append(mapped)
        distances.append(distance)

    distances = np.array(distances)
    weights = np.exp(-(distances - distances.min(axis=0))/2.45)
    return np.sum(np.array(estimates)*weights[:, :, :, None], axis=0) / weights.sum(axis=0)[:, :, None]


def silhouette(destination):
    supports = []
    radii = ((16., 15.), (15.5, 11.5), (19., 14.5))
    for (a, b), (start_radius, end_radius) in zip(zip(destination, destination[1:]), radii):
        length, axis, normal = direction(a, b)
        offset = PIXEL - a
        u = offset @ axis
        v = offset @ normal
        along = u.clip(0, length)
        distance = np.hypot(u-along, v)
        radius = start_radius + (end_radius-start_radius)*along/length
        supports.append(np.clip((radius+1.2-distance)/1.7, 0, 1))
    return np.maximum.reduce(supports)[:, :, None]


@lru_cache(maxsize=60)
def frame_at(index):
    t = index / FPS
    points = bone_points(t)
    gesture = points[2]*.67 + points[3]*.33
    fingertip = points[3]
    contact, background, texture = layers()
    if t >= BEATS[-1, 0]:
        return contact, tuple(gesture), tuple(fingertip)

    coords = inverse_arm(points)
    foreground = sample(coords[:, :, 0], coords[:, :, 1], texture)
    foreground *= silhouette(points)
    color = foreground[:, :, :3] + background*(1-foreground[:, :, 3:])
    art = Image.fromarray(np.rint(np.clip(color, 0, 255)).astype('uint8'))
    return art, tuple(gesture), tuple(fingertip)


def pose(t):
    return frame_at(round(t*FPS))
