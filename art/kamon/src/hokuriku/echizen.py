"""Echizen. Draw the conventional designs from the regional notes.

The flag's color accents are applied by export.py, keeping one alpha mask
for the player pieces. The drawing itself needs only Python's stdlib.
"""
import json
from math import cos, sin, pi, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent


def path(d):
    return f'<path d="{d}"/>'


def line(d, width):
    return (f'<path d="{d}" fill="none" stroke="black" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def circle(r, x=0, y=0):
    return f'<circle r="{r}" cx="{x}" cy="{y}"/>'


def ring(r, w):
    return f'<circle r="{r}" fill="none" stroke="black" stroke-width="{w}"/>'


def rect(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>'


def trans(data, transform):
    return f'<g transform="{transform}">{data}</g>'


def radial(data, n):
    return ''.join(trans(data, f'rotate({360*i/n})') for i in range(n))


def mask(content, gaps, name):
    return (f'<defs><mask id="{name}" maskUnits="userSpaceOnUse" x="-1100" y="-1100" '
            f'width="2200" height="2200">'
            f'<rect x="-1100" y="-1100" width="2200" height="2200" fill="white"/>'
            f'<g fill="black">{gaps}</g></mask></defs>'
            f'<g mask="url(#{name})">{content}</g>')


def blossom():
    lobe = path('M-5-32 L-60-88 C-99-91-96-141-59-139 '
                'C-62-207 62-207 59-139 C96-141 99-91 60-88 L5-32Z')
    return circle(24) + radial(lobe, 4)


def mokko(rounder=False):
    side = path('M239-109 C290-216 472-182 472 0 C472 182 290 216 239 109 '
                'C333 42 333-42 239-109Z')
    top = path('M-144-193 C-310-238-198-362 0-362 C198-362 310-238 144-193 '
               'C60-227-60-227-144-193Z')
    if rounder:
        side = path('M257-119 C340-221 476-148 476 0 C476 148 340 221 257 119 '
                    'C356 45 356-45 257-119Z')
        top = path('M-155-219 C-285-351-164-388 0-388 C164-388 285-351 155-219 '
                   'C70-256-70-256-155-219Z')
    frame = line('M-272 0 C-272-103-148-107-158-147 C-70-207 70-207 158-147 '
                 'C148-107 272-103 272 0 C272 103 148 107 158 147 '
                 'C70 207-70 207-158 147 C-148 107-272 103-272 0Z',17)
    flower = frame + trans(blossom(), 'scale(1.28 .85)')
    return radial(top + side, 2) + (trans(flower,'scale(1.065 1.135)') if rounder else flower)


def mitsu_mokko():
    return ''.join(trans(mokko(),f'translate({x} {y}) scale(.493)')
                   for x,y in [(0,-190),(-246,190),(246,190)])


def tatewaku_flag():
    # Mon at 55.9% of flag height. The waves span the width of the fabric.
    wave = ('M-500-60 C-390-1-277-1-167-60 S57-119 167-60 '
            'S390-1 500-60')
    clipped = ('<defs><clipPath id="band">'+rect(-500,-190,1000,400)+'</clipPath></defs>'
               '<g clip-path="url(#band)">'+line(wave,73)+'</g>')
    return (trans(clipped,'translate(0 -1290)') +
            trans(clipped.replace('band','lower-band'),'translate(0 -1060) scale(1 -1)') +
            trans(mokko(True),'scale(.86)'))


def bars(heavy=True):
    h=138 if heavy else 102
    off=148 if heavy else 123
    area=rect(-500,-off-h/2,1000,h)+rect(-500,off-h/2,1000,h)
    return (ring(428,88 if heavy else 66) + '<defs><clipPath id="disk">'+circle(423)+
            '</clipPath></defs><g clip-path="url(#disk)">'+area+'</g>')


def katabami():
    leaf=path('M0-64 C-84-102-190-214-157-295 C-130-358-53-353 0-285 '
              'C53-353 130-358 157-295 C190-214 84-102 0-64Z')
    return ring(433,80) + radial(leaf,3) + circle(40)


def izutsu():
    return radial(rect(-462,-310,924,142),4)


def goose(open_beak, label):
    wings = path('M0 226 Q-153 1-466 0 Q-276-198 0-71 Q276-198 466 0 Q153 1 0 226Z')
    head = path('M-122-213 C-10-337 139-257 181-152 Q81-158 0-92 L-70-125Z')
    details = circle(27,-45,-200) + line('M6-232 Q64-188-2-144',11)
    beak = (path('M-125-204 L-178-203 -117-176Z M-109-166 L-176-150 -90-140Z')
            if open_beak else path('M-123-203 L-178-154 -91-142Z'))
    return wings + mask(head,details,label)+circle(14,-45,-200)+beak


def geese(enclosed=False):
    birds=trans(goose(True,'upper'),'translate(0 -239) scale(.94)')+trans(goose(False,'lower'),'translate(0 265)')
    return ring(446,65)+trans(birds,'scale(.64)') if enclosed else birds


def hexagon(r):
    xy=' '.join(f'{r*sin(i*pi/3):.3f},{-r*cos(i*pi/3):.3f}' for i in range(6))
    return f'<polygon points="{xy}"/>'


def hex_ring(r,w,label):
    return mask(hexagon(r),hexagon(r-w),label)


def uraume(enclosed=False):
    plum = radial(circle(163,0,-289),5)
    if enclosed:
        return hex_ring(484,52,'frame')+trans(plum,'scale(.70)')
    return plum


def kikyo():
    petal=path('M-38-61 L-166-246 Q-212-309-129-370 L0-478 '
               'L129-370 Q212-309 166-246 L38-61 Q0-91-38-61Z')
    return circle(55)+radial(petal + line('M0-42 V-148',10),5)


def kikko():
    out=''
    for i,(x,y) in enumerate([(0,-210),(-242.487,210),(242.487,210)]):
        data=hex_ring(282,74,'hex'+str(i)) + hex_ring(195,16,'trim'+str(i))
        data+=trans(blossom(),'scale(.756 .582)')
        out+=trans(data,f'translate({x} {y})')
    return out


def crossed_feathers():
    def feather(label):
        outer=path('M-109-249 A109 107 0 0 1 109-249 L109 249 '
                   'A109 107 0 0 1-109 249Z')
        gaps=rect(-23,-370,46,740)
        gaps+=radial(''.join(line(f'M-120 {x}L-20 {x+100}',10) for x in (-263,-221,-179)),2)
        gaps+=radial(''.join(line(f'M120 {x}L20 {x+100}',10) for x in (-263,-221,-179)),2)
        gaps+=line('M-96-308 Q-105-357 0-346 Q105-357 96-308',7)
        return mask(outer,gaps,label)+rect(-11,-363,22,726)
    low=trans(feather('down'),'rotate(-45)')
    high=trans(feather('up'),'rotate(45)')
    return ring(430,88)+mask(low,trans(rect(-120,-345,240,690),'rotate(45)'),'cross')+high


def butterflies():
    def half(idx):
        fore=path('M-19-432 Q-65-485-105-433 Q-153-474-197-417 '
                  'Q-243-437-278-377 Q-330-385-356-316 Q-419-296-406-218 '
                  'Q-465-180-443-125 Q-490-83-468-21 Q-291-44-127-15 '
                  'Q-39-165-46-268 Q-66-363-19-432Z')
        cuts=line('M-397-217 Q-250-72-65-189 M-406-232 Q-242-87-63-205',9)
        cuts+=line('M-418-145 Q-312-88-261-76 M-250-103 Q-202-78-189-39 '
                   'M-185-109 Q-154-80-149-42 M-131-122 Q-100-100-102-79',8)
        for x,y in [(-99,-358),(-181,-343),(-255,-305),(-324,-251)]:
            cuts+=circle(19,x,y)+line(f'M{x-27} {y+13}q27 49 54 0 M{x-29} {y+43}q29 46 58 0',8)
        shape=mask(fore,cuts,'wing-'+idx)
        for x,y in [(-99,-358),(-181,-343),(-255,-305),(-324,-251)]:
            shape+=circle(10,x,y)
        trunk=path('M-474 0 Q-328-103-94-67 Q-37-65-37 0 Q-37 65-94 67 Q-328 103-474 0Z')
        seams=line('M-428 0 H-158 M-136-62 Q-260-16-259 0 Q-260 16-136 62 '
                   'M-233-66 Q-333-22-333 0 Q-333 22-233 66',9)
        body=mask(trunk,seams,'trunk-'+idx)
        feeler=line('M-42-12 Q-7-142-21-286',10)+circle(12,-21,-292)
        eye=ring(16,8)
        wings=shape + trans(shape.replace('wing-'+idx,'hind-'+idx),'scale(1 -1)')
        outer=trans(trunk,'translate(23 0) scale(1.09 1.23)')
        return (mask(wings,outer,'gap-'+idx) + body +
                feeler+trans(feeler,'scale(1 -1)') +trans(eye,'translate(-50 -70)')+trans(eye,'translate(-50 70)'))
    return half('l')+trans(half('r'),'scale(-1 1)')


def aoi_leaf(index):
    leaf=path('M0 0 C-128 110-293 1 0-193 C293 1 128 110 0 0Z')
    vein=line('M0-195 V-3',5)
    half=line('M0-19 L76-145 M0-17 Q83-57 117-102 M0-12 Q87-2 141-49 '
              'M21-54 L24-174 M44-92 L48-155 M35-39 L100-130 '
              'M66-21 L117-73 M93-28 L146-24 M32-8 L127 13 M65-56 L137-64',4)
    gap=vein+half+trans(half,'scale(-1 1)')
    return mask(leaf,gap,'aoi'+str(index)) + circle(14,0,-11)


def aoi():
    group=''
    for i in range(3):
        stem=path('M-19-202 Q-136-276-118-352 Q-189-315-128-249 Q-109-237-19-194Z')
        leaf=trans(aoi_leaf(i),'translate(0 -211) scale(1.02 -1.02)')
        group+=trans(leaf+stem,f'rotate({120*i})')
    return ring(441,72)+group


def standing_aoi():
    leaves=trans(aoi_leaf(0),'translate(0 -172) scale(.94 .98)')
    stalk=path('M-7-187 L-7 331 L-116 331 Q-39 254-30 180 Q-24 72-178 32 L-178 15 '
               'Q-79 26-22 96 L-22-187Z')
    leaves+=trans(aoi_leaf(1),'translate(-171 7) rotate(-90)')
    leaves+=trans(aoi_leaf(2),'translate(171 7) rotate(90)')
    return ring(435,81)+leaves+stalk+trans(stalk,'scale(-1 1)')


SHAPES = {
    'mitsu-mokko':mitsu_mokko, 'mokko':mokko, 'hitotsu-mokko':lambda:mokko(True),
    'tatewaku-flag':tatewaku_flag, 'futatsuhiki':bars, 'maru-futatsuhiki':lambda:bars(False),
    'maru-mokko':lambda:ring(430,78)+trans(mokko(),'scale(.786)'), 'maru-katabami':katabami,
    'izutsu':izutsu, 'futatsu-karigane':geese, 'maru-karigane':lambda:geese(True),
    'kikko-uraumebachi':lambda:uraume(True), 'uraumebachi':uraume, 'kikyo':kikyo,
    'mitsu-kikko':kikko, 'kuginuki':lambda:trans(mask(rect(-336,-336,672,672),rect(-63,-63,126,126),'hole'),'rotate(45)'),
    'mukai-cho':butterflies, 'maru-takanoha':crossed_feathers,
    'mitsuba-aoi':aoi, 'tachi-aoi':standing_aoi,
}


def main():
    notes=json.loads((HERE/'notes.json').read_text(encoding='utf-8-sig'))
    for key,record in notes.items():
        if not key.startswith('echizen-'):
            continue
        art=SHAPES[record['motif']]()
        area='-530 -1480 1060 1920' if record['kind']=='banner' else '-520 -520 1040 1040'
        title=escape(record['clan']+' · '+record['name'])
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{area}" fill="black">\n<title>{title}</title>\n{art}\n</svg>\n'
        root=ET.fromstring(svg)
        ids=[elem.get('id') for elem in root.iter() if 'id' in elem.attrib]
        assert len(set(ids))==len(ids),key
        (HERE/(key+'.svg')).write_text(svg,encoding='utf-8')


if __name__=='__main__':
    main()
