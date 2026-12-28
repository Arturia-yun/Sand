"""A fortified river residence on a planted island and a village watermill."""

import itertools
from math import atan2, ceil, cos, hypot, sin, tau
from random import Random

import village
from forts import river as river_castle
from kit import beam, box, cone, cyl, group, mesh, position, transform
from land import plant, rock

r = Random(197)
u = r.uniform
turn = 0.39


def field(x, y):
    # Distance to the meadow bank. A tributary runs around the east side of the island.
    a = x * cos(turn) + y * sin(turn)
    b = -x * sin(turn) + y * cos(turn)
    d1 = -b - 54 + sin(a * 0.125) * 2 + sin(a * 0.065) * 5 + min(12, 0.009 * a * a)
    d2 = -x - 52 - 4 * sin(y * 0.1) - 0.16 * y
    d3 = x - 50 + 5 * sin(y * 0.079) + 0.08 * y
    d4 = y - 52 - 7 * sin(0.108 * x)
    return max(d1, d2, d3, d4) + 0.53 * sin(x * 0.54 + y * 0.36) + 0.59 * sin(y * 0.4 - x * 0.43)


def ground(x, y):
    d = field(x, y)
    h = (
        1.6 * sin(x * 0.08) * cos(0.06 * y)
        + 0.42 * sin(x * 0.28 + 0.21 * y)
        + 1.25 * sin(y * 0.081 + x * 0.076)
    )
    if y > 36:
        h += (y - 36) * 0.113
    if abs(x) > 48:
        h += (abs(x) - 48) * 0.097
    factor = min(1, max(0, (d - 4) * 0.125))
    return -0.08 + h * factor + min(0, d) * 1.29


def island(x, y):
    q = abs(x) - 22
    p = abs(y) - 13
    return (
        hypot(max(q, 0), max(p, 0))
        + min(max(q, p), 0)
        - 12
        + 0.56 * sin(0.54 * x + 0.24 * y)
        + 0.28 * sin(0.85 * y - 0.15 * x)
    )


def garden(x, y):
    d = island(x, y)
    return -0.065 - 0.1 * sin(0.56 * x) * cos(0.52 * y) - max(0, d) * (1.56 + sin(0.84 * x) * 0.32)


def grid(x0, y0, w, d, n, m, fn, mat):
    vs = []
    fs = []
    for j in range(m + 1):
        for i in range(n + 1):
            x = x0 + w * i / n
            y = y0 + d * j / m
            z = fn(x, y)
            vs.append((x, y, z))
            if i * j:
                v = len(vs) - 1
                fs.append((v - n - 2, v - n - 1, v, v - 1))
    mesh(vs, fs, mat)


def shore(x, y, z, margin):
    if -4.5 < z < -0.15 and u(0, 1) < 0.34:
        w = u(0.24, 0.87)
        rock(
            x,
            y,
            z - 0.12,
            w,
            w * 0.76,
            w * u(0.7, 1.32),
            r.choice(["rock:746e55", "rock:938a73", "rock:c3b396"]),
            u(0, tau),
        )
    if -4.38 < z < -2.8 and margin > 0.5:
        for i in range(9):
            ax, ay = x + u(-0.41, 0.41), y + u(-0.36, 0.36)
            beam(
                (ax, ay, -4.32),
                (ax + u(-0.38, 0.38), ay + u(-0.32, 0.32), u(-3.65, -2.48)),
                u(0.042, 0.115),
                r.choice(["#717b2a", "#9f9d3b", "#aaa748"]),
            )
    if -0.52 < z < 0.15 and margin > 1 and r.random() < 0.135:
        plant(x, y, z - 0.21, u(0.68, 2.25), "bush")


def bloom(x, y, z):
    for i in range(3):
        a, b = x + u(-0.16, 0.16), y + u(-0.16, 0.16)
        w = u(0.065, 0.14)
        cone(a, b, z + u(0.08, 0.22), w * 0.5, w, 0.1, r.choice(["#ffdb62", "#f9eee0", "#ffbc32"]), 5)


def reedbed(fn, extent):
    rand = Random(83)
    j = rand.uniform
    # Ribbon of fieldstone and groups of reeds at the waterline.
    for i in range(23500):
        x, y = j(-extent, extent), j(-extent, extent)
        z = fn(x, y)
        if not -5.8 < z < -2.8:
            continue
        if abs(x) < 4 and y < 0:
            continue
        sz = j(0.21, 1.13)
        rock(
            x,
            y,
            z - 0.28 * sz,
            sz * 1.44,
            sz,
            sz * 0.85,
            rand.choice(("rock:8c8472", "rock:97876d", "rock:605e4b")),
            j(0, tau),
        )
        if sin(x * 0.42 + y * 0.17) < 0.13 or z > -3.36:
            continue
        for l in range(27):
            ax, ay = x + j(-0.4, 0.4), y + j(-0.38, 0.38)
            w = j(0.023, 0.088)
            mesh(
                [
                    (ax - w, ay, -4.4),
                    (ax + w, ay, -4.4),
                    (ax + j(-0.29, 0.38), ay + j(-0.14, 0.23), j(-3.52, -2.35)),
                ],
                [(0, 1, 2)],
                rand.choice(("#7e963a", "#7d7028", "#b5ac46", "#68802c")),
            )
        if rand.random() < 0.45:
            for l in range(12):
                ax, ay = x + j(-1.5, 1.5), y + j(-1.2, 1.2)
                cyl(
                    ax,
                    ay,
                    -3.973,
                    j(0.085, 0.235),
                    0.03,
                    rand.choice(("#6e8b42", "#789c62", "#7f9935")),
                    8,
                )
            if rand.random() < 0.65:
                cone(ax, ay, -3.91, 0.03, 0.123, 0.13, "#ffddd9", 7)


def path(points, width, z):
    for (x, y), (X, Y) in itertools.pairwise(points):
        a = atan2(Y - y, X - x)
        length = hypot(X - x, Y - y)
        for i in range(ceil(length / 0.51)):
            px = x + (X - x) * i / ceil(length / 0.51)
            py = y + (Y - y) * i / ceil(length / 0.51)
            zz = z(px, py)
            box(px, py, zz - 0.04, 1, width + u(-0.3, 0.3), 0.2, "dirt:c7ac85", a)
            for s in [-1, 1]:
                d = s * u(0.48, 0.63) * width
                box(
                    px - d * sin(a),
                    py + d * cos(a),
                    zz + 0.01,
                    u(0.15, 0.58),
                    u(0.16, 0.41),
                    0.12,
                    "dirt:b79c77",
                    a,
                )


def build():
    with group("River"):
        box(0, 0, -4.11, 240, 294, 0.22, "water:26756a")
    with transform(0, 0, 0, turn):
        with group("Fortress"):
            river_castle.build()
        with group("Four arches"):
            village.bridge()
        with group("Island gardens"):
            grid(-40, -31, 80, 62, 160, 124, garden, "grass:8c9638")
            plant(-10, -6, 0, 10, "oak")
            for x, y in [(-30, 9), (-28, -19), (-32, -5), (32, 7), (31, -8), (22, 22), (-13, 21)]:
                plant(x, y, garden(x, y), u(6, 10), "willow")
            for _ in range(7300):
                x, y = u(-39, 39), u(-30, 30)
                d = island(x, y)
                if d < -3 or d > 4 or (abs(x) < 4 and y < 0):
                    continue
                shore(x, y, garden(x, y), -d + 2)
                if d < -0.28 and r.random() < 0.29:
                    bloom(x, y, garden(x, y))
    with group("Riverbank"):
        grid(-88, -105, 176, 228, 248, 310, ground, "grass:93a33d")
        for i in range(4400):
            x, y = u(-73, 73), u(-63, 78)
            d = field(x, y)
            if d > 4 or d < -4:
                continue
            shore(x, y, ground(x, y), d + 2)
        # Three accents along the river, with oak stands on the far bank.
        for i in range(2000):
            x, y = u(-82, 82), u(-78, 116)
            d = field(x, y)
            if d < 0.6 or (x < -30 and -52 < y < -10) or (x < 39 and x > -30 and y < -25):
                continue
            h = u(4.3, 13.7)
            if d < 3 and r.random() < 0.6:
                plant(x, y, ground(x, y) - 0.45, h, "willow")
            elif d > 4 and sin(x * 0.138 + y * 0.204) + sin(x * 0.21 - y * 0.08) > 0.11:
                plant(x, y, ground(x, y) - 0.64, h, "oak" if r.random() > 0.21 else "bush")
            elif r.random() < 0.3:
                plant(x, y, ground(x, y) - 0.35, u(1.1, 3.6), "bush")
        # Hedgerows and meadow partitions run into the distance.
        for j in (-31, -1, 26):
            for i in range(33):
                y = 47 + i * 1.75
                x = j + 0.27 * (y - 47)
                if field(x, y) > 1:
                    plant(x, y, ground(x, y) - 0.25, u(1.75, 2.65), "bush")
        for i in range(2200):
            x, y = u(-70, 70), u(-60, 75)
            d = field(x, y)
            if d > 0 and d < 12:
                bloom(x, y, ground(x, y))
    with group("Reeds and lily pads"):
        reedbed(ground, 75)
        with transform(0, 0, 0, turn):
            reedbed(garden, 41)
    with group("Village road"), transform(0, 0, 0, turn):
        path([(0, -57.9), (0, -63), (2, -74), (11, -87)], 4.56, lambda x, y: ground(*position(x, y)[:2]))
    with group("Mill and cottages"):
        # Stand the mill on its own masonry quay, beside the western bank.
        with transform(-49.8, -29, 0.09, -0.35):
            box(-1.8, 0, -2.38, 13.5, 10.6, 4.74, "stone:9e947b")
            box(-1.9, 0, -0.12, 13.7, 10.91, 0.25, "stone:c8b69a")
            village.mill()
        for i, (x, y, a) in enumerate(
            [
                (-60, -23, -0.77),
                (-60, -35, -0.41),
                (-42, -44, 0.18),
                (-30, -50, 0.27),
                (39, -50, -0.04),
                (50, -42, 0.43),
                (57, -34, 0.61),
                (-29, 65, 0.26),
                (-14, 64, 0.32),
                (8, 72, -0.29),
                (54, 41, 0.1),
            ]
        ):
            z = ground(x, y)
            if z < -0.4:
                continue
            with transform(x, y, z + 0.36, a):
                box(0, 0, -1.03, 7.65, 5.5, 2.11, "stone:a38b73")
                village.cottage(i % 3)
        for x, y in [
            (-55, -17),
            (-53, -38),
            (-61, -43),
            (-36, -51),
            (-21, -53),
            (36, -55),
            (42, -53),
            (47, -45),
            (57, -41),
        ]:
            plant(x, y, ground(x, y) - 0.35, u(6.1, 10.7), "oak")
