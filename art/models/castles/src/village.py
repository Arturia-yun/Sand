"""Four-bay river crossing and timber-framed mill hamlet, in metres."""

import math as m
from random import Random

from kit import beam, box, cone, cyl, mesh, transform

LIME = "stone:baaa8c"
LIGHT = "stone:d9c7a9"
ASHLAR = ["stone:" + c for c in ("c6b597", "ccbb9e", "d5c5aa", "d1bfa3", "bdaa8d")]
BEAM = "wood:503125"
OAK = "wood:775032"
PLANK = "wood:966440"
IRON = "metal:383735"
GLASS = "glass:203234"


def _xprism(x0, x1, yz, material):
    """Solid with a polygonal cross-section on the YZ plane."""
    n = len(yz)
    if sum(y * w - v * z for (y, z), (v, w) in zip(yz, yz[1:] + yz[:1])) < 0:
        yz = yz[::-1]
    verts = [(x, y, z) for x in (x0, x1) for y, z in yz]
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    mesh(verts, faces, material)


def bridge():
    rng = Random(253)
    length = 36.9
    bay = length / 4
    pier = 1.58
    span = (bay - pier) / 2
    bed = -3.6
    rise = 2.87
    with transform(0, -58, 0):
        # A single watertight vault profile per voussoir, ashlar on both faces.
        for i in range(4):
            cy = (i + 0.5) * bay

            def arch(t, extra=0, cy=cy):
                return (cy - (span + extra) * m.cos(t), bed + (rise + extra) * m.sin(t))

            for j in range(21):
                a, b = m.pi * j / 21, m.pi * (j + 1) / 21
                p, q = arch(a), arch(b)
                _xprism(-2.61, 2.61, [p, q, (q[0], -0.22), (p[0], -0.22)], LIME)
                for side in (-1, 1):
                    key = j == 10
                    x = side * (2.77 if key else rng.uniform(2.68, 2.72))
                    w = 0.57 if key else 0.39
                    ring = [
                        arch(a + 0.002, -0.06),
                        arch(b - 0.002, -0.06),
                        arch(b - 0.002, w),
                        arch(a + 0.002, w),
                    ]
                    _xprism(
                        min(side * 2.55, x),
                        max(side * 2.55, x),
                        ring,
                        LIGHT if key else rng.choice(ASHLAR),
                    )
        for i in range(5):
            end = i in (0, 4)
            y = i * bay + (pier / 4 if i == 0 else -pier / 4 if i == 4 else 0)
            depth = pier / 2 if end else pier
            box(0, y, -3.62, 5.22, depth, 6.8, LIME)
            box(0, y, -5.4, 5.44, depth + 0.12, 3.7, LIME)
            box(0, y, -3.64, 5.58, depth + 0.18, 0.2, LIGHT)
            if end:
                continue
            # Angled cutwaters, capped with a small pyramidal coping stone.
            for side in (-1, 1):
                for z, h, r, color in [(-6.9, 4.53, 1.2, LIME), (-2.37, 0.17, 1.26, LIGHT)]:
                    box(2.5 * side, y, z + h / 2, r * m.sqrt(2), r * m.sqrt(2), h, color, m.pi / 4)
                cone(2.5 * side, y, -1.82, 1.25, 0.06, 0.78, "stone:a59379", 4)
                box(side * 2.65, y, -1.18, 0.23, 0.69, 1.94, LIME)
        box(0, length / 2, -0.136, 5.48, length, 0.225, LIGHT)
        # Cobblestones, flanking kerbs and pick-dressed parapet capstones.
        pavers = ["stone:" + s for s in ("a09079", "ab9b84", "b2a18a", "9b8b77", "b7a78f")]
        for i in range(100):
            y = (i + 0.5) * length / 100
            x = -2.3
            while x < 2.28:
                d = min(2.3 - x, rng.uniform(0.42, 0.9))
                box(
                    x + d / 2,
                    y,
                    -0.025 + 0.065 * y / length,
                    d - 0.009,
                    length / 100 - 0.009,
                    0.065,
                    rng.choice(pavers),
                )
                x += d
        for sign in (-1, 1):
            x = 2.51 * sign
            box(x, length / 2, 0.39, 0.41, length, 0.84, LIME)
            box(x * 0.87, length / 2, 0.038, 0.28, length, 0.15, LIGHT)
            for j in range(46):
                box(
                    x, (j + 0.5) * length / 46, 0.88, 0.53, length / 46 - 0.017, 0.19, rng.choice(ASHLAR)
                )
            for j in range(5):
                y = max(0.38, min(j * bay, length - 0.38))
                box(x, y, 0.545, 0.62, 0.65, 1.13, LIME)
                box(x, y, 1.16, 0.78, 0.78, 0.17, LIGHT)
                cone(x, y, 1.34, 0.48, 0.22, 0.2, LIGHT, 4, m.pi / 4)


def _wheel():
    # Twin concentric rims, radial timber spokes, iron tyres and water paddles.
    zc, radius = -1.0, 3.19

    def point(a, r):
        return (m.cos(a) * r, zc + m.sin(a) * r)

    def sector(x, end, a, b, r1, r2, mat):
        _xprism(x, end, [point(a, r1), point(a, r2), point(b, r2), point(b, r1)], mat)

    for x in (5.33, 6.78):
        for j in range(32):
            a, b = j * m.pi / 16, (j + 1) * m.pi / 16
            sector(x - 0.12, x + 0.12, a, b, radius - 0.34, radius, OAK if j % 3 else PLANK)
            sector(x - 0.14, x + 0.14, a, b, radius - 0.02, radius + 0.025, IRON)
            sector(x - 0.13, x + 0.13, a, b, 1.94, 2.05, BEAM)
            if not j % 2:
                p, q = point(a, 0.16), point(a, radius - 0.12)
                beam((x, *p), (x, *q), 0.18, OAK)
                y, z = point(a, radius - 0.18)
                box(x + 0.13, y, z, 0.055, 0.1, 0.1, IRON)
        for j in range(16):
            sector(x - 0.23, x + 0.23, j * m.pi / 8, (j + 1) * m.pi / 8, 0.11, 0.49, OAK)
    for j in range(32):
        a = j * m.pi / 16
        sector(5.15, 6.99, a - 0.025, a + 0.006, 2.92, 3.36, PLANK if j % 2 else OAK)
    _xprism(4.75, 7.2, [point(i * m.pi / 6, 0.23) for i in range(12)], IRON)
    box(7.18, 0, -2.92, 0.54, 0.47, 4, BEAM)
    for sign in (-1, 1):
        beam((7.18, sign * 1.7, -4.5), (7.18, 0, -1.15), 0.24, OAK)
    box(7.18, 0, -0.75, 0.49, 0.62, 0.2, OAK)


def _roof(w, d, eave, rise, palette, rng):
    half = d / 2 + 0.45
    width = w + 0.86
    top = eave + rise
    roof_end = eave - 0.45 * rise / (d / 2)
    rows = round((half**2 + (top - roof_end) ** 2) ** 0.5 / 0.38)
    for s in (1, -1):
        _xprism(
            -width / 2,
            width / 2,
            [(0, top), (s * half, roof_end), (s * half, roof_end - 0.18), (0, top - 0.18)],
            BEAM,
        )
        for j in range(rows):
            a, b = j / rows, (j + 1) / rows
            ya, yb = s * half * a, s * half * b
            za, zb = top + (roof_end - top) * a, top + (roof_end - top) * b
            x = -width / 2
            while x < width / 2 - 0.02:
                span = min(width / 2 - x, rng.uniform(0.25, 0.49))
                _xprism(
                    x,
                    x + span - 0.004,
                    [(ya, za - 0.02), (yb, zb - 0.02), (yb, zb + 0.105), (ya, za + 0.055)],
                    rng.choice(palette),
                )
                x += span
        beam(
            (-width / 2, s * half, roof_end - 0.075), (width / 2, s * half, roof_end - 0.075), 0.17, BEAM
        )
        for side in (-1, 1):
            x = side * (width / 2 - 0.02)
            beam((x, 0, top), (x, s * half, roof_end), 0.15, OAK)
    beam((-width / 2 - 0.05, 0, top + 0.06), (width / 2 + 0.05, 0, top + 0.06), 0.22, palette[0])


def _window(x, z, shutter, boxwood=False):
    box(x, -0.046, z, 0.91, 0.14, 1.2, BEAM)
    box(x, -0.122, z, 0.75, 0.04, 1.04, GLASS)
    box(x, -0.155, z, 0.072, 0.053, 1.05, PLANK)
    box(x, -0.155, z + 0.1, 0.75, 0.055, 0.072, PLANK)
    box(x, -0.12, z - 0.64, 1.07, 0.34, 0.12, OAK)
    if shutter:
        for s in (-1, 1):
            box(x + 0.684 * s, -0.113, z, 0.355, 0.085, 1.1, shutter)
            for t in (-1, 1):
                box(x + 0.684 * s, -0.161, z + t * 0.363, 0.34, 0.037, 0.071, OAK)
    if boxwood:
        box(x, -0.28, z - 0.59, 0.98, 0.24, 0.24, PLANK)
        for j in range(7):
            cyl(x - 0.4 + j * 0.131, -0.29, z - 0.43, 0.12, 0.16, "#596b27", 7)
            cyl(
                x - 0.4 + j * 0.131,
                -0.29,
                z - 0.326 + j % 2 * 0.041,
                0.069,
                0.085,
                "#b8302d" if j % 2 else "#e9b046",
                5,
            )


def _house(w, d, variant, watermill=False):
    rng = Random(42 + variant)
    colors = [
        ("b75636", "974126", "ab482b", "bc5f3b", "a3442a"),
        ("814335", "975039", "8b4232", "a45940", "944634"),
        ("be673b", "ac5232", "c5643a", "b95c34", "c97040"),
    ]
    palette = ["roof:" + color for color in colors[variant % 3]]
    plaster = ("plaster:f2daae", "plaster:e4ca9e", "plaster:ead1b5")[variant % 3]
    shutter = ("wood:41635a", "wood:6e392b", "wood:556952")[variant % 3]
    h = 5.38 if watermill else (4.63 if variant % 2 == 0 else 3.27)
    rise, middle = 0.515 * d, 2.53 if watermill else 2.28
    depth = 4.75 if watermill else 0.66
    box(0, 0, (0.71 - depth) / 2, w + 0.12, d + 0.12, depth + 0.71, "stone:94816c")
    box(0, 0, 0.68, w + 0.21, d + 0.21, 0.17, LIME)
    _xprism(
        -w / 2, w / 2, [(-d / 2, 0.66), (d / 2, 0.66), (d / 2, h), (0, h + rise), (-d / 2, h)], plaster
    )
    for side in range(4):
        a = side * m.pi / 2
        gable = side % 2
        length = d if gable else w
        bays = (3 if watermill else 2) if gable else (5 if watermill else 3)
        step = length / bays
        with transform(0, 0, 0, a), transform(0, -(w if gable else d) / 2, 0):
            for z in [0.8, middle, h - 0.09]:
                box(0, -0.04, z, length + 0.12, 0.15, 0.16, BEAM)
            for j in range(bays + 1):
                x = j * step - length / 2
                box(x, -0.043, (h + 0.7) / 2, 0.17, 0.16, h - 0.7, BEAM)
                if h > 4:
                    for sign in (-1, 1):
                        if 0 <= j + 0.5 * sign <= bays:
                            beam(
                                (x, -0.041, h - 0.76),
                                (x + sign * 0.59, -0.041, h - 0.13),
                                0.138,
                                BEAM,
                            )
            for j in range(bays):
                x = (j + 0.5) * step - length / 2
                if side == 0 and j == bays // 2:
                    box(x, -0.123, 1.02, 1.34, 0.22, 2.08, BEAM)
                    for k in range(6):
                        box(
                            x + (k - 2.5) * 0.182,
                            -0.249,
                            0.96,
                            0.171,
                            0.082,
                            1.89,
                            OAK if k % 2 else PLANK,
                        )
                    for z in (0.33, 1.56):
                        box(x, -0.302, z, 1.11, 0.045, 0.095, IRON)
                    box(x, -0.42, 0.1, 1.58, 0.72, 0.22, LIGHT)
                elif (side + j) % 2 == 0 and not (watermill and side == 1):
                    _window(x, 1.5, None)
                else:
                    beam(
                        (x - step * 0.46, -0.037, 0.83),
                        (x + step * 0.46, -0.037, middle - 0.04),
                        0.14,
                        BEAM,
                    )
                if h > 4:
                    _window(x, (middle + h) / 2, shutter, (side + j) % 3 == 1)
            if gable:
                for sign in (-1, 1):
                    beam((0, -0.048, h + rise), (sign * d / 2, -0.048, h), 0.17, BEAM)
                    box(sign * d * 0.262, -0.052, h + rise * 0.23, 0.139, 0.145, rise * 0.47, BEAM)
                box(0, -0.041, h + rise / 2, 0.16, 0.149, rise, BEAM)
                _window(0, h + 0.82, None)
    _roof(w, d, h, rise, palette, rng)
    x, y = -w * 0.275, d * 0.175
    box(x, y, h + rise - 0.55, 0.79, 0.82, 3.3, "stone:b37d5e")
    box(x, y, h + rise + 1.05, 1.02, 1.06, 0.22, LIME)
    box(x, y, h + rise + 1.17, 0.57, 0.61, 0.05, "#352b27")


def mill():
    _house(10, 7, 0, True)
    _wheel()


def cottage(variant=0):
    _house(7, 5, variant)
