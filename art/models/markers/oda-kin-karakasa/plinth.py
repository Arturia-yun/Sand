"""Turned lacquer stand, socket and two raised Oda mokkō inlays.

Blender coordinates are in metres with +Z up and −Y front. Dimensions in the
profile tables are millimetres, ordered (radius, height) from bottom to top.
"""
import cmath
from math import cos, sin, pi, tau, radians
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon


ARTWORK = Path(__file__).resolve().parents[3] / 'kamon/src/chubu/oda-mokko.svg'


def _bezier(p, t):
    while len(p) > 1:
        p = [(1 - t) * a + t * b for a, b in zip(p, p[1:])]
    return p[0]


def _curves(path):
    """Read the absolute line and Bézier segments of the project's mon."""
    for cmd, data in re.findall(r'([MLQC])([^A-Z]+)', path.get('d')):
        nums = list(map(float, data.split()))
        pts = [complex(x, y) for x, y in zip(nums[::2], nums[1::2])]
        if cmd != 'M':
            yield [start] + pts
        start = pts[-1]


def _shape(path, far):
    out = []
    for pts in _curves(path):
        distance = sum(abs(a - b) for a, b in zip(pts, pts[1:]))
        n = 1 if len(pts) == 2 else max(1, round(distance / (89 if far else 14)))
        out.extend(_bezier(pts, i / n) for i in range(n))
    if abs(pts[-1] - out[0]) > 1e-6:
        out.append(pts[-1])
    return out


def _stamen(path, anchor, far):
    # Intersect the two parallel curves with the round terminal. This leaves
    # one continuous contour, even between the closely spaced paired dots.
    controls = next(_curves(path))
    tangent = [b - a for a, b in zip(controls, controls[1:])]
    centre = complex(float(anchor.get('cx')), float(anchor.get('cy')))
    radius = float(anchor.get('r'))
    width = float(path.get('stroke-width')) / 2

    def side(sign):
        def offset(t):
            dx = _bezier(tangent, t)
            return _bezier(controls, t) + sign * 1j * width * dx / abs(dx)
        lo, hi = 0., 1.
        for _ in range(32):
            t = (lo + hi) / 2
            if abs(offset(t) - centre) < radius:
                lo = t
            else:
                hi = t
        n = 4 if far else 21
        return [offset(hi + (1 - hi) * i / n) for i in range(n + 1)]

    outer, inner = side(-1), side(1)
    start = cmath.phase(inner[0] - centre)
    sweep = (start - cmath.phase(outer[0] - centre)) % tau
    n = 5 if far else 24
    end = [centre + cmath.rect(radius, start - sweep * i / n) for i in range(1, n)]
    left = inner[::-1] + end + outer
    return left + [-p.conjugate() for p in left[-2:0:-1]]


def _mokko(far):
    src = ET.parse(ARTWORK).getroot()
    lobe, thread, dot, _, petal = src[0]
    shapes = [_shape(lobe, far), _stamen(thread, dot, far), _shape(petal, far)]
    loops = []
    for group in src[:-1]:
        angle = float(group.get('transform').split('(')[1].split(')')[0])
        rot = cmath.rect(1, radians(-angle))
        for shape in shapes:
            # The SVG's vertical axis points down. Keep the solitary petal up.
            pts = [rot * p.conjugate() for p in shape]
            if sum((a.conjugate() * b).imag for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
                pts.reverse()
            loops.append(pts)
    n = 10 if far else 36
    loops.append([cmath.rect(float(src[-1].get('r')), tau * i / n) for i in range(n)])
    return loops


def create_plinth(collection, materials, far=False):
    """Build a self-contained set of single-material meshes. Return the objects."""
    parts = []

    def mesh(name, mat, vertices, faces, smooth=False):
        geo = bpy.data.meshes.new('Plinth | ' + name)
        geo.from_pydata(vertices, [], faces)
        geo.materials.append(materials[mat])
        if smooth:
            geo.polygons.foreach_set('use_smooth', [True] * len(faces))
        geo.update()
        ob = bpy.data.objects.new(geo.name, geo)
        collection.objects.link(ob)
        parts.append(ob)
        return ob

    def turn(name, mat, profile, n, ends='both', centre=(0, 0)):
        # 'loop' closes a turned moulding around its section. The map version
        # shares exact edge rings across finishes and skips the hidden backs.
        dirs = [(sin(tau * i / n), -cos(tau * i / n)) for i in range(n)]
        verts = [((centre[0] + r*x)/1000, (centre[1] + r*y)/1000, z/1000)
                 for r, z in profile for x, y in dirs]
        faces = []
        rows = len(profile)
        for j in range(rows if ends == 'loop' else rows - 1):
            a, b = j*n, ((j+1) % rows)*n
            for i in range(n):
                k = (i+1) % n
                faces.append((a+i, a+k, b+k, b+i))
        count = len(faces)
        if ends in ('both', 'foot'):
            faces.append(tuple(reversed(range(n))))
        if ends in ('both', 'deck'):
            faces.append(tuple(range((rows-1)*n, rows*n)))
        geo = mesh(name, mat, verts, faces, True).data
        for f in geo.polygons[count:]:
            f.use_smooth = False
        # Rounded lip transitions stay smooth. The flat top, underside and
        # narrow recesses retain crisp edges instead of domed interpolations.
        geo.set_sharp_from_angle(angle=radians(38))

    if far:
        n = 52
        turn('Foot', 'lacquer', [(683,0),(713,9)], n, 'foot')
        turn('Lower gold rim', 'gold', [(713,9),(720,10),(720,15),(714,16)], n, 'open')
        turn('Lacquer wall', 'lacquer', [(714,16),(714,61)], n, 'open')
        turn('Upper gold rim', 'gold', [(714,61),(720,64),(720,68),(695,76)], n, 'open')
        turn('Charcoal deck', 'stone', [(695,76)], n, 'deck')
        n = 20
        turn('Socket footing', 'gold', [(180,76),(188,83),(174,95)], n, 'open')
        turn('Socket bell', 'lacquer', [(174,95),(127,101),(99,122),(80,160),(55,247)], n, 'open')
        turn('Socket ferrule', 'gold', [(55,247),(59,251),(59,268),(54,272),(39,272)], n, 'open')
        turn('Socket lining', 'shade', [(39,272),(39,76)], n, 'open')
    else:
        n = 224
        turn('Lacquer drum', 'lacquer', [
            (672,0),(680,.2),(690,1.1),(700,3.1),(707,5.9),(712,9.2),
            (713.4,12),(714,16),(714,61),(713.5,64),(706,70),(695,73),(674,73.5)], n)
        turn('Lower gold rim', 'gold', [
            (708,8.2),(714,8.2),(717.2,8.8),(719.2,9.8),(720,11.2),(720,13),
            (719.4,14.2),(718.3,15.2),(716.4,15.9),(713,16.2),(708,15.8)], n, 'loop')
        turn('Upper gold rim', 'gold', [
            (705,61),(714,61),(716.5,61.4),(718.5,62.3),(719.65,63.6),(720,65),
            (719.8,66.5),(718.9,67.95),(716.8,69.45),(711,72.25),(703,74.8),
            (698,75.65),(695,75.9),(692,75.85),(689,75.25),(688,71)], n, 'loop')
        turn('Rim shadow', 'shade', [(690,74.1),(694,75.6),(693,75.83),(690.6,75.87),(689,75.4)], n, 'loop')
        turn('Charcoal deck', 'stone', [(686,72),(692,74),(692,75.4),(691,75.82),(688,76)], n)
        turn('Fine gold inlay', 'gold', [(665.7,75.8),(669.4,75.79),(669.1,76.17),
                                        (668.6,76.25),(666.4,76.25),(665.95,76.14)], n, 'loop')
        turn('Incised inner line', 'bronze', [(659,75.84),(660.7,75.84),(660.5,76.15),(659.25,76.15)], n, 'loop')

        n = 112
        turn('Socket bell', 'lacquer', [
            (166,75.55),(177,75.75),(184,77.2),(187,79),(188,81),(188,84.4),
            (186.8,86.45),(184.7,87.6),(181.9,88.15),(179.1,89.25),(177,92.3),
            (174.6,94.2),(171.5,95.4),(165.5,96.3),(137,96.55),(133.1,97.15),
            (127,99.05),(119,103.1),(108,111.25),(101.4,117.3),(96.45,123.25),
            (93,129.3),(90.7,135.5),(87.2,138),(84,145),(80,156.3),(74.6,173),
            (68.2,194.1),(62.6,214.4),(58.25,232.1),(55.45,245.55),(55,250),
            (55,267),(51,269),(38.92,269),(38.92,75.55)], n, 'loop')
        turn('Socket footing', 'gold', [(182,79.1),(187.45,79.1),(188.8,79.8),(189.4,81.25),
             (189.4,83.55),(188.65,84.75),(187.15,85.35),(182,85.25)], n, 'loop')
        turn('Socket lower fillet', 'bronze', [(170,89),(178.95,89),(180.3,89.6),(180.9,90.55),
             (180.8,91.3),(179.9,92.2),(178.5,92.45),(175.8,92.45),(170,91.9)], n, 'loop')
        turn('Socket scribed line', 'gold', [(139,96.15),(142.6,96.15),(142.25,96.78),
             (141.85,96.95),(139.55,96.95),(139.15,96.71)], n, 'loop')
        turn('Socket collar', 'bronze', [(84,123.7),(96.45,123.7),(97.6,124),(98.25,124.8),
             (98.6,126.2),(97.7,127.65),(94.75,130.15),(92.5,135.5),(92,137.2),
             (90.95,138.25),(89.2,138.7),(84.1,138.3)], n, 'loop')
        turn('Socket collar lip', 'gold', [(89,135),(93.25,135.05),(94,135.65),(94,136.85),
             (93.5,137.95),(92.3,138.7),(90.75,139.1),(89,138.9)], n, 'loop')
        turn('Socket ferrule', 'gold', [(49,247.4),(55.4,247.4),(57.2,248.1),(57.85,249.3),
             (57.95,251.8),(57.1,253),(56.58,254.7),(56.55,263.4),(57,264.7),(58.3,265.55),
             (58.9,266.6),(58.85,268.4),(58.2,269.6),(56.7,270.95),(54.45,271.8),
             (52.2,272),(42.3,272),(40.4,271.6),(38.92,270.4),(38.92,268),(49,268)], n, 'loop')
        turn('Socket narrow band', 'bronze', [(53,242.7),(56.25,242.7),(56.95,243.5),
             (56.7,244.65),(55.8,245.15),(53,245.15)], n, 'loop')
        for i in range(5):
            a = i * tau / 5
            turn('Socket pin %02d' % (i+1), 'bronze', [(5,96.15),(5.4,96.5),(5.35,97.4),
                 (4.9,98),(3.7,98.65),(2.15,99.1),(.8,99.25)], 28, centre=(156*sin(a),-156*cos(a)))

    loops = _mokko(far)
    for wall in (False, True):
        scale = (.040 if wall else .260) / 996.056532

        def project(p, h):
            x, y = p.real * scale, p.imag * scale
            if not wall:
                return (x, y-.424, .076+h)
            radius = .714+h
            if far:
                # Follow the two adjoining facets of the lower-resolution rim.
                return (x, -radius + abs(x)*sin(pi/52)/cos(pi/52), .03824+y)
            return (radius*sin(x/.714), -radius*cos(x/.714), .03824+y)

        verts, faces = [], []
        for path in loops:
            start, count = len(verts), len(path)
            poly = [Vector((p.real, p.imag, 0)) for p in path]
            tris = tessellate_polygon([poly])
            assert len(tris) == count-2
            front = .00054 if wall else .00072
            verts.extend(project(p, front) for p in path)
            verts.extend(project(p, -.00024) for p in path)
            for a, b, c in tris:
                if (poly[b] - poly[a]).cross(poly[c] - poly[a]).z < 0:
                    b, c = c, b
                faces.append((start+a, start+b, start+c))
                if not far:
                    faces.append((start+count+c, start+count+b, start+count+a))
            for j in range(count):
                a, b = start+j, start+(j+1) % count
                faces.append((a, a+count, b+count, b))
        ob = mesh('Oda mokko | ' + ('front' if wall else 'deck'), 'gold', verts, faces)
        ob['kamon'] = '織田木瓜'
        ob['source'] = 'art/kamon/src/chubu/oda-mokko.svg'
    return parts
