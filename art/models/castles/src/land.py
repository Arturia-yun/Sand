"""Landscape details and linked plants for the three valleys."""

from math import cos, sin, tau
from random import Random

from kit import group, instances, mesh, place
from trees import tree

rng = Random(563874)


def plant(x, y, z, h, kind="oak"):
    variant = rng.randrange(5)
    key = f"@{kind}.{variant}"
    place(key, x, y, z - 0.025 * h, h, rng.random() * tau)


def populate():
    for key in sorted({item[0] for item in instances}):
        if key.startswith("@"):
            kind, k = key[1:].split(".")
            with group(key):
                tree(0, 0, 0, 1, kind, int(k))


def rock(x, y, z, rx, ry, rz, mat="rock:77746c", a=0):
    n = rng.randint(5, 8)
    u = rng.uniform
    outline = [
        (
            cos(i * tau / n + u(-0.19, 0.19)) * u(0.74, 1.17),
            sin(i * tau / n + u(-0.19, 0.19)) * u(0.74, 1.17),
        )
        for i in range(n)
    ]
    verts = []
    faces = []
    c = cos(a)
    s = sin(a)
    dx = u(-0.4, 0.4)
    dy = u(-0.4, 0.4)
    for j, (r, t) in enumerate(((0.72, -1), (1, u(-0.42, 0.12)), (0.87, 0.63), (0.52, 0.91))):
        for i, (px, py) in enumerate(outline):
            X = rx * (px * r + dx * t + u(-0.08, 0.08))
            Y = ry * (py * r + dy * t + u(-0.08, 0.08))
            verts.append((x + c * X - s * Y, y + s * X + c * Y, z + rz * (t + u(-0.14, 0.14))))
            if j:
                k = (j - 1) * n + i
                l = (j - 1) * n + (i + 1) % n
                faces.extend([(k, l, l + n), (k, l + n, k + n)])
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n * 3, n * 4))]
    mesh(verts, faces, mat)
