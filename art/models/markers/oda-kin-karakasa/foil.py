"""Prepare gilded paper using Python, NumPy, OpenCV and Pillow.
U runs along parallels. V is slant distance from crown to rim. No photo input.
"""
from pathlib import Path
from math import tau
import numpy as np
from PIL import Image
import cv2

HERE = Path(__file__).resolve().parent
TEX = HERE.parents[3] / 'build' / HERE.name / 'foil'
TEX.mkdir(parents=True, exist_ok=True)
W, H = 4096, 1024
rng = np.random.default_rng(156810)
y, x = np.mgrid[:H, :W].astype('f')
u, v = (x + .5) / W, 1 - (y + .5) / H


def noise(w, h):
    a = rng.standard_normal((h, w), dtype=np.float32)
    return cv2.remap(a, u*w, v*h, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


def normal(d):
    # Rows grow downwards, while Blender's V grows upwards.
    a = (np.roll(d, 1, 1) - np.roll(d, -1, 1)) * .5
    b = (np.roll(d, -1, 0) - np.roll(d, 1, 0)) * .5
    vec = np.stack((a, b, np.ones_like(a)), axis=2)
    return 127.5 * (1 + vec / np.linalg.norm(vec, axis=2, keepdims=True))


def save(key, channels, png=False):
    pixels = Image.fromarray(np.clip(np.rint(channels), 0, 255).astype(np.uint8))
    for suffix, image in (('', pixels), ('-map', pixels.resize((512, 128), Image.Resampling.LANCZOS))):
        if png:
            image.save(TEX / (key + suffix + '.png'), compress_level=7)
        else:
            image.save(TEX / (key + suffix + '.jpg'), quality=94, subsampling=0, optimize=True)


def develop():
    # Each row has its own number of leaves, keeping them roughly square as
    # the circumference changes. Disturb the overlapping edges of the sheets.
    r = .038 + .75 * (1.074*v - .074*v**2)
    bands = 7
    row = bands*v + .29 + noise(29, 6)*.014 + noise(230, 44)*.004 + .0017*noise(845, 226)
    k = np.clip(np.floor(row), 0, bands).astype('i')
    rv = (np.arange(bands + 1) + .21) / bands
    per_row = np.rint(tau * (.038 + .75 * (1.074*rv - .074*rv**2)) / .115).astype('i')
    col = u * per_row[k].astype('f') + rng.random(bands + 1, dtype='f')[k]
    col += .021*noise(24, 7) + .008*noise(161, 39) + .003*noise(686, 167)
    leaves = rng.normal(0, 1, (bands+1, max(per_row))).clip(-1.8, 1.8).astype('f')
    patch = leaves[k, np.floor(col).astype('i') % per_row[k]]
    gap = np.minimum(abs(row - np.rint(row)), abs(col - np.rint(col)))
    seams = np.exp(-(gap / .009)**2)
    lips = np.exp(-(gap / .024)**2)
    # Paper creases under the leaf, partial burnishing and scattered pinholes.
    cloud = .44*noise(34, 9) + .36*noise(74, 19) + .3*noise(195, 47) + .18*noise(427, 78)
    fleck = .24*noise(373, 86) + .53*noise(762, 181) + .49*noise(1702, 394) + .38*noise(W, H)
    ridge = abs(noise(114, 28) + .475*noise(263, 62) + .21*noise(507, 110))
    wrinkle = np.exp(-(ridge / .13)**2) * (.39 + .48*noise(54, 14)).clip(0, 1)
    grain = .4*noise(687, 57) + .45*noise(1638, 133) + .14*noise(221, 21)
    pore = ((noise(1447, 391) - 1.88)*1.7).clip(0, 1) * (noise(92, 21)*.45 + .56).clip(0, 1)
    mask = np.minimum(1, np.minimum(v, 1-v) * 65)
    body = mask * (3.06*patch + 4.35*cloud + 3.58*fleck - 5.24*seams - 3.15*lips - 30*pore
                   - 8*wrinkle + 1.14*grain)
    warmth = 2.12*noise(47, 14) + .67*patch + .54*grain
    save('leaf', np.stack((242 + body*.67, 181 + body + warmth, 65 + body*.96 + warmth*1.45), axis=2))
    surface = (noise(57, 14)*.495 + noise(115, 28)*.24 + noise(216, 62)*.131 + .064*cloud
               + .037*fleck + .026*grain + .059*lips + .043*seams - .129*wrinkle - .185*pore)
    save('normal', normal(mask * surface * (1.08 + .76*r)), True)
    rough = 88 + mask * (4.2*patch + 11*cloud + 8*fleck + 35*pore - 9*lips + 20*wrinkle)
    metal = 216 + mask * (2.1*patch + 4*fleck - 57*pore - 10*wrinkle)
    save('orm', np.stack((np.full_like(x, 255), rough, metal), axis=2))


if __name__ == '__main__':
    develop()
    print('Gilding prepared in', TEX)
