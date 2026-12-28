"""Z-up procedural mesh kit with named batches and linked instances."""

from contextlib import contextmanager
from math import atan2, cos, hypot, sin, tau

batches = {}
instances = []
pose = (0, 0, 0, 1, 0)
label = "Model"


@contextmanager
def group(name):
    global label
    old = label
    label = name
    try:
        yield
    finally:
        label = old


def position(x, y, z=0):
    X, Y, Z, c, s = pose
    return X + x * c - y * s, Y + x * s + y * c, Z + z


@contextmanager
def transform(x, y, z, a=0):
    global pose
    old = pose
    c, s = pose[3:]
    pose = (*position(x, y, z), c * cos(a) - s * sin(a), s * cos(a) + c * sin(a))
    try:
        yield
    finally:
        pose = old


def place(name, x, y, z, h=1, a=0):
    instances.append((name, position(x, y, z), a + atan2(pose[4], pose[3]), h))


def mesh(verts, faces, mat):
    v, f, m, slots = batches.setdefault(label, ([], [], [], {}))
    start = len(v)
    index = slots.setdefault(mat, len(slots))
    X, Y, Z, c, s = pose
    if pose == (0, 0, 0, 1, 0):
        v.extend(verts)
    else:
        v.extend((X + x * c - y * s, Y + x * s + y * c, Z + z) for x, y, z in verts)
    for face in faces:
        if len(face) >= 3:
            f.append(tuple(i + start for i in face))
            m.append(index)


_cuboid = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def box(x, y, z, w, d, h, mat, a=0):
    c, s = cos(a) * 0.5, sin(a) * 0.5
    xy = [(x + i * c - j * s, y + i * s + j * c) for i, j in ((-w, -d), (w, -d), (w, d), (-w, d))]
    mesh([(u, v, t) for t in (z - h * 0.5, z + h * 0.5) for u, v in xy], _cuboid, mat)


def cyl(x, y, z, r, h, mat, n=24):
    cone(x, y, z, r, r, h, mat, n)


def cone(x, y, z, r1, r2, h, mat, n=24, a=0):
    vs = []
    fs = []
    for r, t in [(r1, z - h * 0.5), (r2, z + h * 0.5)]:
        if r:
            vs.extend((x + r * cos(a + i * tau / n), y + r * sin(a + i * tau / n), t) for i in range(n))
        else:
            vs.append((x, y, t))
    if r1:
        fs.append(tuple(reversed(range(n))))
    if r2:
        fs.append(tuple(range(len(vs) - n, len(vs))))
    for i in range(n):
        j = (i + 1) % n
        if not r1:
            fs.append((0, j + 1, i + 1))
        elif not r2:
            fs.append((i, j, n))
        else:
            fs.append((i, j, j + n, i + n))
    mesh(vs, fs, mat)


def beam(p1, p2, w, mat, d=None):
    x, y, z = (b - a for a, b in zip(p1, p2))
    L = hypot(x, y, z)
    l = hypot(x, y)
    if L < 1e-8:
        return
    if l < 1e-8:
        return box(p1[0], p1[1], (p1[2] + p2[2]) * 0.5, w, d or w, L, mat)
    ux, uy = -y / l, x / l
    vx, vy, vz = -uy * z / L, ux * z / L, l / L
    vs = []
    for X, Y, Z in (p1, p2):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a, b = i * w * 0.5, j * (d or w) * 0.5
            vs.append((X + a * ux + b * vx, Y + a * uy + b * vy, Z + b * vz))
    mesh(vs, _cuboid, mat)
