"""Small, repeatable tree meshes for the castle landscapes. Dimensions relative to height."""

from math import cos, hypot, pi, sin
from random import Random

from kit import mesh

_COLORS = {
    "oak": (
        "354524 485e26 577228 64832f 748f35 88a344 9cac45 b0bc54",
        "283e26 34512c 49662d 587932 6c8b3b 819d40 98b050 b2be63",
        "414321 555a22 6a702b 838632 919d3e a6ac44 b3ba55 c3c965",
    ),
    "willow": (
        "344927 515e29 637637 798c42 8b9e4c 9eaf53 b6c669 c5cd79",
        "344e2b 445f36 597441 708945 839e55 94ac5b b1c675 c6d183",
    ),
    "pine": (
        "132d29 1c3a32 234335 2c523e 355f48 437153 537e59 719363",
        "162d27 243e31 2e4b34 3b593c 476741 577247 6a844d 7f955f",
        "182d2a 223b35 304d44 385d51 466f5c 547a62 6c8f77 82a37d",
    ),
    "larch": (
        "65331c 804421 ac6026 cd7b23 e2992c efac33 f9bd4a f8d067",
        "5f3517 86481a ac581b c76419 dc7924 e9932a f4ab3b f7c559",
        "694c1a 886126 aa7925 c89223 dca52c e8ba33 f7cb4b fbd972",
    ),
    "bush": (
        "313f1e 485624 59692e 6b7835 809139 929d3f a5b04a b9b857",
        "224327 34552d 436c35 527e35 669336 7fa042 99b54b b6c263",
        "485123 5c652b 757b2a 929139 a7a93f bbb33d ccc451 dacc62",
    ),
}


def _drift(p, a, length, dz, side=0):
    return (p[0] + length * cos(a) - side * sin(a), p[1] + length * sin(a) + side * cos(a), p[2] + dz)


class _Tree:
    def __init__(self, kind, variant):
        self.kind = kind
        self.rand = Random(f"{kind}-{variant}")
        self.u = self.rand.uniform
        self.groups = {}
        palettes = _COLORS[kind]
        self.palette = ["#" + c for c in palettes[int(variant) % len(palettes)].split()]

    def add(self, points, faces, index):
        color = self.palette[min(7, max(0, int(index)))] if isinstance(index, (float, int)) else index
        verts, polys = self.groups.setdefault(color, ([], []))
        offset = len(verts)
        verts.extend(points)
        polys.extend(tuple(i + offset for i in face) for face in faces)

    def stick(self, p, q, r1, r2, n=5):
        # An orthogonal frame keeps thin, oblique side branches solid.
        dx, dy, dz = (b - a for a, b in zip(p, q))
        length = hypot(dx, dy, dz)
        d = hypot(dx, dy)
        ux, uy = (-dy / d, dx / d) if d else (1, 0)
        vx, vy, vz = -uy * dz / length, ux * dz / length, (uy * dx - ux * dy) / length
        pts = []
        for center, radius in ((p, r1), (q, r2)):
            for i in range(n):
                t = 2 * pi * i / n
                s, c = radius * sin(t), radius * cos(t)
                pts.append(
                    (center[0] + c * ux + s * vx, center[1] + c * uy + s * vy, center[2] + s * vz)
                )
        faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        self.add(pts, faces + [tuple(range(n, 2 * n))], self.rand.choice(("wood:60432b", "wood:4c3928")))

    def crown(self, origin, r, ratio, shade, count):
        # Uneven woody masses fill the crown behind the loose sprays of leaves.
        u = self.u
        n = 7
        pts = [_drift(origin, 0, 0, -r * ratio * 0.96)]
        for k in range(3):
            for j in range(n):
                t = (j + 0.45 * k + u(-0.16, 0.16)) * 2 * pi / n
                pts.append(
                    _drift(
                        origin,
                        t,
                        r * (1 if k == 1 else 0.73) * u(0.83, 1.18),
                        ((k - 1) * 0.62 + u(-0.17, 0.17)) * ratio * r,
                    )
                )
        pts.append(_drift(origin, 0, 0, r * ratio))
        faces = []
        for j in range(n):
            a, b = j + 1, (j + 1) % n + 1
            faces += [(0, b, a), (a + 2 * n, b + 2 * n, 3 * n + 1)]
            for i in (0, n):
                faces += [(i + a, i + b, i + a + n), (i + b, i + b + n, i + a + n)]
        pts = [tuple(b + (v - b) * 0.84 for b, v in zip(origin, p)) for p in pts]
        self.add(pts, faces, shade - 0.8)
        count += count // 4 if self.kind == "willow" else count // 2
        for i in range(count):
            t = i * 2.4 + u(-0.3, 0.3)
            z = (2 * i + u(0.1, 1.9)) / count - 1
            radial = (1 - z * z) ** 0.5
            base = _drift(origin, t, r * 0.74 * radial, r * 0.74 * z * ratio)
            hue = shade + 1.6 * z + u(-0.55, 1.45)
            # Each spray is a loose fan of folded leaf clusters.
            for j in range(3):
                a = t + (j - 1) * u(0.35, 1.18)
                reach = r * u(0.28, 0.54)
                dz = reach * (z * ratio + u(-0.41, 0.41))
                along = reach * (0.33 + 0.67 * radial)
                tip = _drift(base, a, along, dz)
                width = r * u(0.11, 0.23)
                left = _drift(base, a, along * 0.58, dz * 0.58 - width * u(0.1, 0.8), width)
                right = _drift(base, a, along * 0.46, dz * 0.46 - width * u(0.1, 0.8), -width)
                self.add((base, right, tip, left), [(0, 1, 2), (0, 2, 3)], hue + u(-0.54, 0.7))

    def curtain(self, p, a, length, radius, tone):
        # Paired cascades of lanceolate leaves with staggered trailing ends.
        u = self.u
        for side in (-1, 1):
            top = _drift(p, a, 0, 0, side * radius * 0.45)
            total = length * u(0.74, 1.18)
            for k in range(5):
                bottom = _drift(
                    top, a, radius * (0.55 - k * 0.24), -total * 0.2, u(-0.22, 0.22) * radius
                )
                for j in (-1, 1):
                    w = radius * u(0.6, 1.1) * (1 - k * 0.14)
                    edge = _drift(top, a, 0.3 * w, -total * 0.19, w * j)
                    tip = _drift(bottom, a, 0.17 * w, -total * u(0.08, 0.22), w * 0.62 * j)
                    self.add(
                        (top, bottom, tip, edge), [(0, 1, 2), (0, 2, 3)], tone + u(-0.8, 0.9) - k * 0.16
                    )
                top = bottom

    def broadleaf(self):
        u = self.u
        willow = self.kind == "willow"
        bush = self.kind == "bush"
        width = (1.9 if bush else 1) * u(0.88, 1.1)
        start = 0.02 if bush else (0.23 if willow else 0.26)
        previous = (0, 0, -0.06)
        lean = u(0, 2 * pi)
        forks = []
        for i in range(5):
            p = _drift(previous, lean, u(-0.021, 0.044), 0, u(-0.022, 0.022))
            p = (*p[:2], start + (0.68 - start) * i / 4)
            self.stick(previous, p, 0.034 - i * 0.005, 0.026 - i * 0.005, 8)
            forks.append(p)
            previous = p
        if not bush:
            for i in range(5):
                self.stick(
                    (0, 0, 0.08), _drift((0, 0, 0), i * 1.257, u(0.05, 0.09), -0.006), 0.022, 0.009
                )
        total = 8 if willow else (7 if bush else 10)
        for i in range(total):
            f = i / total
            a = i * 2.4 + u(-0.32, 0.32)
            p = forks[int(f * (3 if willow else 4.9))]
            size = width * (0.265 - 0.105 * f) * u(0.82, 1.14)
            elbow = _drift(p, a, 0.52 * size, u(0.048, 0.123), u(-0.08, 0.08))
            self.stick(p, elbow, 0.017, 0.011)
            q = _drift(p, a, size, 0)
            z = (0.30 + 0.47 * f if bush else (0.69 + 0.15 * f if willow else 0.49 + 0.31 * f)) + u(
                -0.065, 0.05
            )
            q = (*q[:2], z)
            self.stick(elbow, q, 0.012, 0.005)
            tone = 2.3 + f * 1.8 + u(-0.78, 0.65)
            radius = u(0.139, 0.186) * (1.75 if bush else 1)
            self.crown(q, radius, 0.68 if bush else (0.76 if willow else 0.92), tone, 27)
            for sign in (-1, 1):
                b = a + sign * u(0.67, 1.65)
                end = _drift(q, b, radius * u(0.64, 0.95), u(-0.09, 0.08))
                self.stick(elbow, end, 0.008, 0.002, 4)
                self.crown(end, radius * u(0.54, 0.82), 0.68 if bush else 0.95, tone + u(-0.8, 1), 17)
                if willow:
                    for k in range(4):
                        c = a + u(-1.38, 1.38)
                        self.curtain(
                            _drift(end, c, radius * u(0.31, 0.6), 0),
                            c,
                            u(0.21, 0.52),
                            u(0.013, 0.031),
                            tone + u(0.3, 1.6),
                        )
        self.crown((*forks[-1][:2], 0.84), 0.23 if bush else 0.17, 0.78 if bush else 0.95, 4.2, 34)
        if bush:
            self.crown((0, 0, 0.30), 0.43, 0.73, 2.7, 53)

    def frond(self, p, a, length, width, rise, tone):
        # A creased evergreen plume with serrated lateral tips.
        u = self.u
        tip = _drift(p, a, length, rise)
        ridge = _drift(p, a, length * 0.55, rise * 0.53 + width * 0.5)
        for j in (-1, 1):
            edge = _drift(p, a, length * u(0.45, 0.68), rise * 0.5 - width * 0.34, j * width)
            ear = _drift(
                p, a, length * u(0.73, 0.89), rise * 0.8 + width * u(-0.2, 0.5), j * width * 0.87
            )
            cut = _drift(p, a, length * 0.71, rise * 0.66 - width * 0.25, j * width * 0.44)
            faces = [(0, 1, 2), (1, 3, 2), (2, 3, 4), (1, 4, 5)]
            if j < 0:
                faces = [f[::-1] for f in faces]
            self.add((p, ridge, edge, ear, cut, tip), faces, tone + u(-0.58, 0.86))

    def conifer(self):
        u = self.u
        larch = self.kind == "larch"
        width = u(0.18, 0.23) if larch else u(0.20, 0.26)
        a = u(0, 2 * pi)
        bend = u(0, 0.079)

        def axis(z):
            return _drift((0, 0, 0), a, z * z * bend, z)

        base = u(0.18, 0.29) if larch else u(0.12, 0.22)
        for i in range(5):
            self.stick(
                axis(i * 0.206 - 0.04),
                axis((i + 1) * 0.206 - 0.04),
                0.016 - 0.003 * i,
                0.013 - 0.003 * i,
                8,
            )
        for i in range(11):
            t = i / 11
            count = int(8 - 3 * t)
            start = u(0, 2 * pi)
            for j in range(count):
                b = start + (j + u(-0.25, 0.25)) * 2 * pi / count
                z = base + (0.972 - base) * t + u(-0.024, 0.024)
                p = axis(z)
                span = width * (1 - t * 0.90) ** 0.8 * u(0.68, 1.13)
                droop = span * ((0.47 if larch else 0.38) - 0.64 * t + u(-0.14, 0.12))
                end = _drift(p, b, span * 0.88, -droop)
                self.stick(p, end, 0.027 * span, 0.007 * span, 4)
                tone = 1.7 + t * 2.15 + u(-1.2, 1.2)
                self.frond(p, b, span, span * (0.165 if larch else 0.24), -droop, tone)
                for k in range(5):
                    for sign in (1, -1):
                        u0 = 0.077 + k * 0.17 + u(-0.057, 0.057)
                        root = _drift(p, b, span * u0, -droop * u0)
                        v = b + sign * u(0.52, 1.09)
                        length = span * (0.51 - u0 * 0.29) * u(0.76, 1.19)
                        rise = length * u(-0.53, 0.25) if larch else length * u(-0.16, 0.48)
                        self.frond(root, v, length, length * u(0.15, 0.33), rise, tone + u(-0.3, 1.9))
        for i in range(12):
            self.frond(
                axis(0.91 + i * 0.005), i * 2.4, 0.024 - i * 0.0016, 0.007, u(0.031, 0.058), u(3.5, 6.5)
            )


def tree(x, y, z, h, kind="oak", variant=0):
    """Append one plant rooted at (x,y,z), using the scene's current transform."""
    plant = _Tree(kind, variant)
    if kind in ("pine", "larch"):
        plant.conifer()
    else:
        plant.broadleaf()
    for mat, (points, faces) in plant.groups.items():
        mesh([(x + u * h, y + v * h, z + w * h) for u, v, w in points], faces, mat)
