"""Wakasa crests. Geometry is in local coordinates, with no external assets."""
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
import json

HERE = Path(__file__).resolve().parent


def path(d):
    return f'<path d="{d}" fill-rule="evenodd"/>'


def circle(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}"/>'


def ring(r, width):
    return f'<circle r="{r}" fill="none" stroke="black" stroke-width="{width}"/>'


def group(body, transform):
    return f'<g transform="{transform}">{body}</g>'


def repeat(body, count):
    return ''.join(group(body, f'rotate({i*360/count:g})') for i in range(count))


def subtract(body, holes, name):
    return (f'<defs><mask id="{name}" maskUnits="userSpaceOnUse" x="-560" y="-560" '
            'width="1120" height="1120"><rect x="-560" y="-560" width="1120" height="1120" '
            f'fill="white"/>{holes}</mask></defs><g mask="url(#{name})">{body}</g>')


def hanabishi():
    petal = path('M-49 -78 L-186 -223 C-270 -320 -174 -400 -89 -397 '
                 'C-60 -487 60 -487 89 -397 C174 -400 270 -320 186 -223 '
                 'L49 -78 Q0 -108 -49 -78 Z')
    return group(repeat(petal, 4), 'scale(1 .8)') + circle(0, 0, 50) + repeat(
        path('M-9 -44V-157H9V-44Z'), 4)


def awaya():
    # Two levels of concentric wave crests cut through the lower-left rim.
    leaf = path('M-466 203 A538 538 0 0 1 466 203 L194 360 '
                'A224 224 0 0 0 -194 360Z')
    holes = circle(227, 102, 88)
    for x, y in [(-93, 260), (-325, 320), (-209, 328)]:
        if x == -209:
            holes = subtract(holes, circle(x, y, 97), 'breakers')
        for r in (97, 76, 55):
            holes += group(ring(r, 10), f'translate({x} {y})')
    face = subtract(leaf, holes, 'waves')
    # The hinge is offset slightly to keep the lower terminals legible.
    ribs = ''.join(group(path('M-12 -204H12L6 -6H-6Z'), f'rotate({a})')
                   for a in (-58, -29, 0, 29))
    ribs += group(
        path('M-15 -541H15L6 -6H-6Z'), 'rotate(64)')
    ends = ''.join(group(path('M-6 1L-15 81A15 15 0 0 0 15 81L6 1Z'), f'rotate({a})')
                   for a in (-58, -29, 0, 29, 57))
    pivot = group(ribs+ends+circle(0, 0, 11), 'translate(0 472)')
    return group(face+pivot+group(hanabishi(), 'translate(0 -332) scale(.65 .67)'), 'scale(.91)')


def tomoe(left):
    swirl = path('M0 -466C218 -466 223 -142 20 -115 '
                 'C-86 -100 -132 -164 -239 -158Q-398 -149 -466 0 '
                 'A466 466 0 0 1 0 -466Z')
    return group(repeat(swirl, 3), 'scale(1 1)' if left else 'scale(-1 1)')


def kinoshita():
    ray = path('M-40 -219 L-26 -469 A470 470 0 0 1 26 -469 L40 -219 Z')
    return repeat(ray, 12) + ring(207, 38) + group(tomoe(True), 'scale(.36)')


def asano(right):
    # Figure 6 of Kyoto Archaeology leaflet 448 has the visible quill at lower right.
    # Strip the background feather underneath the full breadth of the upper feather.
    body = path('M-131 -246A131 131 0 0 1 131 -246V181Q131 305 0 322Q-131 305 -131 181Z')
    cuts = path('M-14 -390H14V341H-14Z')
    for y in (-114, -76, -38, 147, 185):
        barb = path(f'M4 {y}l147 -147v14L4 {y+14}Z')
        cuts += barb + group(barb, 'scale(-1 1)')
    def feather(direction, name):
        vane = subtract(body, cuts, name) + path('M-6 -353H6L10 367Q0 381 -10 367Z')
        return group(vane, f'rotate({direction})')

    under = feather(45, 'rear-barbs')
    front = feather(-45, 'front-barbs')
    gap = group(path('M-143 -290H143V290H-143Z'), 'rotate(-45)')
    return ring(437, 78) + group(subtract(under, gap, 'overlap')+front,
                                  'scale(1 1)' if right else 'scale(-1 1)')


def omodaka():
    # Edo-period fan with the three arrowhead lobes opening below the paper.
    fan = path('M-478 -283 A956 956 0 0 1 478 -283L302 22Q0 -90 -302 22Z')
    top = path('M-85 45V-109Q-83 -228 0 -328Q83 -228 85 -109V45Z')
    leaf = path('M-60 -71 Q-244 29 -278 329Q-141 155 0 92Q141 155 278 329 '
                'Q244 29 60 -71 Z')
    stalk = path('M-12 -332H12V95H-12Z')
    rib = path('M-320 -50L-286 -55L22 382Q30 401 6 410Z')
    ribs = rib + group(rib, 'scale(-1 1)') + circle(0, 386, 23)
    return (subtract(fan+ribs, top+leaf, 'leaf-clearance') +
            subtract(group(top+leaf, 'scale(.83)'), stalk, 'leaf-vein'))


def design(name):
    if name == 'takeda-waribishi':
        pair = path('M0 -326L230 -172L0 -18L-230 -172Z M27 0L257 -154L487 0L257 154Z')
        return repeat(pair, 2)
    if name == 'takeda-hanabishi':
        return hanabishi()
    if name == 'henmi-sankaibishi':
        stack = path('M0 -335L197 -208L132 -165L275 -70L194 -16L343 82L0 310 '
                     'L-343 82L-194 -16L-275 -70L-132 -165L-197 -208Z')
        return ring(422, 110) + stack
    if name == 'henmi-junigiku':
        petal = path('M-16 -95 L-91 -352 C-138 -516 138 -516 91 -352 L16 -95 Q0 -107 -16 -95Z')
        return repeat(petal, 12)+circle(0, 0, 75)
    if name == 'awaya-hanabishi-ogi':
        return awaya()
    if name == 'numata-migi-mitsudomoe':
        return tomoe(False)
    if name == 'numata-hidari-mitsudomoe':
        # The printed Kenmon Shokamon shows narrow, elongated tails.
        swirl = path('M0 -412C189 -382 198 -142 26 -114 '
                     'Q-86 -100 -139 -193 C-309 -187 -518 20 -361 306 '
                     'C-605 16 -376 -478 0 -412Z')
        return repeat(swirl, 3)
    if name == 'niwa-sujikai':
        bar = path('M-77 -470H77V470H-77Z')
        return group(bar, 'rotate(-45)') + group(bar, 'rotate(45)')
    if name in ('asano-hidari-takanoha', 'asano-migi-takanoha'):
        return asano(name == 'asano-migi-takanoha')
    if name == 'asano-ogi-omodaka':
        return omodaka()
    if name == 'kinoshita-hiashi':
        return kinoshita()
    if name == 'kyogoku-hira-yotsume':
        return repeat(path('M13 13H429V429H13Z M180 180V262H262V180Z'), 4)
    raise KeyError(name)


def main():
    items = json.loads((HERE/'notes.json').read_text('utf8'))
    for key, item in items.items():
        if key.startswith('wakasa-'):
            title = escape(item['clan'] + ' · ' + item['name'])
            body = design(item['motif'].removeprefix('wakasa-'))
            svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-550 -550 1100 1100" fill="black">\n'
                   f'<title>{title}</title>\n{body}\n</svg>\n')
            ET.fromstring(svg)
            (HERE/(key+'.svg')).write_text(svg, encoding='utf8')


if __name__ == '__main__':
    main()
