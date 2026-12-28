"""Tidewatch. Stratified Atlantic headland, gorse meadows and the tidal approach."""

import random
from math import cos, hypot, pi, radians, sin, tau

from forts import coast as fort
from kit import beam, box, cone, group, mesh, transform
from land import plant, rock

R = random.Random(9843)
u = R.uniform
sea = -20.5
basalt = ["rock:5a5b5a", "rock:686763", "rock:615f5c", "rock:7c7468", "rock:706c62"]
schist = ["rock:494949", "rock:535754", "rock:545152"]
salt = ["foam:d5ece5", "foam:b9e3de", "foam:eff7ed", "foam:90cfca"]
golds = ["#f1bd34", "#d59a21", "#dca01a", "#fabf39", "#ffa70a"]
gr = ["#586522", "#778233", "#667327", "#8f9038"]


def splash(x, y, s, a=0):
    """A curling crest and a spray of small, discontinuous bubbles in its wake."""
    for j in range(3):
        phase = u(0, tau)
        ang = u(0.95, 2.7)
        rad = s * u(0.95, 1.67)
        po, pii = None, None
        width = u(0.07, 0.27) * min(1.8, s)
        mat = R.choice(salt)
        z = sea + u(0.038, 0.093)
        count = 16
        for i in range(count + 1):
            t = i / count
            q = phase + ang * t
            c, d = cos(q), sin(q)
            r = rad * (1 + 0.063 * sin(7 * q) + u(-0.033, 0.033))
            w = width * (0.08 + sin(t * pi)) * u(0.3, 1.38)
            outer = (x + c * r, y + d * r * 0.78, z)
            inner = (x + c * (r - w), y + d * (r - w) * 0.78, z + 0.012)
            if po is not None and R.random() > 0.075:
                mesh([po, outer, inner, pii], [(0, 1, 2, 3)], mat)
            po, pii = outer, inner
            for k in range(2):
                a = r + u(-0.5, 0.31) * s
                X = x + a * c
                Y = y + 0.78 * a * d
                l = u(0.025, 0.165)
                w = l * u(0.34, 1.04)
                mesh(
                    [(X - l, Y, z), (X, Y - w, z), (X + l, Y + 0.035, z), (X, Y + w, z + 0.008)],
                    [(0, 1, 2, 3)],
                    R.choice(salt),
                )


def shoal(x, y, r):
    with transform(x, y, sea + u(0.004, 0.025), u(-0.24, 0.24)):
        n = 30
        pts = []
        for j in range(n):
            a = tau * j / n
            k = u(0.7, 1.18) * r
            pts.append((k * cos(a), k * 0.75 * sin(a), 0))
        for q, shade, h in [
            (1.59, "sea:176d7b", -0.003),
            (1.24, "sea:157b83", -0.002),
            (0.91, "sea:208a8c", -0.001),
            (0.7, "sea:339b9c", 0),
        ]:
            mesh(
                [(0, 0, h)] + [(x * q, y * q, h) for x, y, _ in pts],
                [(0, i + 1, (i + 1) % n + 1) for i in range(n)],
                shade,
            )


def cliff(cx, cy, rx, ry, z, kind):
    # Each column has its own joints, but bedding planes run across the entire cliff.
    stack = kind == "stack"
    n = 30 if stack else 185 if kind == "fort" else 265
    phase = u(0, 6)
    top = []
    fault = []
    for i in range(n):
        t = tau * i / n
        f = (
            0.44 * sin(8 * t + phase)
            + 0.32 * sin(13 * t + phase)
            + 0.28 * cos(27 * t)
            + 0.17 * cos(33 * t)
            + u(-0.23, 0.23)
        )
        if stack:
            f = f * 0.19 + 0.19 * cos(3 * t + phase) + 0.13 * sin(2 * t)
        elif kind == "fort":
            f = f * 0.072 + 0.035 * cos(5 * t)
        else:
            f = f * 0.033
        x = cx + (1 + f) * rx * cos(t)
        y = cy + (1 + f) * ry * sin(t)
        if abs(x) < 6 and kind == "fort" and y < 0:
            y = -26.8 + u(-0.45, 0.45)
        if abs(x) < 6 and kind == "main" and y > cy:
            y = -46.5 + u(-0.52, 0.52)
        height = z
        if stack:
            height = (
                z
                + (0.23 * sin(3 * t + phase) + 0.22 * sin(2 * t) + 0.22 * cos(t) - 0.45) * min(ry, 4)
                + u(-0.47, 0.19)
            )
        top.append((x, y, height))
        fault.append([u(-0.45, 0.37), u(-1.85, 1.42), u(-1.1, 1.1)])

    def layer(q, d):
        ring = []
        for i, (x, y, h) in enumerate(top):
            t = tau * i / n
            k = q**0.72
            drag = q * 4.8 + fault[i][1] * k + 1.8 * sin(19 * t + q) * k + d + u(-0.35, 0.35)
            if stack:
                drag = 0.47 * drag
            shear = sin(q * pi) * (0.05 * (x - cx) + fault[i][0] + 1.2 * sin(6 * t))
            ring.append(
                (
                    x + cos(t) * drag + q * 1.2,
                    y + sin(t) * drag * 0.79,
                    h + (sea - z - 2) * q + shear + u(-0.15, 0.15),
                )
            )
        return ring

    with group("High pasture" if not stack else "Outlying stacks"):
        if stack:
            mid = [(cx + 0.55 * (x - cx), cy + 0.55 * (y - cy), h + 0.33 * ry) for x, y, h in top]
            mesh([(cx, cy, z)] + mid, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], "rock:6b6961")
            for i in range(n):
                j = (i + 1) % n
                mesh([mid[i], top[i], top[j], mid[j]], [(0, 1, 2), (0, 2, 3)], R.choice(basalt))
            for j in range(19):
                a = u(0, tau)
                s = u(0.05, 0.73)
                r = u(0.2, 0.61)
                x = cx + s * rx * cos(a)
                y = cy + s * ry * sin(a)
                rock(
                    x,
                    y,
                    z + ry * (0.06 - s * 0.66),
                    r * rx,
                    r * ry * 0.82,
                    r * ry * u(1.04, 1.97),
                    R.choice(basalt),
                    -0.72,
                )
        else:
            mesh([(cx, cy, z)] + top, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], "grass:87933d")
    with group("Folded shale" if not stack else "Outlying stacks"):
        prev = top
        for j, (q, d) in enumerate(
            [
                (0.025, 0.06),
                (0.047, 0.16),
                (0.18, 0.05),
                (0.22, 0.49),
                (0.26, -0.13),
                (0.42, -0.22),
                (0.44, 0.63),
                (0.5, 0.77),
                (0.65, 0.04),
                (0.68, 0.8),
                (0.73, 0.42),
                (0.85, 0.43),
                (1, 1),
            ]
        ):
            cur = layer(q, d)
            bed = R.choice(basalt if q < 0.84 else schist)
            if j == 0 and not stack:
                bed = "grass:727935"
            elif j in (1, 4, 8):
                bed = "rock:564f47"
            for i in range(n):
                p = (i + 1) % n
                shade = bed if R.random() < 0.7 else R.choice(basalt if q < 0.8 else schist)
                mesh([prev[i], cur[i], cur[p], prev[p]], [(0, 1, 2), (0, 2, 3)], shade)
                if j in (2, 5, 8, 10) and R.random() < 0.29:
                    x, y, h = cur[i]
                    s = u(0.7, 1.77) * (0.66 if stack else 1)
                    rock(
                        x,
                        y,
                        h - s * 0.6,
                        s * 1.1,
                        s * 0.92,
                        s * u(1.4, 2.3),
                        R.choice(basalt),
                        tau * i / n,
                    )
            prev = cur
        for i, (x, y, h) in enumerate(prev):
            if abs(x) > 100 or y < -70:
                continue
            s = u(0.74, 2.45)
            if i % 4 == 0:
                shoal(x, y, s * 2.7)
            if R.random() < 0.7:
                rock(x, y, sea - 0.27, s, s * 0.76, s * u(0.62, 1.45), R.choice(schist), u(-0.6, 0.6))
            splash(x, y, s * 1.55)
            if R.random() < 0.4:
                t = tau * i / n
                x += u(1, 6) * cos(t)
                y += u(1, 5) * sin(t)
                rock(
                    x,
                    y,
                    sea - 0.14,
                    s * 0.67,
                    s * 0.37,
                    s * u(0.2, 0.77),
                    R.choice(schist),
                    u(-0.5, 0.5),
                )
                splash(x, y, s * 0.7)
    return top


def gorse(x, y, s):
    plant(x, y, -0.12 * s, s, "bush")
    if R.random() < 0.32:
        return
    for i in range(17):
        a = u(0, tau)
        k = u(0.12, 0.77)
        h = s * (0.96 - 0.66 * k * k + u(-0.1, 0.1))
        xx = x + k * s * cos(a)
        yy = y + k * s * sin(a)
        r = u(0.058, 0.18) * s
        cone(xx, yy, h, r, r * 0.37, 0.11 * s, R.choice(golds), 5, a)


def verge(top, main):
    with group("Wind and gorse"):
        for i, (x, y, z) in enumerate(top):
            if abs(x) > 90 or y < -100:
                continue
            a = tau * i / len(top)
            for j in range(5):
                d = u(0.2, 5 if not main else 13)
                xx = x - cos(a) * d
                yy = y - sin(a) * d
                if abs(xx) < 4 and abs(yy) < 54:
                    continue
                if main and abs(xx - roadx(yy)) < 3.9:
                    continue
                if not main and any(hypot(xx - u0, yy - v0) < r + 0.13 for u0, v0, r, _ in fort.TOWERS):
                    continue
                if j == 0 or R.random() < 0.18:
                    s = u(0.24, 1.14)
                    rock(xx, yy, -0.1 * s, s, s * 0.67, s * 0.61, R.choice(basalt), a)
                elif j == 1 and R.random() < 0.84:
                    gorse(xx, yy, u(0.44, 1.54))
                else:
                    tuft(xx, yy, u(0.12, 0.51))


def tuft(x, y, s):
    for i in range(10):
        a = u(0, tau)
        r = u(0.12, 0.68) * s
        X = x + r * cos(a)
        Y = y + r * sin(a)
        h = s * u(0.45, 1.09)
        bend = u(0.44, 1.12) * h
        w = u(0.036, 0.101) * s
        mesh(
            [
                (X - w, Y, -0.02),
                (X + w, Y, -0.02),
                (X + w + bend * 0.29, Y + s * 0.06, h * 0.66),
                (X + bend, Y + s * 0.14, h),
                (X - w + bend * 0.29, Y + s * 0.06, h * 0.66),
            ],
            [(0, 1, 2, 4), (4, 2, 3)],
            R.choice(gr + ["#b7aa4a", "#c8a850"]),
        )


def meadow():
    with group("Marram and thrift"):
        for i in range(830):
            x = u(-58, 28)
            y = u(-104, -49)
            if ((x + 37) / 80) ** 2 + ((y + 104) / 65) ** 2 > 0.82 or abs(x - roadx(y)) < 3.36:
                continue
            shade = R.choice(["#bb7ba6", "#eeafb1", "#f4dfa7", "#fbf3cb", "#f9cb5e"])
            b = u(0.18, 0.61)
            for j in range(7):
                xx = x + u(-1.77, 1.77)
                yy = y + u(-0.91, 0.91)
                if abs(xx - roadx(yy)) < 2.5:
                    continue
                h = b * u(0.43, 1.4)
                tuft(xx, yy, h)
                if i % 4 == 0:
                    for k in range(4):
                        X = xx + u(0.11, 0.57) * h
                        Y = yy + u(-0.33, 0.44) * h
                        r = u(0.036, 0.083)
                        z = u(0.68, 1.03) * h
                        mesh(
                            [
                                (X - r, Y, z),
                                (X, Y - r, z),
                                (X + r, Y, z),
                                (X, Y + r, z),
                                (X, Y, z + 0.07),
                            ],
                            [(j, (j + 1) % 4, 4) for j in range(4)],
                            shade,
                        )
        for i in range(1240):
            y = u(-104, -52.8)
            x = roadx(y) + R.choice([-1, 1]) * u(1.19, 3.38)
            r = u(0.025, 0.36)
            z = u(0.033, 0.04)
            mesh(
                [
                    (x - r, y, z),
                    (x - r * 0.56, y - r * 0.46, z),
                    (x + r * 0.69, y - r * 0.34, z),
                    (x + r, y, z),
                    (x + r * 0.06, y + r * 0.53, z),
                ],
                [(0, 1, 2, 3, 4)],
                R.choice(["dirt:ac976b", "dirt:b99d76", "dirt:cdb288", "dirt:867848"]),
            )
        for i in range(214):
            y = u(-104, -53)
            x = roadx(y) + R.choice([-1, 1]) * u(2.85, 4.4)
            tuft(x, y, u(0.22, 0.64))


def roadx(y):
    t = max(0, -y - 53)
    return -0.42 * t * (1 - cos(min(pi, t * 0.061)))


def road():
    with group("Coast road"):
        prev = None
        for i in range(180):
            y = -51.32 - 0.46 * i
            x = roadx(y)
            w = u(2.37, 2.75)
            row = [(x - w, y, 0.021), (x - 1.8, y, 0.031), (x + 1.8, y, 0.031), (x + w, y, 0.021)]
            if prev:
                for k in range(3):
                    mesh(
                        [prev[k], row[k], row[k + 1], prev[k + 1]],
                        [(0, 1, 2, 3)],
                        "dirt:b2946c" if k != 1 else "dirt:cbb38e",
                    )
            prev = row
            for j in range(4):
                sx = R.choice([-1, 1])
                dx = u(1.7, 3.4)
                s = u(0.035, 0.17)
                rock(x + sx * dx, y, 0.024, s, s * 0.75, s * 0.45, R.choice(basalt))
            if i % 8 == 0 and i > 8:
                box(x + 3.22, y, 0.47, 0.22, 0.21, 1.04, fort.OAK)
                if i > 16:
                    beam((roadx(y + 3.68) + 3.22, y + 3.68, 0.72), (x + 3.22, y, 0.72), 0.13, fort.OAK)
        for i in range(1250):
            x = u(-80, 22)
            y = u(-112, -56)
            if (x + 37) ** 2 / 80**2 + (y + 104) ** 2 / 60**2 > 0.91 or abs(x - roadx(y)) < 3.7:
                continue
            if i % 13 == 0:
                gorse(x, y, u(0.7, 2.21))
            elif i % 4 == 0:
                rock(x, y, -0.02, u(0.25, 0.8), u(0.31, 1), u(0.14, 0.74), R.choice(basalt))
            else:
                tuft(x, y, u(0.18, 0.62))


def bridge():
    # One great arch spans the channel, with a narrower drawbridge at the gate.
    with group("Causeway"), transform(0, -36.7, 0, pi / 2):
        r = 9.7
        for i in range(32):
            a = pi * i / 32
            b = pi * (i + 1) / 32
            p = (r * cos(a), r * sin(a) - 11.23)
            q = (r * cos(b), r * sin(b) - 11.23)
            fort.profile([q, p, (p[0], -0.08), (q[0], -0.08)], -2.35, 4.7, fort.LOWER)
            fort.profile(
                [
                    (rr * cos(t), rr * sin(t) - 11.23)
                    for rr, t in [(r, a), (r + 0.8, a), (r + 0.8, b), (r, b)]
                ],
                -2.47,
                4.94,
                fort.LIME if i % 3 == 2 else fort.ASHLAR,
            )
        for s in [-1, 1]:
            box(s * 12.2, 0, -11, 5, 4.7, 21.82, fort.LOWER)
            for j in [-1, 1]:
                box(s * 10.52, j * 2.41, -10.1, 1.41, 0.91, 19.2, fort.FIELD)
                box(s * 10.52, j * 2.41, -0.41, 1.65, 1.05, 0.33, fort.LIME)
            for i in range(35):
                x = 14.02 - i * 0.83
                box(x, s * 2.24, 0.46, 0.81, 0.49, 0.89, fort.ASHLAR)
                box(x, s * 2.24, 0.96, 0.829, 0.61, 0.18, fort.LIME)
            for i in range(6):
                box(12.3 - i * 4.9, s * 2.25, 0.63, 0.69, 0.69, 1.24, fort.FIELD)
                box(12.3 - i * 4.9, s * 2.25, 1.25, 0.83, 0.82, 0.16, fort.LIME)
        box(0, 0, -0.05, 29.4, 5.02, 0.24, fort.ASHLAR)
        for i in range(42):
            box(
                14.34 - 0.7 * i,
                0,
                0.078,
                0.684,
                3.99,
                0.038,
                R.choice(["stone:ae9c80", "stone:b8a889", "stone:ad9c85"]),
            )


def fisher():
    with group("Fishing smack"), transform(46, 65, sea, -0.38):
        for j in range(6):
            s = 1 - j * 0.088
            pts = [
                (-4.3, 0),
                (-2.1, -1.26),
                (0.81, -1.33),
                (3.5, -0.76),
                (4.2, 0),
                (3.5, 0.76),
                (0.81, 1.33),
                (-2.1, 1.26),
            ]
            mesh(
                [(x * s, y * s, 1.01 - j * 0.19 + 0.018 * x * x) for x, y in pts],
                [tuple(range(8))],
                fort.OAK,
            )
            for a, b in zip(pts, pts[1:] + pts[:1]):
                beam(
                    (a[0] * s, a[1] * s, 1.01 - j * 0.19 + 0.018 * a[0] ** 2),
                    (b[0] * s, b[1] * s, 1.01 - j * 0.19 + 0.018 * b[0] ** 2),
                    0.43,
                    fort.OCHRE if j == 1 else fort.OAK,
                )
        beam((-0.56, 0, 0.71), (-0.56, 0, 10), 0.16, fort.OAK)
        beam((-0.87, 0, 2.22), (3.93, 0, 2.57), 0.11, fort.OAK)
        mesh(
            [(-0.48, 0, 2.22), (3.85, 0, 2.56), (1.06, 0, 8.65), (-0.47, 0, 7.53), (0.86, -0.64, 4.77)],
            [(i, (i + 1) % 4, 4) for i in range(4)],
            "cloth:f2ddae",
        )
        mesh([(-4.77, 0, 1.96), (-0.98, 0, 2.39), (-0.7, 0, 8.31)], [(0, 1, 2)], "cloth:c57849")
        for s in [-1, 1]:
            for i in range(70):
                x = u(-4, 14)
                box(
                    x,
                    s * (1.17 + x * 0.23 + u(-0.42, 0.42)),
                    u(0.025, 0.086),
                    u(0.15, 1.04),
                    u(0.04, 0.14),
                    0.04,
                    R.choice(salt),
                    s * 0.17,
                )


def build():
    R.seed(9843)
    with group("Atlantic"):
        mesh(
            [(-210, -210, sea), (210, -210, sea), (210, 220, sea), (-210, 220, sea)],
            [(0, 1, 2, 3)],
            "sea:116275",
        )
    fisher()
    with transform(0, 0, 0, radians(-18)):
        with group("Fortress"):
            fort.build()
        verge(cliff(0, 0, 39, 28, 0, "fort"), False)
        verge(cliff(-37, -104, 80, 65, 0, "main"), True)
        bridge()
        road()
        for x, y, rx, ry, h in [
            (51, 12, 4.2, 3.7, 9.4),
            (57, 11, 2, 1.5, 4.5),
            (-57, 30, 6, 4, 7),
            (-62, 37, 2.2, 2.4, 2.8),
            (-54, 26, 2, 1.6, 3.2),
            (12, 106, 8, 6.5, 6.3),
            (18, 102, 3.4, 2.6, 2.6),
            (-88, 50, 11, 7, 9),
        ]:
            cliff(x, y, rx, ry, sea + h, "stack")
        meadow()
