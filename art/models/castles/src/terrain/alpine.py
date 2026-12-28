"""Autumn in a high pass. All elevations are relative to the outer gate."""

from math import atan2, cos, hypot, sin
from random import Random

import numpy as np
from forts import alpine as alpine_castle
from kit import beam, box, group, mesh
from land import plant, rock


def road():
    # Catmull-Rom curve, running downhill from under the gate arch.
    p = np.array(
        [
            (-20, -16, 0),
            (-20, -19, 0),
            (-20, -22.4, -0.23),
            (-18, -25.7, -0.86),
            (-13, -27.1, -1.55),
            (-2, -26.1, -2.93),
            (11, -24.1, -4.34),
            (20, -24.3, -5.38),
            (24.6, -27, -6.14),
            (24, -31.3, -6.92),
            (18, -33.3, -7.61),
            (8, -33.4, -8.5),
            (-5, -34.7, -9.63),
            (-18, -38, -11.2),
            (-36, -37, -13),
            (-48, -42, -14.6),
            (-65, -55, -17.5),
            (-83, -67, -20),
        ]
    )
    parts = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = np.linspace(0.0, 1.0, int(np.linalg.norm(c - b) * 4) + 2, endpoint=False)[:, None]
        parts.append(
            b + (0.5 * t) * ((c - a) + t * ((2 * a - 5 * b + 4 * c - d) + t * (-a + 3 * b - 3 * c + d)))
        )
    return np.concatenate(parts)


def trail(path):
    # Road crown and softened edges. The outer retaining wall is topped with
    # low blocks and alternating stretches of rough-hewn timber rail.
    rail = None
    prev_dist = -5
    dist = 0
    profile = [
        (-2.05, -0.64),
        (-1.94, -0.032),
        (-1.6, 0.015),
        (-1.25, 0.02),
        (-0.84, 0.014),
        (-0.45, 0.045),
        (0.45, 0.045),
        (0.84, 0.014),
        (1.25, 0.02),
        (1.6, 0.015),
        (1.94, -0.032),
        (2.05, -0.64),
    ]
    verts = []
    n = len(profile)
    for i, (x, y, z) in enumerate(path):
        dx, dy, _ = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        if i:
            dist += hypot(x - path[i - 1, 0], y - path[i - 1, 1])
        a = atan2(dy, dx)
        verts.extend((x - w * sin(a), y + w * cos(a), z + e) for w, e in profile)
        if dist - prev_dist < 1.99 or dist < 7 or dist > 111:
            continue
        prev_dist = dist
        side = 1 if dist > 59 else -1
        u, v = x - side * 2.04 * sin(a), y + side * 2.04 * cos(a)
        if 8 < dist < 38 or 47 < dist < 56 or 66 < dist < 95:
            box(u, v, z + 0.41, 0.19, 0.19, 1.37, "wood:60402a", a)
            if rail:
                for dz in (0.42, 0.87):
                    beam((u, v, z + dz), (rail[0], rail[1], rail[2] + dz), 0.14, "wood:8c643c")
            rail = (u, v, z)
        else:
            rail = None
            box(u, v, z - 0.27, 0.58, 0.46, 1.65, "stone:9c8d75", a)
            box(u, v, z + 0.55, 0.67, 0.51, 0.16, "stone:b9ac92", a)
    cols = [
        "94765a",
        "bc9d70",
        "d5b684",
        "b6976d",
        "d2b484",
        "d6bd91",
        "d2b484",
        "b6976d",
        "d5b684",
        "bc9d70",
        "94765a",
    ]
    for j, col in enumerate(cols):
        mesh(verts, [(i, i + n, i + n + 1, i + 1) for i in range(j, len(verts) - n, n)], "dirt:" + col)


def build():
    with group("Fortress"):
        alpine_castle.build()
    rng = Random(162)
    rng2 = np.random.default_rng(543)
    path = road()
    with group("The pass road"):
        trail(path)
    # Piecewise spacing gives the crest and traverses most of the vertex budget.
    X = np.arange(-84, 84.1, 0.6)
    Y = np.r_[
        np.arange(-220, -60, 3),
        np.arange(-60, 41, 0.56),
        np.arange(42, 131, 1.1),
        np.arange(132, 230, 3),
    ]
    x, y = np.meshgrid(X, Y)
    x += rng2.uniform(-0.13, 0.13, x.shape)
    y += rng2.uniform(-0.13, 0.13, y.shape)

    def smooth(t):
        t = np.clip(t, 0.0, 1.0)
        return t * t * (3 - 2 * t)

    def noise(period):
        u = x / period + 45.57
        v = y / period + 54.3
        a = np.floor(u).astype(int)
        b = np.floor(v).astype(int)
        u = smooth(u - a)
        v = smooth(v - b)
        g = rng2.uniform(-1.0, 1.0, (512, 512))
        return (1 - v) * (g[a, b] * (1 - u) + g[a + 1, b] * u) + v * (
            g[a, b + 1] * u + g[a + 1, b + 1] * u
        )

    broad = noise(19.0)
    hill = noise(7.6)
    blocks = noise(3.4)
    detail = noise(1.35)
    relief = 4.3 * broad + 2.5 * hill + 1.2 * blocks + 0.5 * detail

    # Convex ward outlines expanded as signed half-space offsets.
    def offset(poly):
        return np.maximum.reduce(
            [
                ((x - u) * (s - v) - (y - v) * (r - u)) / hypot(r - u, s - v)
                for (u, v), (r, s) in zip(poly, poly[1:] + poly[:1])
            ]
        )

    dl = offset(alpine_castle.lower)
    dm = offset(alpine_castle.middle)
    du = offset(alpine_castle.upper)
    edge = np.minimum(np.minimum(dl, dm), du)
    # Where the gorge turns east, the forest opens onto a glacial stream.
    river = y - (83 + 11 * np.sin(x * 0.047 + 0.25) + 5 * np.sin(0.085 * x - 1.2))
    bank = abs(river) - 11.0 - 2.1 * np.sin(0.12 * x) - 1.45 * hill - 0.8 * blocks
    bottom = -36.0
    h = (
        bottom
        + np.minimum(1, np.maximum(0, (bank + 4) * 0.18)) * relief * 0.61
        + np.maximum(-5, bank * 0.64)
    )
    h = np.minimum(h, -15 + relief * 0.87 - 0.06 * y + 0.16 * x)
    h = np.where(river > 0, bottom + np.maximum(-4.0, bank * 0.73) + relief * 0.88, h)
    h = np.where(bank < 9, bottom + np.maximum(-5.0, bank * 0.7) + smooth((bank + 2) / 10) * relief, h)
    h = np.where(y < 24, np.minimum(h, -11 + 0.18 * x + relief), h)
    h = np.maximum(h, -16 + relief - 0.19 * abs(x - 7) - 0.41 * abs(y + 12))
    for delta, elev in [(du, 16), (dm, 8), (dl, 0)]:
        d = np.maximum(delta - 0.7, 0)
        bump = relief * 0.72 + 1.15 * blocks + 0.47 * detail
        z = elev - 1.29 - 0.42 * d - 1.38 * np.maximum(0, d - 4) + smooth((d - 0.3) / 7) * bump
        h = np.maximum(h, z)
        h = np.minimum(h, elev - 0.48 + 4.2 * np.maximum(delta, 0))
    # Keep a narrow, graded bench on each side of the hairpin.
    near = (y < -12) & (y > -71) & (x < 40)
    u, v = x[near], y[near]

    def closest(curve):
        sq = np.full(len(u), 1.0e6)
        grade = np.zeros_like(sq)
        for px, py, pz in curve[::2]:
            ds = (u - px) ** 2 + (v - py) ** 2
            grade = np.where(ds < sq, pz, grade)
            sq = np.minimum(ds, sq)
        dist = np.full_like(h, 1000.0)
        dist[near] = np.sqrt(sq)
        road_z = np.zeros_like(h)
        road_z[near] = grade
        return dist, road_z

    split = np.argmax(path[:, 0])
    ua, za = closest(path[: split + 1])
    ub, zb = closest(path[split:])
    dist = np.minimum(ua, ub)
    f = smooth((ua - 2.65) / np.maximum(ua + ub - 5.3, 0.01))
    road_z = np.where(ua + ub < 5.5, np.where(ua < ub, za, zb), za + (zb - za) * f)
    road_z += smooth((dist - 2.58) * 0.66) * (0.67 * blocks + 0.42 * detail)
    h += smooth((9.0 - dist) / 6.0) * (road_z - 0.16 + detail * 0.067 - h)
    h = np.where((dl < 0.4) & (y < -18), np.minimum(-0.12, h), h)
    # A mix of steep granite, lateral bedding, grass ledges, and river gravel.
    sy, sx = np.gradient(h, Y, X)
    steep = np.hypot(sx, sy)
    mask = steep + 0.25 * detail + 0.19 * hill - 0.35 * smooth((river - 10) / 8)
    mat = np.where((mask > 0.90) | ((edge < 1.8) & (dist > 4)), 3, 0)
    mat = np.where((mat == 0) & (broad + 0.75 * hill + 0.4 * blocks > 0.42), 1, mat)
    mat = np.where((mat == 0) & (broad + 0.73 * blocks < -0.55), 2, mat)
    mat = np.where((mat == 3) & (blocks + 0.52 * hill + detail * 0.52 > 0.25), 4, mat)
    mat = np.where((mat == 3) & (broad + 0.63 * hill < -0.28), 5, mat)
    mat = np.where((dist < 2.42 + 0.12 * detail) | (bank < 2.4 + hill), 6, mat)
    mat = np.where((mat == 6) & (bank < -0.5), 7, mat)
    colors = [
        "grass:96a04d",
        "grass:ac9e53",
        "grass:738948",
        "rock:766f66",
        "rock:948878",
        "rock:57595a",
        "dirt:ad9168",
        "rock:668889",
    ]
    pts = np.stack((x, y, h), axis=-1).reshape(-1, 3)
    w = len(X)
    with group("Granite and pasture"):
        for idx, color in enumerate(colors):
            j, i = np.nonzero(mat[:-1, :-1] == idx)
            k = i + j * w
            quads = np.stack([k, k + 1, k + w + 1, k + w], axis=1)
            keep, order = np.unique(quads.ravel(), return_inverse=True)
            mesh(pts[keep].tolist(), order.reshape(-1, 4).tolist(), color)
    with group("Glacial water"):
        mesh(
            [(-90, 38, bottom), (90, 38, bottom), (90, 136, bottom), (-90, 136, bottom)],
            [(0, 1, 2, 3)],
            "water:508c8d",
        )
    visible = (abs(x) < 76) & (0.588 * y + 0.809 * (h - 12) > -59) & (0.588 * y + 0.809 * (h - 12) < 51)
    with group("Fractured crags"):
        ids = np.column_stack(
            np.nonzero((dist > 3.1) & (dist < 4.91) & (y < -26) & (x > -40) & (x < 28))
        )
        rng2.shuffle(ids)
        for j, i in ids[:250]:
            r = rng.uniform(0.22, 1.05)
            rock(
                x[j, i],
                y[j, i],
                h[j, i] - 0.24 * r,
                r * 1.57,
                0.68 * r,
                r * rng.uniform(0.38, 1.38),
                rng.choice(colors[3:6]),
                rng.uniform(-0.16, 0.27),
            )
            if rng.random() < 0.4:
                plant(x[j, i], y[j, i], h[j, i] - 0.11, rng.uniform(0.44, 1.21), "bush")
        exposed = ((steep > 0.84) & (edge > 2.5) & (edge < 26) & (dist > 4.8)) | (
            (abs(bank) < 4.9) & (h > bottom - 0.95)
        )
        ids = np.column_stack(np.nonzero(exposed & visible))
        rng2.shuffle(ids)
        for j, i in ids[:1150]:
            r = min(float(dist[j, i]) - 0.9, float(edge[j, i]) - 0.8, rng.uniform(0.47, 3.6))
            if abs(bank[j, i]) < 5:
                r *= 0.45
            if r < 0.21:
                continue
            k = rng.choice(colors[3:6])
            rock(
                x[j, i],
                y[j, i],
                h[j, i] - 0.28 * r,
                rng.uniform(0.72, 1.42) * r,
                0.76 * r,
                r * rng.uniform(0.69, 1.66),
                k,
                0.2 + rng.uniform(-0.34, 0.34),
            )
    with group("High forest"):
        forest = (edge > 3.7) & (bank > 1.4) & (dist > 4.4) & (steep < 1.19) & visible
        ids = np.column_stack(np.nonzero(forest))
        rng2.shuffle(ids)
        placed = set()
        for j, i in ids:
            px, py, z = x[j, i], y[j, i], h[j, i]
            if (-29 < px < 25 and py < -10) or (abs(px) < 39 and -17 < py < 0):
                continue
            if -39 < px < 33 and py < 10 and edge[j, i] < 10:
                continue
            if hill[j, i] + 0.6 * broad[j, i] < -0.56 and rng.random() < 0.89:
                continue
            cell = round(px / 2.9), round(py / 2.9)
            if cell in placed:
                continue
            placed.add(cell)
            kind = "larch" if 0.5 * blocks[j, i] + 0.6 * broad[j, i] + rng.random() > 0.82 else "pine"
            size = rng.uniform(5.9, 14.3) * (1.18 if abs(px) > 47 else 0.93)
            plant(px, py, z - 0.44, size, kind)
            if len(placed) >= 1050:
                break
        ids = np.column_stack(
            np.nonzero((edge > 1.9) & (dist > 2.71) & (bank > 1.0) & (steep < 1.34) & visible)
        )
        rng2.shuffle(ids)
        for j, i in ids[:430]:
            plant(x[j, i], y[j, i], h[j, i] - 0.18, rng.uniform(0.6, 2.25), "bush")
