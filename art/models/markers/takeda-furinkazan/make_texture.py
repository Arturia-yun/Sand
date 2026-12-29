"""Paint an interpretation of the Unpōji Sonshi banner without photographs.

Run with Python 3, Pillow, NumPy, and a Kai-style OpenType or TrueType font.
"""

import argparse
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


WIDTH, HEIGHT = 768, 2940
ROWS = [281, 654, 1028, 1401, 1775, 2149, 2522]
SEED = 1561
COLUMNS = (
    (210, '掠如火不動如山', [
        (294, 300, 3, 4, -3), (293, 248, -11, -13, -1),
        (294, 314, -12, -5, 3), (260, 278, -8, -2, -6),
        (291, 312, -1, 3, 1), (286, 253, -7, 15, -4),
        (290, 260, 1, -6, 1),
    ]),
    (558, '疾如風徐如林侵', [
        (279, 306, 0, 1, -3), (282, 249, -2, 6, 4),
        (285, 306, 8, 3, -3), (288, 313, -2, 1, 2),
        (276, 253, -5, 8, -4), (300, 315, -6, 6, 1),
        (301, 308, -7, -10, -3),
    ]),
)


def noise(rng, size, cells):
    """Bicubic field for pigment blooms and dye variation."""
    arr = rng.integers(11, 245, (cells[1], cells[0]), dtype=np.uint8)
    image = Image.fromarray(arr).resize(size, Image.Resampling.BICUBIC)
    return np.asarray(image, dtype=np.float32) / 255.0 - 0.5


def brush_shape(letter, font, width, height, angle, rng):
    canvas = Image.new('L', (680, 720))
    ImageDraw.Draw(canvas).text((48, 16), letter, font=font, fill=255, stroke_width=2)
    box = canvas.getbbox()
    if box is None:
        raise ValueError(f'No outline for {letter!r}')
    glyph = canvas.crop(box).resize((width, height), Image.Resampling.LANCZOS)
    glyph = glyph.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    glyph = Image.fromarray(np.pad(np.asarray(glyph), 12, constant_values=0))
    w, h = glyph.size
    gy, gx = np.mgrid[:h, :w].astype(np.float32)
    broad = noise(rng, glyph.size, (6, 7))
    fine = noise(rng, glyph.size, (23, 22))
    sx = gx + 8.5 * broad + 3.2 * fine + 4.5 * np.sin(5.5 * gy / h + 1.2)
    sy = gy + 8.0 * fine + 6.5 * broad + 4.8 * np.sin(5.5 * gx / w - 0.5)
    x1 = np.clip(sx.astype(int), 0, w - 2)
    y1 = np.clip(sy.astype(int), 0, h - 2)
    fx = np.clip(sx - x1, 0, 1)
    fy = np.clip(sy - y1, 0, 1)
    bits = np.asarray(glyph, dtype=np.float32)
    mask = (1 - fy) * ((1 - fx) * bits[y1, x1] + fx * bits[y1, x1 + 1])
    mask += fy * ((1 - fx) * bits[y1 + 1, x1] + fx * bits[y1 + 1, x1 + 1])
    return Image.fromarray(np.uint8(np.clip(mask, 0, 255)))


def letter_mask(font, rng):
    mask = Image.new('L', (WIDTH, HEIGHT))
    for x, letters, order in COLUMNS:
        for y, letter, (w, h, a, b, angle) in zip(ROWS, letters, order):
            tile = brush_shape(letter, font, w, h, angle, rng)
            mask.paste(tile, (x + a - tile.width // 2, y + b - tile.height // 2))
    return mask


def paint(font_path):
    rng = np.random.default_rng(SEED)
    size = (WIDTH, HEIGHT)
    font = ImageFont.truetype(str(font_path), 540)
    alpha_image = letter_mask(font, rng)
    alpha = np.asarray(alpha_image, dtype=np.float32) / 255
    alpha_inner = np.asarray(alpha_image.filter(ImageFilter.MinFilter(7)), dtype=np.float32) / 255

    x = np.arange(WIDTH, dtype=np.float32)[None, :]
    y = np.arange(HEIGHT, dtype=np.float32)[:, None]
    warp_amp = rng.normal(0.65, 0.12, (1, WIDTH)).astype(np.float32)
    weft_amp = rng.normal(0.62, 0.11, (HEIGHT, 1)).astype(np.float32)
    cross = (np.cos(np.pi * x / 2) + np.cos(np.pi * y / 2)) / 2
    warp = np.sin(x * 1.83 + y * .008) * warp_amp
    weft = np.sin(y * 2.08 - x * .009) * weft_amp
    alternating = np.cos((x + y) * np.pi / 2) * cross
    thread = 1.40 * (warp + weft) + 1.6 * alternating
    thread += rng.normal(0, .68, (HEIGHT, WIDTH)).astype(np.float32)

    slow = noise(rng, size, (8, 18))
    mottle = noise(rng, size, (44, 174))
    variation = noise(rng, size, (180, 620))
    folds = 0.8 * np.cos((x + 17 * np.sin(y / 407)) * 0.032)
    # Three subtle widths of silk with hand-sewn joining lines.
    join_one = x - (WIDTH / 3 + 1.3 * np.sin(y / 181) + .7 * np.sin(y / 29))
    join_two = x - (2 * WIDTH / 3 + 1.1 * np.sin(y / 133) + .8 * np.sin(y / 34))
    joins = sum(-2.7 * np.exp(-(d / 1.4)**2) + 2.2 * np.exp(-((d - 2.3) / 1.1)**2) for d in (join_one, join_two))
    stitch = (np.sin(y / 1.55) > .49).astype(np.float32)
    joins += stitch * sum(1.9 * np.exp(-((d + 2.6) / .8)**2) for d in (join_one, join_two))
    panel = np.where(join_one < 0, -.9, np.where(join_two < 0, .9, -0.25))
    edge = np.minimum(np.minimum(x, WIDTH - 1 - x), np.minimum(y, HEIGHT - 1 - y))
    dye = 6.7 * slow + 4.1 * mottle + 2.1 * variation + thread + joins + panel + folds
    dye += 2.0 * np.exp(-edge / 12)
    dye_tint = 5.7 * slow + 3.8 * panel / 4
    cloth = np.stack((24 + dye + .37 * dye_tint, 34 + dye + dye_tint * .34,
                      49 + dye + 0.8 * dye_tint), axis=-1)

    # Granules, partly absorbed paint and restrained wear at the brush edges.
    dust = noise(rng, size, (286, 1080))
    antique = 18.0 * noise(rng, size, (58, 186)) + 13.6 * variation + 8.6 * mottle
    bristle = 4.5 * np.sin(.22 * x + .72 * y + 2.1 * mottle) * (0.57 + dust)
    hue = 29 * slow + 11 * mottle
    chalk = 15.0 * dust + antique + 1.45 * thread + bristle
    pigment = np.stack((217 + chalk + .27 * hue, 174 + chalk + .55 * hue,
                        96 + chalk + hue), axis=-1)
    pores = np.clip(np.maximum(0, -dust - .18) * .39 + np.maximum(0, -variation - .19) * .23, 0, .20)
    edge_wear = (alpha - alpha_inner) * np.clip((0.3 + dust * .19 + variation) * .20, 0, .25)
    coat = np.clip(alpha * (0.98 - pores) - edge_wear, 0, 1)[..., None]
    rgb = np.uint8(np.clip(cloth * (1 - coat) + pigment * coat + .5, 0, 255))
    return Image.fromarray(rgb)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    windows_font = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / 'simkai.ttf'
    parser.add_argument('--font', type=Path, default=windows_font)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('flag_texture.png'))
    parser.add_argument('--proxy', action='store_true', help='Also write a 384-pixel wide flag_proxy.png.')
    args = parser.parse_args()
    painted = paint(args.font)
    painted.save(args.output, optimize=True)
    if args.proxy:
        proxy = painted.resize((384, 1470), Image.Resampling.LANCZOS)
        proxy.save(args.output.with_name('flag_proxy.png'), optimize=True)


if __name__ == '__main__':
    main()
