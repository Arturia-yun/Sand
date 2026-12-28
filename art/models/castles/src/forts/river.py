"""A Loire-inspired fortified residence. Local courtyard datum is z = 0."""

import math as m
from random import Random

from kit import beam, box, cone, cyl, mesh, transform

pi = m.pi
chalk = "stone:eddbb6"
wall = "stone:d8c399"
base = "stone:a39379"
shadow = "stone:776454"
wood = "wood:65402c"
dark = "wood:342825"
glass = "glass:192639"
gold = "metal:e7af47"
slate = ["roof:334f71", "roof:344e6b", "roof:345274", "roof:3a5678"]
lead = "metal:263c58"
blocks = ["stone:c4af8d", "stone:e1cda8", "stone:d4bb8f", "stone:ceb790"]
blue = "cloth:234ea3"
rng = Random(342)


def face(poly, y, depth, mat):
    # Extrude a CCW profile in XZ, from the facade inwards.
    n = len(poly)
    verts = [(x, j, z) for j in (y, y + depth) for x, z in poly]
    fs = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        fs.append((i, i + n, j + n, j))
    mesh(verts, fs, mat)


def arc(r, i, n, z):
    a = i * pi / n
    return r * m.cos(a), z + r * m.sin(a)


def opening(width, h, thick, fill, mullion=False):
    r = width / 2
    z = h - r
    n = 9 if width > 1.5 else 5
    if fill:
        face([(-r, 0), (r, 0)] + [arc(r, i, n, z) for i in range(n + 1)], -0.085, 0.18, fill)
    for sign in (-1, 1):
        box(sign * (r + thick / 2), -0.05, z / 2, thick, thick * 1.6, z, chalk)
        box(sign * (r + thick / 2), -0.08, z, thick * 1.4, thick * 1.8, thick * 0.8, chalk)
    for i in range(n):
        key = i == n // 2
        size = thick * (1.36 if key else 1)
        face(
            [arc(r, i, n, z), arc(r + size, i, n, z), arc(r + size, i + 1, n, z), arc(r, i + 1, n, z)],
            -size * 0.98,
            size * 1.6,
            chalk if i % 2 == 0 else wall,
        )
    if mullion:
        box(0, -0.11, h / 2, 0.095, 0.12, h, wall)
        box(0, -0.11, z * 0.68, width, 0.12, 0.105, wall)
        box(0, -0.12, -0.07, width + 2 * thick + 0.18, 0.45, 0.16, chalk)


def pennant(x, y, z, length):
    cyl(x, y, z + 1.35, 0.076, 3.7, gold, 10)
    cone(x, y, z + 3.34, 0.18, 0, 0.55, gold, 8)
    verts = []
    for i in range(13):
        t = i / 12
        for h in (0, 1):
            verts.append(
                (
                    x + length * t,
                    y - 0.2 * length * t + 0.32 * m.sin(10 * t + h * 0.6),
                    z + 2.99 - 0.35 * t + 0.11 * m.sin(8 * t) - h * (1.76 - 1.16 * t),
                )
            )
    for i in range(0, 24, 2):
        mesh(verts[i : i + 4], [(0, 1, 3, 2)], gold if i in (2, 20) else blue)


def cone_roof(z, r, h, flag):
    # The lower flare and overlapping courses break the silhouette in raking light.
    n = 40 if r > 5 else 28
    cone(0, 0, z + 0.08, r + 0.24, r, 0.26, lead, n)

    def radius(t):
        return 0.11 + (r - 0.11) * (1 - t) * (1 - 0.12 * (1 - m.exp(-22 * t)))

    count = round(h / 0.44)
    for row in range(count):
        t, u = row / count, (row + 1) / count
        cone(
            0,
            0,
            z + h * (t + u) / 2,
            radius(t) + 0.06,
            radius(u),
            h / count + 0.018,
            rng.choice(slate),
            n,
        )
    for i in range(8):
        with transform(0, 0, z, i * pi / 4):
            for t, u in [(0, 0.045), (0.045, 0.12), (0.12, 0.24), (0.24, 1)]:
                beam((radius(t) + 0.055, 0, t * h), (radius(u) + 0.055, 0, u * h), 0.075, lead)
    cone(0, 0, z + h - 0.06, 0.39, 0.11, 0.98, lead, 16)
    cyl(0, 0, z + h + 0.35, 0.19, 0.28, gold, 12)
    if flag:
        pennant(0, 0, z + h + 0.4, 4.8)
    else:
        cone(0, 0, z + h + 0.92, 0.13, 0, 1.16, gold, 10)


def tower(x, y, r, h, cap, flag=False):
    with transform(x, y, 0):
        wide = r > 4
        n = 40 if wide else 32
        cyl(0, 0, h / 2, r, h, wall, n)
        cone(0, 0, 1.18, r + 0.55, r + 0.06, 3.18, base, n)
        cyl(0, 0, 2.78, r + 0.16, 0.23, chalk, n)
        # Irregular ashlar repairs near the foot, below the sill lines.
        for i in range(n):
            a = (i + 0.5) * 2 * pi / n
            with transform(0, 0, 0, a):
                for k in rng.sample(range(int((h - 5) / 0.39)), 3):
                    box(
                        0,
                        -r + 0.035,
                        3.2 + k * 0.39,
                        r * pi * 1.82 / n,
                        0.105,
                        0.355,
                        rng.choice(blocks),
                    )
        courses = [(3.62, 0.41, 1.45), (h - 4.47, 1.03 if wide else 0.74, 2.32)]
        if h >= 15:
            courses.insert(1, ((h - 1) * 0.5, 0.76, 1.88))
        if h > 20:
            courses[1] = (7.86, 0.76, 1.84)
            courses.insert(2, (12.36, 0.9, 2.14))
        for z, w, ht in courses:
            slit = w < 0.5
            if not slit:
                cyl(0, 0, z - 0.37, r + 0.12, 0.17, chalk, n)
            count = 10 if wide else 8
            for i in range(count):
                with transform(0, 0, z, i * 2 * pi / count), transform(0, -r, 0):
                    if slit:
                        box(0, -0.015, ht / 2, w, 0.1, ht, dark)
                        box(0, -0.02, ht * 0.65, w * 1.68, 0.12, 0.18, dark)
                    else:
                        opening(w, ht, 0.144, glass, wide)
        for i in range(n // 2):
            with transform(0, 0, h, i * 4 * pi / n):
                box(0, -r, -1.06, 0.41, 0.42, 0.8, chalk)
                box(0, -r - 0.1, -0.81, 0.54, 0.57, 0.42, wall)
        for offset, dr, height, mat in (
            (-1.51, 0.11, 0.16, chalk),
            (-0.61, 0.42, 0.22, chalk),
            (-0.31, 0.35, 0.53, wall),
            (-0.08, 0.48, 0.18, chalk),
        ):
            cyl(0, 0, h + offset, r + dr, height, mat, n)
        cone_roof(h, r + 0.78, cap, flag)


def hip(x, y, z, w, d, h, inset):
    def ring(t, e):
        a, b = w / 2 - inset * t + e, max(0.03, d / 2 * (1 - t)) + e
        return [(x + a * i, y + b * j, z + t * h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    count = round(h / 0.43)
    box(x, y, z - 0.09, w, d, 0.23, lead)
    for i in range(count):
        mesh(
            ring(i / count, 0.08) + ring((i + 1) / count, 0),
            [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            rng.choice(slate),
        )
    for p, q in zip(ring(0, 0.075), ring(1, 0.075)):
        beam(p, q, 0.18, lead)
    box(x, y, z + h, w - 2 * inset + 0.28, 0.32, 0.32, lead)


def dormer(x, y, z, s):
    with transform(x, y, z):
        box(0, 1.64, 1.22 * s, 2.4 * s, 3.28, 2.72 * s, wall)
        box(0, -0.08, 0.08, 2.87 * s, 0.45, 0.26, chalk)
        face([(-1.2 * s, 2.54 * s), (1.2 * s, 2.54 * s), (0, 4.36 * s)], -0.02, 3.6, chalk)
        for a in (-1, 1):
            box(a * 1.03 * s, -0.12, 1.45 * s, 0.22, 0.29, 2.5 * s, chalk)
            beam((a * 1.43 * s, -0.17, 2.48 * s), (0, -0.17, 4.52 * s), 0.28, chalk)
            face(
                [(a * 1.43 * s, 2.48 * s), (0, 4.52 * s), (0, 4.75 * s), (a * 1.43 * s, 2.71 * s)][::-a],
                -0.12,
                4,
                slate[0],
            )
        with transform(0, -0.025, 0.45 * s):
            opening(1.22 * s, 1.94 * s, 0.15, glass, True)
        box(0, -0.066, 3.19 * s, 0.44 * s, 0.12, 0.44 * s, dark)
        cone(0, -0.15, 4.8 * s, 0.18, 0.032, 0.97, chalk, 8)


def residence():
    box(0, 11.8, 10.5, 43, 14.4, 21, wall)
    for z, h, over, mat in [
        (1, 2, 0.3, base),
        (2, 0.24, 0.4, chalk),
        (7.46, 0.23, 0.26, chalk),
        (13.3, 0.25, 0.26, chalk),
        (19.75, 0.24, 0.24, chalk),
        (20.64, 0.37, 0.45, chalk),
    ]:
        box(0, 11.8, z, 43 + over * 2, 14.4 + over * 2, h, mat)
    for side in (-1, 1):
        with transform(0, 11.8, 0, 0 if side == -1 else pi):
            for i in range(-4, 5):
                x = i * 4.6
                for j, z in enumerate((2.72, 8.5, 14.33)):
                    with transform(x, -7.2, z):
                        if i == j == 0:
                            with transform(0, 0, -1.62):
                                opening(3.05, 4.94, 0.46, wood)
                                box(0, -0.13, 2.23, 0.12, 0.16, 4.4, dark)
                                for k in (1, 2.85):
                                    box(0, -0.14, k, 2.98, 0.17, 0.14, dark)
                            for k in range(6):
                                box(
                                    0,
                                    -0.37 - k * 0.39,
                                    -2.2 - 0.09 * k,
                                    4.5 + 0.27 * k,
                                    0.63,
                                    1.18 - 0.18 * k,
                                    chalk,
                                )
                        else:
                            opening(1.66, 3.76 if j else 3.08, 0.23, glass, True)
                            box(0, -0.14, 1.04, 1.73, 0.13, 0.12, wall)
                            box(0, -0.18, -0.33, 2.29, 0.57, 0.17, chalk)
                if i < 4:
                    for j in range(3):
                        box(x + 2.3, -7.27, 4.65 + j * 5.92, 0.46, 0.38, 5.72, chalk)
                    box(x + 2.3, -7.36, 1.13, 0.81, 0.72, 2.25, base)
                if i % 2 == 0 and not (i == -2 and side == -1):
                    dormer(x, -8.3, 20.58, 1.12)
    hip(0, 11.8, 21, 44.5, 15.98, 10.86, 4.28)
    for x in (-13.8, -4.6, 4.6, 13.8):
        for height, w, d, h, mat in (
            (27, 2.23, 1.5, 12, "stone:ad7350"),
            (30.5, 2.49, 1.81, 0.34, wall),
            (32.95, 2.54, 1.85, 0.41, chalk),
        ):
            box(x, 10.27, height, w, d, h, mat)
        for dx in (-0.59, 0.59):
            box(x + dx, 10.27, 33.55, 0.68, 0.8, 0.96, base)
            box(x + dx, 10.27, 34.06, 0.8, 0.92, 0.17, shadow)
    # A slim stair turret on the courtyard facade breaks the symmetry.
    tower(-9.2, 4.1, 3.36, 25.38, 10.47, True)
    for sign in (-1, 1):
        with transform(sign * 21.5, 0, 0, pi / 2):
            box(0, 0, 4.29, 26, 6.4, 8.58, wall)
            hip(0, 0, 8.62, 27, 7.52, 4.65, 3.29)
            for i in range(-2, 3):
                with transform(i * 4.31, sign * 3.2, 0.43, pi if sign > 0 else 0):
                    opening(2.38, 3.89, 0.27, dark)
                    with transform(0, 0, 5.29):
                        opening(1.11, 2.31, 0.17, glass, True)
                    if i % 2 == 0:
                        dormer(0, -0.69, 8.38, 0.74)
                with transform(i * 4.32, -sign * 3.2, 5.12, 0 if sign > 0 else pi):
                    opening(1.06, 2.44, 0.14, glass, True)
                    box(0, -0.07, -2.49, 0.29, 0.19, 1.24, dark)
                    if i < 2:
                        for z, w, d, h, mat in (
                            (1.28, 1.26, 2.36, 2.56, base),
                            (2.57, 1.34, 2.44, 0.22, chalk),
                            (3.52, 1.12, 1.87, 1.91, wall),
                            (4.49, 1.19, 1.94, 0.24, chalk),
                            (6.31, 0.88, 1.34, 3.46, wall),
                        ):
                            box(sign * 2.16, 0, z - 5.12, w, d, h, mat)
            box(0, 0, 4.69, 26, 6.92, 0.3, chalk)


def parapet(width, z, n):
    step = width / n
    box(0, 0, z, width, 0.96, 0.94, wall)
    box(0, 0, z + 0.46, width, 1.1, 0.14, chalk)
    box(0, 0, z - 0.47, width, 1.16, 0.21, chalk)
    for i in range(n):
        x = (i - (n - 1) / 2) * step
        box(x, 0, z + 1.04, step * 0.57, 0.97, 1.14, wall)
        box(x, 0, z + 1.66, step * 0.61, 1.09, 0.15, chalk)
        box(x, -0.11, z - 0.99, step * 0.33, 0.76, 0.93, wall)
        box(x, -0.04, z - 1.22, step * 0.24, 0.55, 1.14, chalk)


def gate():
    for sign in (-1, 1):
        x = sign * 14.76
        box(x, -16.41, 3.51, 19.54, 2.68, 7.02, wall)
        box(x, -16.41, 1.02, 19.54, 3.28, 2.04, base)
        box(x, -16.41, 2.05, 19.54, 3.53, 0.24, chalk)
        with transform(x, -17.79, 7.57):
            parapet(19.54, 0, 8)
        for dx in (-4.85, 0, 4.85):
            box(x + dx, -17.77, 4.06, 0.32, 0.12, 1.39, dark)
            box(x + dx, -17.79, 4.33, 0.79, 0.12, 0.17, dark)
        for k in rng.sample(range(210), 68):
            box(
                x + (k % 21 - 10) * 0.86,
                -17.75,
                2.43 + (k // 21) * 0.39,
                0.84,
                0.055,
                0.35,
                rng.choice(blocks),
            )
    with transform(0, -21, 0.1):
        r, spring = 2.68, 3.8
        box(0, 3.63, -0.22, 6.18, 7.26, 0.44, base)
        for sign in (-1, 1):
            box(sign * (r + 1.52), 3.63, 4.96, 3.04, 7.26, 9.92, wall)
            for i in range(8):
                box(sign * (r + 0.31), -0.12, 0.24 + i * 0.475, 0.65, 0.39, 0.439, chalk)
        for i in range(19):
            p, q = arc(r, i, 19, spring), arc(r, i + 1, 19, spring)
            face([q, p, (p[0], 9.92), (q[0], 9.92)], 0, 7.26, wall)
        opening(2 * r, spring + r, 0.58, None)
        with transform(0, 7.26, 0, pi):
            opening(2 * r, spring + r, 0.49, None)
        for i in range(-5, 6):
            z = 5 + (i / 5) ** 2 * -0.8
            box(0.42 * i, 0.73, z + 0.83, 0.17, 0.21, 1.66, dark)
            cone(0.42 * i, 0.73, z - 0.18, 0, 0.14, 0.39, dark, 4)
        box(0, 0.73, 5.34, 4.73, 0.22, 0.17, dark)
        for i in (-1, 1):
            box(2.28 * i, -0.08, 7.78, 0.24, 0.21, 2.13, dark)
        face([(0, 7.27), (0.85, 7.83), (0.85, 9.06), (-0.85, 9.06), (-0.85, 7.83)], -0.26, 0.27, blue)
        box(0, -0.28, 8.37, 0.21, 0.13, 1.25, gold)
        box(0, -0.28, 8.55, 1.56, 0.13, 0.24, gold)
        with transform(0, 0.02, 10.39):
            parapet(10.6, 0, 5)
        with transform(0, 7.16, 10.39, pi):
            parapet(10.6, 0, 5)
    for sign in (-1, 1):
        tower(sign * 6.25, -18.52, 2.89, 12.53, 7.17)


def build():
    rng.seed(342)
    box(0, 0, -0.41, 48.7, 37.7, 0.92, base)
    box(0, 0, 0.062, 46, 33, 0.07, "stone:c5b39a")
    for i in range(12):
        for j in range(6):
            box(
                (j - 2.5) * 0.96,
                -13.36 + 1.34 * i,
                0.103,
                0.946,
                1.325,
                0.025,
                rng.choice([base, "stone:b5a590", "stone:aa9880"]),
            )
    residence()
    gate()
    for sign in (-1, 1):
        tower(23.8 * sign, -15.8, 5.44, 15.51, 12.36, sign == -1)
        tower(23.14 * sign, 15.25, 5.94, 22.52, 14.14, sign == 1)
    # Courtyard fountain, offset from the carriageway.
    with transform(9, -4.6, 0):
        for z, r, h, mat in (
            (0.24, 3.1, 0.34, base),
            (0.46, 2.74, 0.21, chalk),
            (0.73, 2.26, 0.55, wall),
            (1, 2.41, 0.18, chalk),
            (1.1, 2.08, 0.055, "glass:59827d"),
            (1.64, 0.49, 1.2, base),
            (2.19, 1.19, 0.22, chalk),
            (2.58, 0.27, 0.71, wall),
        ):
            cyl(0, 0, z, r, h, mat, 12)
        cone(0, 0, 3.19, 0.43, 0, 0.71, gold, 8)
