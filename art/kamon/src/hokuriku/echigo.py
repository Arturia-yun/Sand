"""Draw the Echigo entries using this library's traditional motif primitives."""
from pathlib import Path
from math import sin, cos, pi
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET
import importlib.util
import json
import sys

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('kamon_kanto', SRC/'kanto/draw.py')
kanto = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kanto)
shared = kanto.shared
NS, group, path, rect, circle, ring, cut, reuse = (getattr(shared, name) for name in
    ('NS', 'group', 'path', 'rect', 'circle', 'ring', 'cut', 'reuse'))


def rotate(body, count, start=0):
    return ''.join(group(body, f'rotate({start+360*i/count:g})') for i in range(count))


def reflect(body):
    return body + group(body, 'scale(-1 1)')


def stroke(d, width=10):
    return path(d, stroke='black', stroke_width=width, fill='none', stroke_linecap='round', stroke_linejoin='round')


def hanabishi(blades=False):
    petal = path('M-15-48 L-109-144 C-147-186-129-263-71-254 C-55-341 55-341 71-254 '
                 'C129-263 147-186 109-144 L15-48 8-50 7-148 Q0-163-7-148 L-8-50Z')
    flower = rotate(petal, 4)+circle(0,0,35)
    if blades:
        flower += rotate(path('M0-76 L-28-217 0-282 28-217Z'), 4,45)
    return flower


def kikko():
    def side(r):
        return 'M'+'L'.join(f'{r*sin(i*pi/3):.2f} {-r*cos(i*pi/3):.2f}' for i in range(6))+'Z'
    return path(' '.join(side(r) for r in (485,328,296,259)),fill_rule='evenodd')+group(hanabishi(), 'scale(.54)')


def bamboo_sparrows():
    fan = path('M-7 -391 Q-160-344-7-126Z M-69-372Q-168-350-225-309L-92-316Z '
               'M-98-292Q-202-272-230-255L-98-242Z M-241-230Q-136-222-102-121Q-216-151-241-230Z '
               'M-271-260Q-323-209-342-139Q-261-134-211-125Q-278-166-271-260Z')
    bird = path('M-42 61 C-77-24-175 19-210 62 Q-261 47-347-27 C-354 63-299 113-249 125 '
                'C-228 208-173 250-95 230 Q-39 213-41 153Z M-46 81L-4 91-45 110Z '
                'M-243 152Q-184 254-109 248L-64 332Q-187 321-243 152Z '
                'M-78 9Q-98-15-166 9Q-160-45-12-94Q-15-32-78 9Z '
                'M-216 45Q-251 8-190-36Q-183 0-216 45Z')
    # The tall wing arches over the bird's head.
    bird += path('M-211 43Q-211-51-22-113Q-17-42-70 9Q-164-11-211 43Z '
                 'M-249 93Q-380-13-390-103Q-298-84-247 9Z')
    cuts = circle(-84,79,12)+stroke('M-56 119 Q-119 158-214 99 M-183 44 Q-185-48-72-92 '
        'M-144 18Q-127-53-42-102 M-108 12Q-71-45-40-87 M-204 169L-122 283 '
        'M-176 201L-140 287 M-356-85Q-343-19-271 55 M-326-70L-282 5',8)
    return ring(447,88)+reflect(fan)+cut(reflect(bird),reflect(cuts),'shida-feathers')


def bamboo_shoots():
    def joint(a, b, r, s):
        def pt(angle,rad):
            v=angle*pi/180
            return f'{-rad*sin(v):.2f} {rad*cos(v):.2f}'
        return path(f'M{pt(a,r)} Q{pt((a+b)/2,r-12)} {pt(b,r)} '
                    f'L{pt(b,s)} Q{pt((a+b)/2,s+60)} {pt(a,s)}Z')
    cane = ''
    for i,(a,b) in enumerate(zip([2,31,57,82,106,127,145,163],[31,57,82,106,127,145,163,179])):
        w=102-10*i
        cane += joint(a+.5,b-.5,470-w,470)+joint(a,a+2,463-w,476)
    # Leaflets radiate in five sprays above the three shoots.
    leaf = path('M0 2Q-26 36 0 135Q26 42 0 2Z')
    spray = ''.join(group(leaf, f'rotate({x})') for x in range(-72,73,24))
    leaves = reflect(group(spray,'translate(-42 -334) rotate(25) scale(.91)')+
                     group(spray,'translate(-332 -42) rotate(-90) scale(1.06)'))
    leaves += group(spray,'translate(0 -85) scale(1.18)')
    shoot = path('M-37 0L-46-43-22-22-43-78-19-59-23-100 0-133 23-100 19-59 43-78 22-22 46-43 37 0Z')
    crown = path('M0-140L-14-159-10-177 0-159 10-177 14-159Z M-14-134L-38-151-29-126Z M14-134L38-151 29-126Z')
    shoots = group(shoot+crown,'translate(0 320)')+reflect(group(shoot+crown,'translate(-100 305) scale(.72)'))
    root = ''.join(rect(-13,y,26,13) for y in range(352,481,19))
    return reflect(cane)+leaves+shoots+root


def three_heiji():
    bottle = path('M-74-59 L74-59 Q128-3 73 116 L57 150 H-57L-73 116Q-128-3-74-59Z')
    top = path('M-68-108Q-157-107-105-150Q-102-184-57-166Q-12-217 0-178Q12-217 57-166 '
               'Q102-184 105-150Q157-107 68-108L21-88H-21Z')
    contours = reflect(stroke('M-57-44 Q-99-7-51 109 M-14-58Q-31 6-11 116 M-62-89L-96-132 M-37-100L-48-151',7))
    body = cut(top+bottle,contours,'heiji-flutes')
    tie = reflect(stroke('M0-74C-107-119-106-46 0-74 Q-146-82-115 60',11)+
                  path('M-116 48L-143 88Q-117 107-90 88Z')+circle(-116,51,11))
    body += tie+circle(0,-75,16)
    return ''.join(group(body.replace('heiji-flutes',f'heiji-{i}'),f'translate({x} {y}) scale(1.42)')
                   for i,(x,y) in enumerate([(0,-216),(-216,241),(216,241)]))


def kabura():
    root=path('M0 475 C-76 398-296 382-291 187 Q-287 37-160 45 Q-54 53 0 108 '
              'Q54 53 160 45 Q287 37 291 187 C296 382 76 398 0 475Z')
    veins='M0-29L0-410 M-67-331L0-249 67-331 M-52-208L0-125 52-208 '
    leaf=path('M-14 0Q-19-99-53-137Q-87-173-64-224Q-92-282-68-302 '
              'Q-102-365-67-384Q-66-454 0-462Q66-454 67-384Q102-365 68-302 '
              'Q92-282 64-224Q87-173 53-137Q19-99 14 0Z')
    leaf=cut(leaf,stroke(veins,13),'kabura-veins')
    leaves=''.join(group(leaf.replace('kabura-veins',f'radish-{i}'),f'translate({x} {y}) rotate({a}) scale({s})')
                   for i,(x,y,a,s) in enumerate([(0,71,0,1.12),(-35,70,-38,1),(35,70,38,1),(-69,63,-72,.92),(69,63,72,.92)]))
    return cut(root,stroke('M-100 102Q0 176 100 102 M-86 145Q0 200 86 145 M-62 181Q0 213 62 181',9),'kabura-neck')+leaves


def kagome():
    # Six single bars with alternating overlaps interrupt each triangle.
    bar=path('M-348-202H348L292-105H-292Z')
    notch=group(rect(-430,-214,860,122),'rotate(60)')
    bar=cut(bar,notch,'kagome-slit')
    return ring(446,73)+''.join(group(bar.replace('kagome-slit',f'kagome-{i}'),f'rotate({60*i})') for i in range(6))


def feather():
    body=rect(-10,-367,20,732)
    vane=path('M21-323L145-368L125 263L21 318Z')
    cuts=' '.join(f'M12 {y}L157 {y-66}' for y in [-204,-178,-152,132,158,184])
    return body+cut(reflect(vane),reflect(stroke(cuts,8)),'vane-gap')


def wa_kenhanabishi():
    lobe=path('M-473-9 A473 473 0 0 1-9-473 Q-41-48-473-9Z')
    return rotate(lobe,4)+group(hanabishi(True),'scale(.71 .55)')


def ken_karahana():
    petal=path('M-12-81Q-45-88-48-63 C-151-174-190-338-91-373 C-90-472 90-472 91-373 '
                'C190-338 151-174 48-63 Q45-88 12-81L7-155H-7Z')
    blade=path('M0-135Q-6-223-79-315Q-29-344 0-411Q29-344 79-315Q6-223 0-135Z')
    return circle(0,0,62)+rotate(petal,4)+rotate(blade,4,45)


def bars(vertical=False):
    stripe=rect(-426,-202,852,144)+rect(-426,58,852,144)
    disk=circle(0,0,368 if vertical else 321)
    bars=f'<defs><clipPath id="bar-disk">{disk}</clipPath></defs><g clip-path="url(#bar-disk)">{stripe}</g>'
    return ring(419,124)+group(bars,'rotate(90)' if vertical else 'scale(1)')


def motif(name):
    if name=='kikko-hanabishi':return kikko()
    if name=='bamboo-sparrows':return bamboo_sparrows()
    if name=='bamboo-shoots':return bamboo_shoots()
    if name=='chigiri':return group(rect(-152,-152,304,304)+rect(195,-152,304,304)+rect(-152,195,304,304)+rect(-6,-6,298,36)+rect(-6,-6,36,298),'translate(0 -125) rotate(45)')
    if name=='three-heiji':return three_heiji()
    if name=='ichimonji-mitsuboshi':
        return path('M-282-437Q0-408 282-437Q460-389 401-287Q346-218 280-236Q0-290-280-236Q-346-218-401-287Q-460-389-282-437Z')+circle(0,-74,137)+circle(-200,272,137)+circle(200,272,137)
    if name=='kabura':return kabura()
    if name=='maru-man':
        return ring(433,85)+path('M-242-282Q-23-244 205-290Q298-229 214-173Q0-189-231-164Q-274-199-242-282Z '
            'M-175-133Q40-172 195-108L178 242Q96 338 39 221L58-14H-5L-43 249Q-130 333-222 218L-153-37Q-221-54-175-133Z')
    if name=='kagome':return kagome()
    if name=='maru-kikyo':
        petal=path('M-12-75Q-94-117-150-257Q-175-290 0-377Q175-290 150-257Q94-117 12-75L7-172H-7Z')
        return ring(442,82)+rotate(petal,5)+ring(47,18)
    if name=='two-bars':return bars()
    if name=='tate-futatsubiki':return bars(True)
    if name=='wa-kenhanabishi':return wa_kenhanabishi()
    if name=='three-feathers':return ''.join(group(feather().replace('vane-gap',f'vane-{j}'),f'translate({x} 0)') for j,x in enumerate([-304,0,304]))
    if name=='three-stars':return circle(0,-209,208)+circle(-229,188,208)+circle(229,188,208)
    if name=='janome':return ring(315,307)
    if name=='katabami':return reuse('west/chosokabe-katabami.svg')
    if name=='ken-karahana':return ken_karahana()
    if name=='ue':return path('M-169-346Q-63-455 50-359Q88-323 49-193L57-135Q129-146 215-247Q372-181 314-68L59 6V214 '
        'L228 213Q405 162 439 253Q469 365 354 381Q60 348-279 384Q-487 415-428 202Q-317 244-98 221L-90-215Q-88-297-169-346Z')
    return kanto.motif(name)


def main():
    items=json.loads((HERE/'notes.json').read_text('utf8'))
    count=0
    for key,item in items.items():
        if not key.startswith('echigo-'):
            continue
        title=escape(item['clan']+' · '+item['name'])
        svg=(f'<svg xmlns="{NS}" viewBox="-515 -515 1030 1030" fill="black">\n'
             f'<title>{title}</title>\n{motif(item["motif"])}\n</svg>\n')
        ET.fromstring(svg)
        (HERE/(key+'.svg')).write_text(svg,encoding='utf8')
        count+=1
    print(f'Drew {count} Echigo SVGs')


if __name__=='__main__':
    main()
