"""Tidewatch. Masonry, timber buildings and colours for a Welsh sea fort."""

import itertools
from math import atan2, cos, hypot, pi, sin, tau
from random import Random

from kit import beam, box, cone, cyl, mesh, transform

FIELD = "stone:b5ae9e"
LOWER = "stone:938f82"
LIME = "stone:d8cfb8"
ASHLAR = "stone:c5beac"
LEDGE = "stone:867e6d"
PALE = "stone:eadfc3"
BLOCKS = [LOWER, "stone:aca394", "stone:c6b8a1", ASHLAR, "stone:9c988a"]
SLATE = "roof:374858"
EDGE = "roof:58616a"
DAUB = "plaster:e7d7b4"
OAK = "wood:533422"
OCHRE = "wood:906240"
IRON = "metal:312e27"
GLASS = "glass:171b1a"
BLACK = "#181813"
RED = "cloth:a4261b"
GOLD = "cloth:ffcb63"
R = Random(932)

# Counterclockwise from the east gate drum. Last element gives parapet height.
TOWERS = [
    (6, -18.2, 4.65, 13.3),
    (17.7, -14.1, 4.25, 10.7),
    (27.3, -2.8, 5, 13.1),
    (20, 12, 4.85, 12.5),
    (0.5, 18.4, 4.2, 10.4),
    (-18, 13.8, 4.25, 11.4),
    (-28, 2.1, 4.85, 13.8),
    (-21.7, -12.4, 4.55, 11.2),
    (-6, -18.2, 4.65, 13.3),
]


def profile(poly, y, d, mat):
    """Extrude an outline in the XZ plane towards the yard."""
    n = len(poly)
    verts = [(u, v, z) for v in [y, y + d] for u, z in poly]
    faces = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, n + i, n + j, j))
    mesh(verts, faces, mat)


def arch(w, h, band, depth, through=False):
    r = w / 2
    top = h - r
    if not through:
        profile(
            [(-r, 0), (r, 0)] + [(r * cos(i * pi / 12), top + r * sin(i * pi / 12)) for i in range(13)],
            -0.039,
            0.1,
            GLASS,
        )
    for s in (-1, 1):
        box(s * (r + band / 2), -0.025, top * 0.5, band, 0.16, top, ASHLAR)
        box(s * (r + band / 2), -0.12, top, band * 1.5, 0.22, band * 0.66, LIME)
    n = 15 if through else 9
    for i in range(n):
        a, b = i * pi / n, (i + 1) * pi / n
        rr = r + band * (1.32 if i == n // 2 else 1)
        profile(
            [(rad * cos(t), top + rad * sin(t)) for rad, t in [(r, a), (rr, a), (rr, b), (r, b)]],
            -0.16 if i == n // 2 else -0.11,
            depth + 0.16,
            LIME if i % 2 == 0 else ASHLAR,
        )
    if not through:
        box(0, -0.077, 0, w + band * 3, 0.34, 0.17, LIME)


def slit(z):
    box(0, -0.032, z, 0.29, 0.09, 1.34, LEDGE)
    box(0, -0.091, z, 0.17, 0.045, 1.21, BLACK)
    box(0, -0.09, z + 0.23, 0.55, 0.038, 0.15, BLACK)
    for s in [-1, 1]:
        box(0, -0.075, z + 0.75 * s, 0.53, 0.25, 0.17, ASHLAR)


def cloth(width, length):
    """A hanging, split-tailed banner with a contrasting cross."""
    box(0, -0.18, 0, width + 0.44, 0.12, 0.12, OAK)
    for s in [-1, 1]:
        box(s * width * 0.39, -0.085, 0, 0.09, 0.32, 0.09, IRON)

    def fabric(u, v, bias):
        return (
            width * (u - 0.5),
            -0.215 + bias + 0.08 * sin(12 * u + v * 3) - 0.18 * v**3,
            -length * v + 0.36 * (1 - abs(2 * u - 1)) * v**6,
        )

    xs = [0, 0.065, 0.16, 0.3, 0.42, 0.5, 0.58, 0.7, 0.84, 0.935, 1]
    ys = [0, 0.14, 0.25, 0.31, 0.37, 0.56, 0.8, 0.92, 1]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            mat = GOLD if i in (0, 9) or (i in (4, 5) and j in range(1, 6)) or j in (2, 3) else RED
            mesh(
                [fabric(xs[u], ys[v], 0) for u, v in [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]],
                [(0, 1, 2, 3)],
                mat,
            )


def flag(scale=1):
    s = scale
    cyl(0, 0, 3.1 * s, 0.093, 7 * s, OCHRE, 10)
    cone(0, 0, 6.85 * s, 0.18, 0, 0.63 * s, "metal:d5a24a", 8)

    def fabric(u, v):
        return (
            u * 5 * s,
            0.44 * sin(9 * u) * s - 0.63 * u,
            (6.4 - 2.55 * v + 0.22 * sin(u * 9) - 0.23 * u) * s,
        )

    for i in range(20):
        for j in range(10):
            mat = GOLD if i in (5, 6) or j in (4, 5) else RED
            mesh(
                [fabric(u / 20, v / 10) for u, v in [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]],
                [(0, 1, 2, 3)],
                mat,
            )


def drum(radius, h):
    r = radius - 0.62
    cone(0, 0, 1.22, radius, r, 3.36, LOWER, 32)
    cyl(0, 0, h / 2 + 1.24, r, h - 3.15, FIELD, 32)
    for z, dr, d, mat in [
        (2.96, 0.16, 0.22, ASHLAR),
        (h - 1.45, 0.09, 0.15, ASHLAR),
        (h - 0.55, 0.48, 0.23, LEDGE),
        (h - 0.28, 0.55, 0.33, ASHLAR),
    ]:
        cyl(0, 0, z, r + dr, d, mat, 32)
    cyl(0, 0, h - 0.11, r + 0.01, 0.16, LOWER, 32)
    n = round((r + 0.18) * pi)
    for i in range(n):
        a = i * tau / n
        with transform(sin(a) * r, -cos(a) * r, h, a):
            box(0, -0.11, 1.13, 1.13, 0.8, 1.02, FIELD)
            box(0, -0.11, 1.63, 1.21, 0.89, 0.16, LIME)
        for b in [a, a + pi / n]:
            with transform(sin(b) * r, -cos(b) * r, h, b):
                box(0, -0.10, 0.29, pi * (r + 0.5) / n + 0.04, 0.82, 0.88, FIELD)
                box(0, -0.10, 0.72, pi * (r + 0.5) / n + 0.05, 0.88, 0.13, ASHLAR)
                box(0, -0.06, -1.03, 0.41, 0.48, 0.73, ASHLAR)
                box(0, -0.18, -0.8, 0.48, 0.63, 0.35, ASHLAR)
    for j, z in enumerate([4.86, h - 3.3] if h > 11 else [h - 3.35]):
        for i in range(8):
            a = (i + j * 0.5) * pi / 4
            with transform(sin(a) * r, -cos(a) * r, 0, a):
                slit(z)
    for _ in range(80):
        a = R.uniform(0, tau)
        with transform(sin(a) * (r - 0.018), -cos(a) * (r - 0.018), R.uniform(3.3, h - 1.7), a):
            box(0, 0, 0, R.uniform(0.3, 0.78), 0.054, 0.26, R.choice(BLOCKS))
    box(-0.83, 0.26, h, 1.68, 1.9, 0.22, OAK)
    for x in [-1.32, -0.33]:
        box(x, 0.28, h + 0.14, 0.14, 1.88, 0.1, IRON)


def curtain(w, h):
    box(0, 0, h / 2 - 0.34, w, 2.5, h + 0.32, FIELD)
    box(0, 0, 0.6, w, 3.16, 2, LOWER)
    box(0, 0, 1.66, w, 3.22, 0.16, ASHLAR)
    box(0, 0, h - 1.04, w, 2.65, 0.22, ASHLAR)
    box(0, -0.95, h - 0.1, w, 0.82, 1.48, FIELD)
    box(0, -0.95, h + 0.6, w, 0.9, 0.18, ASHLAR)
    box(0, 1.08, h - 0.43, w, 0.41, 0.93, FIELD)
    box(0, 1.08, h + 0.04, w, 0.5, 0.12, LIME)
    n = round(w / 2.15)
    for i in range(n):
        x = (i + 0.5) * w / n - w / 2
        box(x, -0.95, h + 1.16, 1.22, 0.84, 1, FIELD)
        box(x, -0.95, h + 1.64, 1.31, 0.96, 0.18, LIME)
        if i % 2 == 0:
            with transform(x, -1.25, 0):
                slit(h - 2.92)
        for side in [-1, 1]:
            box(x + side * 0.41, -1.26, h - 0.93, 0.32, 0.4, 0.62, ASHLAR)
    for i in range(40):
        box(
            R.uniform(-w * 0.5, w * 0.5),
            -1.25,
            R.uniform(1.96, h - 1.34),
            R.uniform(0.4, 0.85),
            0.06,
            0.3,
            R.choice(BLOCKS),
        )


def gate():
    with transform(0, -22, 0.1):
        w, h, d = 4.22, 6.55, 7.75
        arch(w, h, 0.55, d, True)
        for sign in [-1, 1]:
            box(sign * (w / 2 + 1.55), d * 0.5, 5.73, 3.1, d, 11.46, FIELD)
            for j in range(10):
                box(
                    sign * (w / 2 + 0.28),
                    -0.04,
                    0.24 + 0.445 * j,
                    0.61,
                    0.26,
                    0.42,
                    LIME if j % 2 == 0 else ASHLAR,
                )
        for j in range(24):
            x = (-0.5 + (j + 0.5) / 24) * w
            z = h - w / 2 + ((w / 2) ** 2 - x * x) ** 0.5
            box(x, d * 0.5 + 0.11, (11.5 + z) / 2 - 0.05, w / 24, d, 11.6 - z, FIELD)
        box(0, d * 0.5, 9.24, 9, d, 4.68, FIELD)
        box(0, d * 0.5, 11.5, 9.44, d + 0.44, 0.33, LIME)
        for y in [0.1, d - 0.1]:
            box(0, y, 12, 9.2, 0.76, 0.72, FIELD)
            for i in range(-2, 3):
                box(1.95 * i, y, 12.71, 1.12, 0.8, 1, FIELD)
                box(1.95 * i, y, 13.2, 1.22, 0.88, 0.14, LIME)
        for x in [-2.6, 2.6]:
            with transform(x, 0, 0):
                slit(9.35)
        with transform(0, -0.24, 11.1):
            cloth(2.15, 3.36)
        for i in range(-5, 6):
            box(i * 0.378, 0.39, 5.95 + 0.2 * R.random(), 0.14, 0.16, 1.78, OAK)
        box(0, 0.38, 5.48, 4.04, 0.17, 0.16, IRON)


def parapet(w, d, z, count, size=1.0):
    for i, span in enumerate([w, d, w, d]):
        with transform(0, 0, z, i * pi / 2):
            offset = -(d if i % 2 == 0 else w) / 2 + 0.34
            box(0, offset, 0.34 * size, span, 0.7, 0.71 * size, ASHLAR)
            box(0, offset, 0.68 * size, span, 0.79, 0.11 * size, LIME)
            n = count if i % 2 == 0 else max(1, round(count * d / w))
            for j in range(n):
                x = ((j + 0.5) / n - 0.5) * span
                box(x, offset, 1.16 * size, span / n * 0.59, 0.74, 0.96 * size, ASHLAR)
                box(x, offset, 1.66 * size, span / n * 0.65, 0.82, 0.14 * size, LIME)


def gable(w, d, h, rise, mat, roof=SLATE):
    """A true gabled roof with ridge, shadow boards and coursed slate."""
    with transform(0, 0, h, pi / 2):
        profile([(-d / 2, 0), (d / 2, 0), (0, rise)], -w / 2, w, mat)
        half = d * 0.5 + 0.42
        fall = rise / (d * 0.5)
        for sign in [-1, 1]:
            x = sign * half
            z = rise - fall * half
            pts = [(0, rise), (x, z), (x, z + 0.25), (0, rise + 0.25)]
            profile(pts[::sign], -w / 2 - 0.27, w + 0.54, roof)
            box(x, 0, z, w * 0.008 + 0.09, w + 0.71, 0.26, OAK)
            for y in [-w / 2 - 0.3, w / 2 + 0.3]:
                beam((0, y, rise + 0.23), (x, y, z + 0.21), 0.15, EDGE)
            for i in range(1, int(half / 0.4) + 1):
                b = i * 0.39
                box(sign * b, 0, rise + 0.242 - b * fall, 0.065, w + 0.52, 0.072, EDGE)
        box(0, 0, rise + 0.22, 0.33, w + 0.74, 0.3, EDGE)


def paired_window():
    arch(2.05, 3.0, 0.255, 0.2)
    box(0, -0.083, 1.02, 0.17, 0.16, 2.15, ASHLAR)
    box(0, -0.12, 1.84, 0.37, 0.17, 0.18, LIME)
    box(0, -0.05, 1.03, 2, 0.13, 0.085, OCHRE)
    for s in [-1, 1]:
        box(s * 0.55, -0.05, 0.94, 0.079, 0.1, 1.91, OCHRE)
        for i in range(6):
            a, b = i * pi / 6, (i + 1) * pi / 6
            beam(
                (s * 0.53 + 0.475 * cos(a), -0.109, 1.93 + 0.475 * sin(a)),
                (s * 0.53 + 0.475 * cos(b), -0.109, 1.93 + 0.475 * sin(b)),
                0.14,
                ASHLAR,
            )


def corner_turret(h):
    box(0, 0, h * 0.5 - 0.2, 3.52, 3.52, h + 0.38, ASHLAR)
    box(0, 0, 1.49, 4.21, 4.21, 3.56, LOWER)
    for z in [3.44, 11.2, 17.52, 23.84, h - 1.1]:
        box(0, 0, z, 3.98, 3.98, 0.28, LIME)
    for a in [0, pi / 2, pi, 3 * pi / 2]:
        with transform(0, 0, 0, a):
            for i in range(44):
                box(
                    -1.54,
                    -1.62,
                    3.89 + 0.54 * i,
                    0.7 if i % 2 else 0.48,
                    0.39,
                    0.49,
                    LIME if i % 2 else "stone:d4c6ac",
                )
            with transform(0, -1.76, 0):
                for z in [7.55, 14.05, 20.53, h - 2.85]:
                    slit(z)
                for x in [-1.35, -0.44, 0.44, 1.35]:
                    box(x, -0.065, h - 0.65, 0.41, 0.38, 0.63, ASHLAR)
                    box(x, -0.21, h - 0.48, 0.43, 0.5, 0.24, LIME)
    box(0, 0, h - 0.14, 4.31, 4.31, 0.33, ASHLAR)
    parapet(4.26, 4.26, h, 3, 0.88)


def keep():
    w, d, h = 16.5, 13.3, 24.55
    box(0, 0, h / 2 - 0.24, w, d, h + 0.4, "stone:c9c0aa")
    box(0, 0, 1.46, w + 0.88, d + 0.88, 3.86, LOWER)
    box(0, 0, 3.43, w + 1.02, d + 1.02, 0.27, LIME)
    for z in [11.21, 17.52, 23.84, 24.41]:
        box(0, 0, z, w + 0.37, d + 0.37, 0.23, LIME)
    for i in range(4):
        length = d if i % 2 else w
        offset = -(w if i % 2 else d) / 2
        with transform(0, 0, 0, i * pi / 2), transform(0, offset, 0):
            for j in range(96):
                box(
                    R.uniform(-length * 0.45, length * 0.45),
                    0.008,
                    3.84 + 0.4 * R.randrange(49),
                    R.uniform(0.5, 1.22),
                    0.065,
                    0.36,
                    R.choice([FIELD, LIME, ASHLAR]),
                )
            bays = 2 if i % 2 else 3
            pitch = (length - 3.5) / bays
            for j in range(bays - 1):
                x = (j + 1 - bays / 2) * pitch
                box(x, -0.25, 12.12, 0.82, 0.55, 24.5, ASHLAR)
                box(x, -0.33, 3.29, 1.03, 0.81, 6.68, FIELD)
                for z in [6.6, 11.21, 17.52, 23.84]:
                    box(x, -0.36, z, 1.05, 0.74, 0.24, LIME)
            for j in range(bays):
                x = (j + 0.5 - bays / 2) * pitch
                if i == 0 and j == 1:
                    with transform(0, -0.26, 23.78):
                        cloth(2.72, 6.35)
                    with transform(0, 0, 8.54):
                        arch(1.28, 2, 0.2, 0.2)
                else:
                    with transform(x, 0, 0):
                        slit(8.71)
                        with transform(0, 0, 19.23):
                            paired_window()
                with transform(x, 0, 13.13):
                    arch(1.03, 2.08, 0.23, 0.22)
            for j in range(10):
                box((j - 4.5) * length / 10, -0.09, 23.73, 0.37, 0.46, 0.83, ASHLAR)
    parapet(w, d, h, 8)
    gable(10.55, 7, 24.55, 2.19, ASHLAR)
    for x in (-3.87, 3.87):
        box(x, 0.78, 26.5, 1.21, 0.81, 3.81, ASHLAR)
        box(x, 0.78, 28.33, 1.46, 1.03, 0.19, LIME)
        for dx in [-0.32, 0.32]:
            cyl(x + dx, 0.78, 28.64, 0.24, 0.52, LEDGE, 10)
            cyl(x + dx, 0.78, 28.89, 0.16, 0.04, BLACK, 10)
    for s in [-1, 1]:
        for t in [-1, 1]:
            with transform(s * 7.62, t * 6.01, 0):
                height = 30.5 if s == -1 and t == 1 else 28.45
                corner_turret(height)
                if height > 30:
                    with transform(0, 0, height):
                        flag(1.19)
    # Arched forebuilding and a narrow flight of defended steps.
    with transform(0, -d / 2, 0):
        box(0, -1.16, 3.83, 4.35, 2.42, 7.92, ASHLAR)
        box(0, -1.18, 7.73, 4.64, 2.51, 0.28, LIME)
        with transform(0, -1.19, 7.81):
            parapet(4.4, 2.54, 0, 3, 0.72)
        with transform(0, -2.39, 3.24):
            arch(2.1, 3.49, 0.34, 0.14)
            for i in range(12):
                x = (i - 5.5) * 0.166
                z = 2.38 + (1.03**2 - x * x) ** 0.5
                box(x, -0.065, z / 2, 0.149, 0.061, z, OAK if i % 2 else "wood:613f26")
            for z in [0.49, 2.31]:
                box(0, -0.099, z, 2, 0.08, 0.15, IRON)
        for i in range(14):
            z = 3.27 - 0.228 * i
            box(0, -2.55 - i * 0.33, z / 2, 2.86, 0.36, z, FIELD)
            box(0, -2.55 - i * 0.33, z, 2.99, 0.36, 0.09, LIME)
        for s in [-1, 1]:
            beam((s * 1.39, -2.4, 3.75), (s * 1.39, -7.19, 0.58), 0.36, ASHLAR)


def hall(w, d, h, rise):
    box(0, 0, 1.66, w, d, 3.91, FIELD)
    box(0, 0, 3.61, w + 0.27, d + 0.27, 0.24, LIME)
    box(0, 0, (h + 3.63) / 2, w, d, h - 3.58, DAUB)
    gable(w, d, h, rise, DAUB)
    if w > 13:
        for x in [-3.52, 0, 3.52]:
            with transform(x, -d / 2 + 0.35, h):
                box(0, 1, 0.992, 1.76, 2, 2.06, DAUB)
                box(0, -0.05, 1.32, 0.98, 0.14, 1.12, GLASS)
                box(0, -0.13, 1.32, 0.115, 0.12, 1.13, OAK)
                box(0, -0.1, 0.79, 1.4, 0.24, 0.12, OAK)
                for sign in [-1, 1]:
                    box(sign * 0.78, -0.04, 1.16, 0.16, 0.19, 1.68, OAK)
                with transform(0, 1.27, 0, pi / 2):
                    gable(2.64, 1.82, 2, 0.95, DAUB)
    for i in range(4):
        extent = d if i % 2 else w
        with transform(0, 0, 0, i * pi / 2), transform(0, -(w if i % 2 else d) * 0.5, 0):
            for z in [3.75, h - 0.06]:
                box(0, 0, z, extent + 0.18, 0.19, 0.17, OAK)
            n = round(extent / 2.45)
            for j in range(n + 1):
                x = (j / n - 0.5) * extent
                box(x, -0.037, (h + 3.68) / 2, 0.18, 0.17, h - 3.62, OAK)
                if j == n:
                    continue
                with transform(x + extent / n / 2, 0, 0):
                    if j == 0 or j == n - 1:
                        for side in [-1, 1]:
                            beam(
                                (-side * extent / n * 0.47, -0.056, 3.8),
                                (side * extent / n * 0.47, -0.056, h - 0.1),
                                0.13,
                                OAK,
                            )
                    else:
                        box(0, -0.06, (h + 3.77) / 2, 0.88, 0.09, 1.51, GLASS)
                        box(0, -0.114, (h + 3.77) / 2, 0.09, 0.08, 1.55, OAK)
                        box(0, -0.11, (h + 3.77) / 2 - 0.76, 1.16, 0.24, 0.16, OAK)
                    if j == n // 2 and not i % 2:
                        arch(1.52, 2.87, 0.24, 0.14)
                    else:
                        slit(1.98)
            if i % 2:
                beam((0, 0, h), (0, 0, h + rise), 0.2, OAK)
                for s in [-1, 1]:
                    beam((s * d * 0.47, 0, h), (0, 0, h + rise), 0.21, OAK)
                    beam((0, 0, h), (s * d * 0.25, 0, h + rise * 0.5), 0.16, OAK)
    for s in [-1, 1]:
        x = s * w * 0.36
        box(x, 0.38, h + rise * 0.56, 1.11, 0.93, rise + 2.5, ASHLAR)
        box(x, 0.38, h + rise * 1.06 + 1.2, 1.36, 1.12, 0.21, LIME)
        box(x, 0.38, h + rise * 1.06 + 1.32, 0.77, 0.61, 0.07, BLACK)


def well():
    cyl(0, 0, 0.18, 1.81, 0.27, ASHLAR, 20)
    cyl(0, 0, 0.42, 1.14, 0.28, GLASS, 20)
    for j in [0, 1, 2]:
        for i in range(14):
            a = tau / 14 * (i + 0.5 * (j % 2))
            box(
                1.23 * sin(a),
                -1.23 * cos(a),
                0.46 + 0.32 * j,
                0.57,
                0.39,
                0.31,
                LIME if j == 2 else R.choice(BLOCKS),
                a,
            )
    for s in [-1, 1]:
        box(s * 1.25, 0, 1.81, 0.18, 0.19, 3.31, OAK)
    beam((-1.6, 0, 2.58), (1.59, 0, 2.58), 0.23, OCHRE)
    beam((1.56, 0, 2.58), (1.56, 0, 2.11), 0.12, IRON)
    gable(2.84, 1.78, 3.26, 0.91, OCHRE, EDGE)


def barrel(x, y):
    cone(x, y, 0.37, 0.38, 0.46, 0.67, OCHRE, 12)
    cone(x, y, 1.02, 0.46, 0.38, 0.66, OAK, 12)
    for z in [0.24, 0.73, 1.18]:
        cyl(x, y, z, 0.466 if z == 0.73 else 0.424, 0.09, IRON, 12)
    cyl(x, y, 1.36, 0.34, 0.07, OCHRE, 12)


def yard():
    footprint = [(x, y, 0.049) for x, y, r, h in TOWERS]
    mesh(footprint, [tuple(range(len(footprint)))], "stone:a3957f")
    # Paving through the gate, then a gentle bend west to the keep.
    box(0, -17.5, 0.04, 4.24, 9, 0.093, "stone:b5a386")
    path = [(0, -13), (0, -11), (-1.8, -8.5), (-3.8, -8), (-6.25, -8), (-6.25, -10.0)]
    for i, ((x, y), (xx, yy)) in enumerate(itertools.pairwise(path)):
        a = atan2(yy - y, xx - x)
        box(
            (x + xx) * 0.5,
            (y + yy) * 0.5,
            0.062 + i * 0.002,
            hypot(xx - x, yy - y) + 0.12,
            3.7,
            0.044,
            "stone:b5a386",
            a,
        )
        cyl(x, y, 0.064 + i * 0.002, 1.85, 0.046, "stone:b5a386", 16)
    for y in range(12):
        for x in [-1, 1]:
            box(1.83 * x, -21.63 + 0.74 * y, 0.1, 0.34, 0.71, 0.09, ASHLAR)
    # Small stables along the western curtain, great hall beside the eastern wall.
    with transform(-20, 0.15, 0, pi / 2):
        hall(11.2, 5.2, 5.98, 2.31)
    with transform(12.15, 4.71, 0, -0.235):
        hall(15.4, 7.46, 7.34, 4.23)
    with transform(5.6, -4.9, 0, -0.25):
        well()
    # Covered lean-to with stores and trestles in the eastern yard.
    with transform(16.7, -5.67, 0, 0.53):
        for x in [-3.4, 0, 3.4]:
            for s in [-1, 1]:
                box(x, s * 1.53, 1.64, 0.23, 0.23, 3.24, OAK)
                beam((x, s * 1.53, 2.09), (x, s * 0.44, 3.21), 0.14, OCHRE)
            beam((x, -1.6, 3.14), (x, 1.6, 3.14), 0.21, OAK)
        gable(7.22, 3.56, 3.23, 1.43, OAK, "roof:846149")
        for i in range(5):
            barrel(-2.79 + i * 1.11, -0.58)
        for x, y in [(2.4, -2.4), (1.5, -2.9), (3.7, -2.2)]:
            barrel(x, y)
    for x, y in [(-17, -3.4), (-16, -3.65), (-16.2, -4.77), (21.92, 3.9)]:
        barrel(x, y)


def build():
    R.seed(932)
    yard()
    for i, ((x, y, r, h), (xx, yy, rr, hh)) in enumerate(itertools.pairwise(TOWERS)):
        a = atan2(yy - y, xx - x)
        with transform((x + xx) / 2, (y + yy) / 2, 0, a):
            curtain(hypot(xx - x, yy - y), [8.03, 8.15, 8.75, 8.28, 8.28, 8.7, 8.43, 8.03][i])
    for i, (x, y, r, h) in enumerate(TOWERS):
        with transform(x, y, 0):
            drum(r, h)
            if i in [0, 8, 2, 6]:
                a = {0: 0.22, 8: -0.22, 2: 1.05, 6: -0.82}[i]
                with transform(sin(a) * (r - 0.52), -cos(a) * (r - 0.52), h - 1.15, a):
                    cloth(1.62, 4.74)
            if i == 2:
                with transform(0, 0, h):
                    flag(0.88)
    gate()
    with transform(-6.25, 4.24, 0):
        keep()
