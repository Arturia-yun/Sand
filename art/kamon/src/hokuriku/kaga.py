"""Build the Kaga entries in the Hokuriku catalog from the local source art."""
from pathlib import Path
from math import sin, cos, pi
from xml.etree import ElementTree as ET
from html import escape
import json

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
NS = 'http://www.w3.org/2000/svg'


def original(file):
    svg = ET.parse(SRC / file).getroot()
    for elem in svg.iter():
        elem.tag = elem.tag.removeprefix('{' + NS + '}')
    return ''.join(ET.tostring(c, encoding='unicode') for c in svg if c.tag != 'title')


def path(d):
    return f'<path d="{d}" fill-rule="evenodd"/>'


def g(art, transform):
    return f'<g transform="{transform}">{art}</g>'


def disk(r, x=0, y=0):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}"/>'


def stroke(d, w):
    return f'<path d="{d}" stroke="black" fill="none" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def radiate(n, art):
    return ''.join(g(art, f'rotate({i*360/n:.4f})') for i in range(n))


def plum():
    return radiate(5, disk(165, 0, -308)) + disk(98)


def cranes():
    # Mirrored birds. The circular silhouette is formed by the wing and legs.
    head = path('M-96-301 Q-152-354-200-298 C-311-142-140-95-213 7 '
                'L-121-23 C-136-99-281-143-187-270 Q-160-234-116-252 '
                'L-26-220Z M-147-304a19 19 0 1 0 .1 0Z') + disk(9,-147,-285)
    neck = stroke('M-191-283 C-275-143-168-111-172-42',11)
    breast = path('M-127-14 Q-233-14-315-100 Q-417-37-423 147 '
                  'C-415 272-308 313-204 275 C-112 232-98 145-44 57 Q-6-61-127-14Z')
    mottles = ''
    for row in range(4):
        for j in range(6-row):
            x,y = -334+j*43+row*9, 72+row*47-j*12
            mottles += g(path('M0-22 Q26-13 0 21 Q-26-13 0-22Z'),f'translate({x} {y}) rotate(26)')
    # Individual primaries taper from the shoulder to the circular perimeter.
    feathers = ''
    def polar(deg,r):
        a=pi*deg/180
        return f'{-r*sin(a):.1f} {-r*cos(a):.1f}'
    for j in range(13):
        a,b=1+j*9.7,9.35+j*9.7
        root=76+j*3.3
        d=(f'M{polar(a,471)} A471 471 0 0 0 {polar(b,471)} '
           f'Q{polar((b+root)/2,424)} {polar(root+3.7,334)} '
           f'L{polar(root+1,334)} Q{polar((a+root)/2,412)} {polar(a,471)}Z')
        feathers+=path(d)
    wing = path('M-329-44 C-383-154-338-320-227-333 Q-279-290-257-198 Q-231-125-269-58Z')
    legs=stroke('M-391 223 Q-270 440-68 452 M-229 244 Q-192 306-114 325',16)
    toes=stroke('M-69 452l51-11 M-69 452l43-36 M-69 452l52 13 M-114 325l58-18 M-114 325l67 6 M-114 325l54 29',12)
    # Knock out the feather rows, collar and eye details separately to keep alpha clean.
    incisions = neck + stroke('M-325-68 Q-248 37-157 21 Q-73-4-53 25 M-381 11 Q-323 94-217 61 M-102 30 Q-107 130-172 217',13) + mottles
    mask = ('<defs><mask id="plumage" maskUnits="userSpaceOnUse" x="-540" y="-540" width="1080" height="1080">'
            '<rect x="-540" y="-540" width="1080" height="1080" fill="white"/><g fill="black">'+incisions+'</g></mask></defs>')
    bird=feathers+wing+legs+toes+'<g mask="url(#plumage)">'+breast+head+'</g>'
    sprig = stroke('M0-213 Q-73-308-27-385 M-44-309 L-93-365',9)
    for x,y,r in [(-25,-365,-8),(-87,-351,-38),(-43,-310,-4)]:
        needles = ''.join(g(path('M0 0 Q-16-28 0-61 Q16-28 0 0Z'),f'rotate({ang})') for ang in (-48,0,48))
        sprig += g(needles, f'translate({x} {y}) rotate({r}) scale(.72)')
    return mask+bird+sprig+g(bird+sprig,'scale(-1 1)')


def motif(name):
    if name=='hachiyo': return disk(187)+radiate(7,disk(121,0,-343))
    if name=='left-tomoe': return original('east/utsunomiya-hidari-mitsudomoe.svg')
    if name=='three-tomoe': return g(motif('left-tomoe'),'scale(-1 1)')
    if name=='plain-plum': return plum()
    if name=='tsurumaru': return cranes()
    if name=='maru-tachiaoi': return original('hokuriku/echizen-honda-tachi-aoi.svg')
    if name=='circle-manji':
        ring='<circle r="446" stroke="black" fill="none" stroke-width="61"/>'
        return ring+radiate(4,path('M-44 0 V-194 H-258 V-280 H44 V0Z'))
    if name=='circle-butterfly': return original('kanto/daidoji-maru-agehacho.svg')
    if name=='square-plum':
        return path('M-454-454H454V454H-454Z M-389-389H389V389H-389Z')+g(plum(),'scale(.76)')
    if name=='mokko-plum':
        quadrant='M0-411 C94-411 213-354 230-255 C348-280 500-143 500 0 '
        outline=(quadrant+'C500 143 348 280 230 255 C213 354 94 411 0 411 '
                 'C-94 411-213 354-230 255 C-348 280-500 143-500 0 '
                 'C-500-143-348-280-230-255 C-213-354-94-411 0-411Z')
        return stroke(outline,57)+g(plum(),'scale(.66)')
    if name=='katabami': return original('west/chosokabe-katabami.svg')
    raise ValueError(name)


def main():
    rows=json.loads((HERE/'notes.json').read_text('utf8'))
    for key,row in rows.items():
        if not key.startswith('kaga-'): continue
        svg=(f'<svg xmlns="{NS}" viewBox="-550 -550 1100 1100" fill="black">\n'
             f'<title>{escape(row["clan"])} · {escape(row["name"])}</title>\n{motif(row["motif"])}\n</svg>\n')
        ET.fromstring(svg)
        (HERE/f'{key}.svg').write_text(svg,encoding='utf8')


if __name__ == '__main__':
    main()
