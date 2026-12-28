"""A three-ward hill castle. All measurements in metres, +Z up."""

from math import atan2, cos, hypot, pi, sin
from random import Random

from kit import beam, box, cone, cyl, mesh, transform

lower = [(-33, -12), (-26, -19), (-10, -19), (-5, -14), (-5, 5), (-19, 9), (-31, 4)]
middle = [(-11, -2), (-2, -12), (11, -13), (19, -6), (17, 9), (1, 14), (-11, 10)]
upper = [(5, 6), (12, 0), (24, 0), (30, 7), (28, 16), (20, 21), (8, 19)]
stone = "stone:aa9b88"
rock = "stone:807567"
ashlar = "stone:d8c5a4"
plaster = "plaster:f0debb"
dark = "wood:45291e"
beamwood = "wood:70432b"
honey = "wood:99532d"
black = "glass:1b2026"
gold = "metal:f4be4d"
red = "cloth:b82318"
ivory = "cloth:ffedca"
roofs = ["roof:a43d22", "roof:b54425", "roof:b44926", "roof:c24b24", "roof:b74a28", "roof:a94324"]
slate = "roof:54332b"
rnd = Random(735)


def prism(outline, z, h, mat):
    n = len(outline)
    vs = [(x, y, level) for level in (z, z + h) for x, y in outline]
    fs = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    fs.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
    mesh(vs, fs, mat)


def panel(points, front, depth, mat):
    # Face in the X/Z plane, facing the approach from the south.
    n = len(points)
    vs = [(x, y, z) for y in (front, front + depth) for x, z in points]
    fs = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
    fs.extend((i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n))
    mesh(vs, fs, mat)


def banner(x, y, z, k=1):
    cyl(x, y, z + 2.35 * k, 0.075 * k, 5 * k, dark, 10)
    cone(x, y, z + 5 * k, 0.19 * k, 0, 0.62 * k, gold, 8)
    for j, m in enumerate((red, ivory, red)):
        v = []
        for i in range(13):
            t = i / 12
            for r in (j + 1, j):
                v.append(
                    (
                        x + k * (4.5 * t + 0.36 * abs(r - 1.5) * t * t),
                        y + k * (0.39 * sin(t * 8) + t * 0.25),
                        z + k * (4.6 - 0.81 * r - 0.45 * t + 0.12 * sin(10 * t)),
                    )
                )
        mesh(v, [(i, i + 2, i + 3, i + 1) for i in range(0, 24, 2)], m)


def roof(z, w, d, h, ridge=0.08):
    # Hipped tiles in slightly overlapping courses; prominent rolled hip cappings.
    def ring(t, lip=0):
        u = (w * (1 - t) + ridge * t) / 2 + lip
        v = (d * (1 - t) + 0.09 * t) / 2 + lip
        return [(-u, -v, z + h * t), (u, -v, z + h * t), (u, v, z + h * t), (-u, v, z + h * t)]

    box(0, 0, z - 0.09, w - 0.05, d - 0.05, 0.22, dark)
    count = max(5, int(h / 0.48))
    for i in range(count):
        p = ring(i / count, 0.065) + ring((i + 1) / count)
        mesh(
            p,
            [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            rnd.choice(roofs),
        )
        # Individual sun-bleached tile patches interrupt the regular roof courses.
        for side in range(4):
            a, b = p[side], p[(side + 1) % 4]
            c, d1 = p[side + 4], p[4 + (side + 1) % 4]
            length = hypot(a[0] - b[0], a[1] - b[1])

            def tilepoint(t, v, a=a, b=b, c=c, d1=d1):
                return tuple(
                    (1 - v) * ((1 - t) * a[j] + t * b[j])
                    + v * ((1 - t) * c[j] + t * d1[j])
                    + (0.021 if j == 2 else 0)
                    for j in range(3)
                )

            for _ in range(int(length * 0.68)):
                t = rnd.uniform(0.045, 0.91)
                t1 = min(0.986, t + rnd.uniform(0.18, 0.34) / length)
                mesh(
                    [tilepoint(t, 0.02), tilepoint(t1, 0.02), tilepoint(t1, 0.985), tilepoint(t, 0.985)],
                    [(0, 1, 2, 3)],
                    rnd.choice(roofs),
                )
    for p, q in zip(ring(0, 0.06), ring(1, 0.04)):
        beam(p, q, 0.18, roofs[3])
    if ridge > 1:
        box(0, 0, z + h + 0.05, ridge + 0.38, 0.28, 0.22, roofs[3])


def window(x, z, w=1, h=1.9, shutters=False):
    box(x, -0.062, z, w + 0.29, 0.14, h + 0.34, ashlar)
    box(x, -0.142, z, w, 0.10, h, black)
    box(x, -0.21, z - h / 2 - 0.09, w + 0.45, 0.39, 0.18, ashlar)
    if w > 0.58:
        box(x, -0.2, z, 0.09, 0.1, h, beamwood)
        box(x, -0.2, z + h * 0.19, w, 0.1, 0.11, beamwood)
    if shutters:
        for s in (-1, 1):
            tx = x + s * w * 0.78
            box(tx, -0.153, z, w * 0.42, 0.16, h, "wood:953f24")
            for dz in (-0.29, 0.29):
                box(tx, -0.25, z + h * dz, w * 0.42, 0.05, 0.1, dark)


def each_side(w, d, z=0):
    for v in (
        (0, -d / 2, z, 0, w),
        (w / 2, 0, z, pi / 2, d),
        (0, d / 2, z, pi, w),
        (-w / 2, 0, z, -pi / 2, d),
    ):
        with transform(*v[:4]):
            yield v[4]


def gallery(w, z, h=2.4):
    # Projecting timber gallery with braced supports, rails and turned posts.
    for dz in (0, 0.18, h):
        box(0, -0.8, z + dz, w + 0.46, 1.72, 0.2, dark)
    count = int(w / 1.62)
    for i in range(count + 1):
        x = w * (i / count - 0.5)
        box(x, -1.51, z + h * 0.5, 0.21, 0.22, h, beamwood)
        box(x, -1.51, z + h - 0.31, 0.36, 0.36, 0.32, honey)
        beam((x, 0, z - 1.47), (x, -1.53, z), 0.24, beamwood)
        box(x, -0.9, z - 0.08, 0.29, 1.88, 0.3, beamwood)
        if i < count:
            r = x + w / count
            beam((x, -1.54, z + 0.22), (r, -1.54, z + 1.12), 0.12, honey)
            beam((r, -1.54, z + 0.22), (x, -1.54, z + 1.12), 0.12, honey)
            for a, b in ((x, x + 0.41), (r, r - 0.41)):
                beam((a, -1.52, z + h - 0.69), (b, -1.52, z + h), 0.13, beamwood)
    box(0, -1.52, z + 1.19, w + 0.3, 0.25, 0.19, honey)
    for i in range(5):
        box(0, -0.4 * i, z + h + 0.65 - 0.105 * i, w + 0.84, 0.47, 0.19, roofs[2])


def wall(length, high):
    if length < 0.25:
        return
    box(0, 0, (high - 8) / 2 - 0.5, length + 0.65, 1.7, high + 7, stone)
    box(0, 0, -4.15, length + 0.79, 2.18, 7.65, rock)
    box(0, 0, -0.32, length + 0.85, 2.25, 0.34, stone)
    box(0, 0, high - 1, length + 0.72, 1.88, 0.21, ashlar)
    box(0, -0.5, high - 0.56, length + 0.56, 0.79, 1.08, stone)
    box(0, -0.5, high - 0.02, length + 0.61, 0.91, 0.19, ashlar)
    count = max(1, round(length / 2.25))
    for k in range(count):
        x = length * ((k + 0.5) / count - 0.5)
        box(x, -0.49, high + 0.49, 1.17, 0.83, 1.1, stone)
        box(x, -0.49, high + 1.06, 1.27, 0.96, 0.19, ashlar)
        if k % 2 == 0:
            box(x, -0.879, high - 2.2, 0.21, 0.08, 1.1, black)
    for k in range(int(length * 0.73)):
        box(
            rnd.uniform(-0.47, 0.47) * length,
            -0.864,
            rnd.uniform(0.1, high - 1.4),
            rnd.uniform(0.32, 0.8),
            0.067,
            0.27,
            rnd.choice(["stone:bfaf99", "stone:978778"]),
        )
    for k in range(int(length / 6)):
        x = length * ((k + 0.5) / int(length / 6) - 0.5)
        box(x, -0.97, (high - 9.6) / 2, 1.05, 1, high + 6.4, stone)
        box(x, -0.97, high - 1.6, 1.19, 1.19, 0.29, ashlar)


def precinct(poly, z, h, gap):
    prism(poly, z - 8, 7.94, rock)
    prism(poly, z - 0.18, 0.18, "stone:b9a28a")
    for i, ((x, y), (xx, yy)) in enumerate(zip(poly, poly[1:] + poly[:1])):
        w = hypot(xx - x, yy - y)
        with transform(x, y, z, atan2(yy - y, xx - x)):
            pieces = [(0, w)]
            if i in gap:
                c, b = gap[i]
                pieces = [(0, c - b / 2), (c + b / 2, w)]
            for start, end in pieces:
                with transform((start + end) / 2, 0, 0):
                    wall(end - start, h)


def gateway():
    # Arch and tunnel, open through to the ward.
    w, d = 10.4, 7.2
    r, s = 2.38, 3.05
    box(0, 1, -4, w + 0.22, 2.56, 8, rock)
    box(0, 1, -0.11, w + 0.34, 2.72, 0.31, ashlar)
    for k in (-1, 1):
        for i in range(10):
            box(k * (w / 2 - 0.24), -0.14, 0.33 + 0.62 * i, 0.65 + 0.47 * (i % 2), 0.36, 0.58, ashlar)
        for i in (1.5, 1.98):
            box(k * 3.66, -0.28, i, 0.77, 0.52, 0.43, ashlar)
        beam((k * 3.66, -0.52, 1.99), (k * 3.66, -0.86, 3.21), 0.15, dark)
        box(k * 3.66, -0.86, 3.24, 0.43, 0.43, 0.59, gold)
        cone(k * 3.66, -0.86, 3.68, 0.49, 0, 0.33, dark, 4, pi / 4)
    for j in range(-5, 6):
        # Half-raised iron portcullis inside the arch.
        x = j * 0.39
        z = s + 1.15 - 0.19 * x * x
        box(x, 1.16, (z + 5.75) * 0.5, 0.15, 0.18, 5.75 - z, dark)
        cone(x, 1.16, z - 0.14, 0, 0.122, 0.34, dark, 4)
    box(0, 1.16, 4.53, 4.5, 0.24, 0.17, dark)
    for k in (-1, 1):
        box(k * (w / 2 + r) / 2, d / 2, 3.08, w / 2 - r, d, 6.4, stone)
        for j in range(6):
            box(k * (r + 0.31), -0.11, (j + 0.5) * s / 6, 0.66, 0.41, s / 6 - 0.02, ashlar)
        box(k * 4, -0.04, 3.5, 0.29, 0.22, 1.43, black)
        box(k * 4, -0.04, 3.85, 0.72, 0.22, 0.2, black)

    def p(a, rr):
        return (cos(a) * rr, s + sin(a) * rr)

    for j in range(15):
        a, b = j * pi / 15, (j + 1) * pi / 15
        q, t = p(a, r), p(b, r)
        panel([q, (q[0], 6.31), (t[0], 6.31), t], 0, d, stone)
        R = r + (0.94 if j == 7 else 0.68)
        panel([q, p(a + 0.005, R), p(b - 0.005, R), t], -0.37, 0.41, ashlar)
    with transform(0, d / 2, 0):
        box(0, 0, 8.3, w, d, 4.11, plaster)
        for z in (6.34, 10.27):
            box(0, 0, z, w + 0.37, d + 0.37, 0.34, dark)
        for span in each_side(w, d):
            for f in (-0.35, 0.35):
                window(f * span, 8.45, 0.83, 1.65)
            for f in (-0.48, -0.23, 0.23, 0.48):
                box(f * span, -0.05, 8.3, 0.19, 0.19, 4, beamwood)
        with transform(0, -d / 2 - 0.18, 8.4):
            panel(
                [(-0.96, 1.3), (-0.87, -0.59), (0, -1.3), (0.87, -0.59), (0.96, 1.3)], -0.15, 0.17, red
            )
            box(0, -0.26, 0.27, 1.87, 0.12, 0.7, ivory)
        roof(10.56, w + 1.38, d + 1.48, 5.2, 4.2)
        banner(-1.66, 0, 15.6, 0.79)


def steps(start, stop, z, dh, w):
    length = hypot(stop[0] - start[0], stop[1] - start[1])
    n = round(dh / 0.22)
    with transform(*start, z, atan2(stop[1] - start[1], stop[0] - start[0])):
        for i in range(n):
            h = (i + 1) * dh / n
            box((i + 0.5) * length / n, 0, (h - 0.25) / 2, length / n + 0.015, w, h + 0.25, stone)
            box((i + 0.5) * length / n, 0, h, length / n + 0.04, w, 0.1, ashlar)
        for s in (-1, 1):
            y = s * w / 2
            for j in range(7):
                box(length * j / 6, y, dh * j / 6 + 0.54, 0.22, 0.24, 1.36, dark)
            beam((0, y, 1.16), (length, y, dh + 1.16), 0.18, beamwood)


def dormer(x, y, z, w=1.75):
    with transform(x, y, z):
        box(0, 1.16, 0.46, w, 2.34, 1.38, plaster)
        panel([(-w / 2, 1), (w / 2, 1), (0, 2.23)], -0.02, 2.33, plaster)
        window(0, 0.63, 0.78, 0.92)
        for s in (-1, 1):
            pts = [
                (0, -0.32, 2.45),
                (-s * (w / 2 + 0.29), -0.32, 0.99),
                (-s * (w / 2 + 0.29), 2.4, 0.99),
                (0, 2.4, 2.45),
            ]
            if s > 0:
                pts.reverse()
            mesh(pts, [(0, 1, 2, 3)], roofs[3])
            beam(pts[0], pts[1], 0.17, dark)
            beam(pts[-1], pts[-2], 0.17, dark)


def chimney(x, y, z):
    box(x, y, z - 2.9, 1, 0.89, 5.8, plaster)
    box(x, y, z - 0.58, 1.21, 1, 0.23, ashlar)
    box(x, y, z, 1.31, 1.18, 0.25, slate)
    for i in (-0.3, 0.3):
        cyl(x + i, y, z + 0.34, 0.23, 0.58, roofs[2], 10)


def hall():
    w, d, h = 14.2, 8.5, 12.7
    box(0, 0, 2.02, w + 0.38, d + 0.38, 4.19, stone)
    box(0, 0, 8, w, d, h - 3.9, plaster)
    for level in (3.9, 8.28, h - 0.31):
        box(0, 0, level, w + 0.58, d + 0.58, 0.32, beamwood)
    for side, span in enumerate(each_side(w, d)):
        n = 5 if span == w else 3
        for i in range(n):
            x = span * ((i + 0.5) / n - 0.5)
            if i == n // 2 and side == 0:
                box(x, -0.25, 1.46, 2.35, 0.39, 2.92, dark)
                box(x, -0.47, 1.4, 1.97, 0.17, 2.72, honey)
                for s in (-1, 1):
                    for dz in (0.65, 2.12):
                        box(x + 0.61 * s, -0.58, dz, 0.73, 0.1, 0.15, dark)
            else:
                window(x, 2.3, 0.49, 1.44)
            window(x, 6.03, 1.08, 2.06, True)
            window(x, 10.39, 1.28, 2.22)
        for i in range(n + 1):
            x = (span - 0.18) * (i / n - 0.5)
            box(x, -0.11, 10.4, 0.18, 0.27, 4.3, beamwood)
            if i < n:
                for s in (-1, 1):
                    beam(
                        (x + (1 - s) * 0.5 * span / n, -0.13, 8.36),
                        (x + span / (2 * n), -0.13, 9.23),
                        0.12,
                        beamwood,
                    )
        for i in range(n * 3):
            box(span * ((i + 0.5) / (3 * n) - 0.5), -0.31, h - 0.53, 0.21, 1.24, 0.26, dark)
        if side == 0:
            gallery(span - 0.22, 8.17, 3.16)
    roof(h, w + 2, d + 2, 6.48, 10.6)
    for x in (-4, 0, 4):
        dormer(x, -4.34, 13.32)
    chimney(5.14, 0.43, 20.71)
    chimney(-5.18, -0.66, 19.62)


def donjon():
    w = 10.22
    box(0, 0, 3.73, w + 0.3, w + 0.3, 7.86, stone)
    box(0, 0, 12.8, w, w, 10.37, plaster)
    for zz in (7.52, 14.5, 17.89):
        box(0, 0, zz, w + 0.47, w + 0.47, 0.36, ashlar)
    for side, span in enumerate(each_side(w, w)):
        for x in (-3.21, 0, 3.21):
            if side == 0 and x == 0:
                box(x, -0.25, 1.63, 2.42, 0.48, 3.31, dark)
                box(x, -0.53, 1.51, 1.97, 0.21, 3.02, honey)
                for dz in (0.59, 2.41):
                    box(x, -0.69, dz, 2, 0.11, 0.21, dark)
            else:
                window(x, 3.48, 0.43, 1.71)
            window(x, 11.43, 1.03, 2.4, True)
            window(x, 16.13, 0.78, 1.52)
        for sign in (-1, 1):
            for i in range(13):
                width = 0.73 + (i % 2) * 0.47
                box(sign * (w - width + 0.21) / 2, -0.05, 7.96 + 0.763 * i, width, 0.16, 0.712, stone)
        for j in range(7):
            x = (j - 3) * 1.51
            box(x, -0.49, 17.87, 0.39, 1.38, 0.31, dark)
            beam((x, 0, 16.64), (x, -1.01, 17.84), 0.29, beamwood)
        if side == 0:
            for x in (-1.66, 1.66):
                with transform(x, -0.48, 0):
                    box(0, 0, 14.16, 1.39, 0.16, 1.84, red)
                    panel([(-0.7, 13.25), (0, 12.36), (0.7, 13.25)], -0.08, 0.16, red)
                    box(0, -0.09, 14.11, 1.42, 0.08, 0.54, ivory)
                    box(0, 0, 15.15, 1.72, 0.21, 0.18, gold)
    ww = w + 1.82
    box(0, 0, 18.29, ww, ww, 0.65, dark)
    box(0, 0, 19.68, w, w, 2.86, beamwood)
    for span in each_side(ww, ww):
        box(0, 0, 18.82, span, 0.31, 1.09, beamwood)
        for i in range(8):
            x = (i - 3.5) * (span - 0.2) / 7
            box(x, 0, 19.67, 0.21, 0.31, 2.92, dark)
            box(x, 0, 20.58, 0.44, 0.48, 0.44, honey)
            if i < 7:
                x += (span - 0.2) / 14
                beam((x - 0.77, -0.2, 18.35), (x + 0.77, -0.2, 19.27), 0.16, honey)
                beam((x + 0.77, -0.2, 18.35), (x - 0.77, -0.2, 19.27), 0.16, honey)
        box(0, 0, 19.38, span + 0.19, 0.46, 0.17, honey)
    roof(21.02, ww + 1.32, ww + 1.32, 9.16)
    for span in each_side(ww - 1.43, ww - 1.43):
        dormer(0, 0, 22.18, 2.01)
    banner(0, 0, 30.1, 1.1)


def octagon(x, y, z, r, h, cap, b=0):
    # Round stone shell and a polygonal wooden hoarding tucked under tile eaves.
    with transform(x, y, z):
        cone(0, 0, -3.64, r + 0.58, r + 0.21, 8.71, rock, 20)
        cyl(0, 0, h / 2, r, h, stone, 20)
        cyl(0, 0, h - 1.76, r + 0.34, 2.8, plaster, 20)
        for level in (0.61, h - 3.23, h - 0.4):
            cyl(0, 0, level, r + 0.46, 0.27, ashlar, 20)
        for i in range(10):
            with transform(0, 0, 0, i * pi / 5):
                box(0, -r - 0.3, h - 1.72, 0.61, 0.21, 1.27, black)
                box(0, -r, h - 4.41, 0.22, 0.17, 0.98, black)
                beam((0, -r + 0.17, h - 4.2), (0, -r - 0.55, h - 3.11), 0.21, beamwood)
        cyl(0, 0, h - 0.19, r + 0.64, 0.44, dark, 10)
        segments = max(4, round(cap / 0.39))
        for i in range(segments):
            ra = (r + 0.97) * (1 - i / segments)
            rb = (r + 0.97) * (1 - (i + 1) / segments)
            cone(
                0,
                0,
                h + cap * (i + 0.5) / segments,
                ra + 0.055,
                rb + 0.03,
                cap / segments + 0.02,
                rnd.choice(roofs),
                10,
            )
        if b:
            banner(0, 0, h + cap - 0.2, b)
        else:
            cone(0, 0, h + cap + 0.27, 0.2, 0.02, 1.21, gold, 10)


def lodge(w, d, h):
    box(0, 0, h * 0.5, w, d, h, plaster)
    for j in (0.25, h * 0.5, h - 0.12):
        box(0, 0, j, w + 0.38, d + 0.38, 0.28, beamwood)
    for span in each_side(w, d):
        n = round(span / 2.22)
        for i in range(n + 1):
            x = (span - 0.18) * (i / n - 0.5)
            box(x, -0.09, h * 0.5, 0.17, 0.21, h, dark)
            if i < n:
                window(x + span / n * 0.5, h * 0.72, 0.74, 1.18)
                window(x + span / n * 0.5, h * 0.23, 0.56, 1.04)
                beam((x, -0.09, h * 0.5), (x + 0.68, -0.09, h * 0.68), 0.12, honey)
    roof(h + 0.18, w + 1.43, d + 1.61, d * 0.64, w - 1.52)
    chimney(-0.29 * w, -0.21, h + d * 0.64 + 0.96)


def build():
    rnd.seed(735)
    precinct(lower, 0, 4.03, {1: (6, 7.83)})
    precinct(middle, 8, 4.47, {0: (4.54, 4.25)})
    precinct(upper, 16, 4.17, {1: (2.54, 4.06)})
    with transform(-20, -20.16, 0):
        gateway()
    steps((-19.7, -10.8), (-7.96, -5.37), 0, 8, 3.4)
    steps((-1.7, -6.4), (14.54, 0), 8, 8, 3.17)
    with transform(19.66, 10.79, 16, -0.19):
        donjon()
    with transform(-2.15, 3.89, 8, 0.141):
        hall()
    with transform(-22.75, 1.94, 0, 0.33):
        lodge(12.45, 6.28, 6.3)
    with transform(10.11, 11.67, 16, 1.38):
        lodge(8.22, 4.68, 6.82)
    octagon(-31, -10.7, 0, 2.98, 12.42, 5.39)
    octagon(-9.76, -17.19, 0, 2.16, 7.08, 3.62)
    octagon(11.57, -11.6, 8, 2.85, 9.15, 5.55, 0.72)
    octagon(27.49, 6.74, 16, 2.82, 12.42, 6.27)
    # A few cartloads of wine and lumber waiting to ascend to the inner court.
    for x, y, z in [(-26, -8, 0), (-17.31, -3.24, 0), (2, -8.4, 8), (21, 2.78, 16)]:
        for dx, dy in ((0, 0), (0.42, 0.94), (1.05, 0)):
            cyl(x + dx, y + dy, z + 0.64, 0.48, 1.25, honey, 12)
            for j in (0.16, 0.86, 1.13):
                cyl(x + dx, y + dy, z + j, 0.506, 0.098, dark, 12)
