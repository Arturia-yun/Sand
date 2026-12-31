"""Rebuild the Etchu designs from regional notes, without system fonts."""
from pathlib import Path
import json
from math import sin, cos, pi
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent


def path(d):
    return f'<path fill-rule="evenodd" d="{d}"/>'


def group(data, transform):
    return f'<g transform="{transform}">{data}</g>'


def turn(data, n):
    return ''.join(group(data, f'rotate({360*i/n:g})') for i in range(n))


def mirror(data):
    return data + group(data, 'scale(-1 1)')


def circle(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}"/>'


def ring(x, y, r, w):
    return f'<circle cx="{x}" cy="{y}" r="{r}" stroke="black" stroke-width="{w}" fill="none"/>'


def bar(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>'


def stroke(d, w):
    return f'<path d="{d}" stroke="black" stroke-width="{w}" fill="none" stroke-linecap="round"/>'


def cut(ink, holes):
    return ('<defs><mask id="gaps" maskUnits="userSpaceOnUse" x="-550" y="-550" '
            'width="1100" height="1100"><rect x="-550" y="-550" width="1100" '
            'height="1100" fill="white"/><g fill="black">'+holes+'</g></mask></defs>'
            '<g mask="url(#gaps)">'+ink+'</g>')


def futatsuhiki():
    inner = '<defs><clipPath id="inside">'+circle(0,0,439)+'</clipPath></defs>'
    return ring(0,0,449,74)+inner+'<g clip-path="url(#inside)">'+bar(-459,-267,918,212)+bar(-459,55,918,212)+'</g>'


def shuro():
    # Six pairs framing the upright blade. All thirteen grow from one base.
    result = ''
    for i,length in enumerate([894,859,807,755,674,567,473]):
        half = length*.107
        blade = (f'M-4 -80 L{-half+5} {-length*.72} Q{-half-5} {-length*.77} {-half+9} {-length*.82} '
                 f'Q-18 {-length-12} 0 {-length} Q18 {-length-12} {half-9} {-length*.82} '
                 f'Q{half+5} {-length*.77} {half-5} {-length*.72} L4 -80 H-4Z '
                 f'M-3 -92 L-4 {-length+57} L0 {-length+20} L4 {-length+57} L3 -92Z')
        piece = group(path(blade), f'rotate({i*14})')
        result += mirror(piece) if i else piece
    gap = path('M0-239 Q76-141 171-101 Q111-48 77 68 H-77 Q-111-48-171-101 Q-76-141 0-239Z')
    root = path('M0-220 Q70-139 141-97 Q53-27 66 58 Q0 70-66 58 Q-53-27-141-97 Q-70-139 0-220Z')
    return cut(group(result,'translate(0 418)'),group(gap,'translate(0 418)'))+group(root,'translate(0 418)')


def ivy():
    # Three lobes and a small round petiole at their common origin.
    lateral = path('M-34 0C-60-111-137-246-222-204Q-303-216-334-132Q-412-117-413-38'
                   'Q-494 17-469 87Q-508 185-431 221Q-392 305-294 267Q-190 300-156 242'
                   'Q-84 263-49 190Q-7 133-34 0Z')
    lines = stroke('M-19 0Q-216 15-444 205 M-102 16Q-151-150-242-178 '
                   'M-175 40Q-231-95-316-107 M-260 86Q-312-7-390-17 '
                   'M-348 136Q-399 76-451 82 M-85 12Q-146 68-130 194 '
                   'M-163 35Q-224 112-200 230 M-267 91Q-304 158-292 243 '
                   'M-359 145Q-387 190-370 229',12)
    center = path('M0 64 C-96 122-208 219-171 326 Q-172 410-108 414 '
                  'Q-79 468 0 448 Q79 468 108 414 Q172 410 171 326 C208 219 96 122 0 64Z')
    veins = stroke('M0 57V433',13)+mirror(stroke('M0 138Q-64 161-120 264 M0 218Q-86 269-145 349 M0 296Q-61 340-91 392 M0 372L-42 417',12))
    return group(cut(mirror(lateral)+center,mirror(lines)+veins+circle(0,13,56))+circle(0,13,37),'translate(0 -122)')


def tomoe():
    return turn(path('M0-488 C236-488 242-131 32-110 C-111-97-149-211-251-209 '
                     'C-349-209-436-126-487-32 A488 488 0 0 1 0-488Z'),3)


def ishiguro():
    shape = path('M0-145L145 0 0 145-145 0Z')
    return shape+turn(group(shape,'translate(0 -326)'),4)


def yotsume():
    return turn(path('M0-479 L198-281 0-83-198-281Z M0-345 L64-281 0-217-64-281Z'),4)


def iori():
    house = path('M-498-83L0-415 498-83Z')+mirror(bar(-420,-68,136,460))
    leaf = path('M0-107 C-49-106-100-79-100-129 C-100-220 100-220 100-129 C100-79 49-106 0-107Z')
    flower = turn(path('M0-23 C-11-39-49-84-17-94 Q-5-100 0-86 Q5-100 17-94 C49-84 11-39 0-23Z'),8)
    return house+group(turn(leaf,4)+circle(0,0,15)+flower,'translate(0 157) scale(1.37 1.02)')


def gosan():
    # Share the project's paulownia illustration across families.
    src = HERE.parent/'kanto/iwamatsu-gosankiri.svg'
    root = ET.parse(src).getroot()
    for tag in root.iter():
        tag.tag = tag.tag.rsplit('}',1)[-1]
    return ''.join(ET.tostring(e, encoding='unicode') for e in root if e.tag != 'title')



def butterfly():
    wing = path('M-103-43Q-174-12-385-27Q-529-61-442-152Q-464-234-377-256Q-386-314-312-338Q-313-416-244-414Q-200-483-146-456Q-67-465-75-353L-88-126Q-91-83-103-43Z')
    vein = stroke('M-395-236Q-249-110-96-202 M-368-257Q-261-167-101-238 M-392-174Q-288-124-268-18 M-359-159Q-276-101-245-18 M-140-177L-154-14 M-193-164L-217-8 M-305-121L-414-135 M-375-127L-369-21 M-332-123L-329-18',13)
    vein += circle(-159,-379,24)+circle(-235,-352,20)+circle(-279,-304,16)+stroke('M-139-298Q-172-269-206-283',15)
    body = path('M-65-51Q-56-85-17-66Q-1-34-21 3Q-44 36-101 29Q-362 66-478 7Q-456-26-361-8Q-232 11-118-16Q-90-23-65-51Z')+stroke('M-58-48 Q-24-122-46-342 M-37-58 Q-13-81-22-255',12)
    return cut(mirror(body+wing+group(wing,'scale(1 -1)')),mirror(vein+group(vein,'scale(1 -1)')))


def kikko():
    def hexagon(r):
        return 'M'+'L'.join(f'{r*sin(i*pi/3):.3f} {-r*cos(i*pi/3):.3f}' for i in range(6))+'Z'
    shell = path(hexagon(502)+hexagon(363)+hexagon(336)+hexagon(308))
    clover = turn(path('M0-27Q-20-46-49-59C-98-91-51-152 0-112C51-152 98-91 49-59Q20-46 0-27Z'),3)+circle(0,0,17)
    ni = path('M-72-28L64-35 83-12-69-7Z M-93 16L76 7 92 32-88 39Z')
    tsuki = path('M-63 62 L53 54 76 65 72 226 Q62 255 15 218 L40 218 42 81-31 86 L-31 107-34 154 Q-36 212-97 230 Q-53 182-63 62Z M-36 116L19 110 33 132-36 138Z M-39 163L20 156 31 178-39 187Z')
    return shell+group(clover,'translate(0 -127) scale(.88)')+ni+tsuki


def motif(name):
    if name == 'jinbo-upright': return group(futatsuhiki(),'rotate(90)')
    if name == 'jinbo-horizontal': return futatsuhiki()
    if name == 'singular-ivy': return ivy()
    if name == 'sassa-palm': return group(shuro(), 'scale(.88)')
    if name == 'nanatsuwari-yotsume': return yotsume()
    if name == 'five-stones': return ishiguro()
    if name == 'hidari-mitsudomoe': return tomoe()
    if name == 'migi-mitsudomoe': return group(tomoe(),'scale(-1 1)')
    if name == 'maru-mitsuboshi': return ring(0,0,452,60)+circle(0,-213,176)+circle(-185,107,176)+circle(185,107,176)
    if name == 'iori-mokko': return iori()
    if name == 'gosan-kiri': return gosan()
    if name == 'gousu-tatehashi': return ring(-321,0,150,32)+ring(28,0,150,32)+bar(260,-470,87,940)+bar(388,-470,87,940)
    if name == 'gousu-hashi': return ring(0,-128,311,53)+bar(-311,280,622,54)+bar(-311,397,622,54)
    if name == 'mii-butterflies': return butterfly()
    if name == 'kikko-katabami-nigatsu': return kikko()
    raise KeyError(name)


def main():
    items = json.loads((HERE/'notes.json').read_text(encoding='utf8'))
    count = 0
    for key,item in items.items():
        if not key.startswith('etchu-'): continue
        title = escape(f'{item["clan"]} · {item["name"]}')
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-550 -550 1100 1100" fill="black">\n'
               f'<title>{title}</title>\n{motif(item["motif"])}\n</svg>\n')
        ET.fromstring(svg)
        (HERE/(key+'.svg')).write_text(svg,encoding='utf8')
        count += 1
    print(f'Drew {count} Etchu SVGs')

if __name__ == '__main__': main()
