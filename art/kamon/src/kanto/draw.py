"""Draw Kanto additions from traditional motif descriptions.

Independent vector work. Reference images are not embedded or traced.
The neighboring notes.json is authoritative. Shared traditional shapes reuse
this library's original SVGs. Run before ../export.py after recipe changes.
"""
import importlib.util
import json
from math import sin, cos, pi
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SRC = HERE.parent
spec = importlib.util.spec_from_file_location('kamon_koshin_shapes', SRC/'koshin/draw.py')
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)
group, path, circle, rect, ring, cut, reuse = (getattr(shared, k) for k in
    ['group','path','circle','rect','ring','cut','reuse'])
NS = shared.NS


def ellipse(x, y, rx, ry):
    return f'<ellipse cx="{x:.3f}" cy="{y:.3f}" rx="{rx:.3f}" ry="{ry:.3f}"/>'


def without_ring(relative):
    root = ET.parse(SRC/relative).getroot()
    first = list(root)[0]
    assert first.tag.rsplit('}', 1)[-1] == 'circle' and first.get('fill') == 'none'
    root.remove(first)
    for e in root.iter():
        e.tag = e.tag.removeprefix('{'+NS+'}')
    return ''.join(ET.tostring(e, encoding='unicode') for e in root)


def clipped_bars(vertical=False):
    bars = ''.join(rect(-460, -296+i*210, 920, 174) for i in range(3))
    body = (f'<defs><clipPath id="inner-disk">{circle(0,0,392)}</clipPath></defs>'
            f'<g clip-path="url(#inner-disk)">{bars}</g>')
    if vertical:
        body = group(body, 'rotate(90)')
    return ring(443, 90)+body


def two_tomoe():
    seam = path('M-480 0 C-390-310-40-267 0 0 C40 267 390 310 480 0',
                fill='none',stroke_width=34,stroke_linecap='round')
    return cut(circle(0,0,450),seam,'two-tomoe-seam')


def single_tomoe():
    half = path('M-450 0 A450 450 0 0 1 450 0 C390 310 40 267 0 0 '
                'C-40-267-390-310-450 0Z')
    seam = path('M-480 0 C-390-310-40-267 0 0 C40 267 390 310 480 0',
                fill='none',stroke_width=27,stroke_linecap='round')
    return cut(half,seam,'single-tomoe-seam')


def left_three():
    return reuse('east/utsunomiya-hidari-mitsudomoe.svg')


def outline_three():
    root = ET.fromstring('<svg>'+left_three()+'</svg>')
    for e in root.iter('path'):
        e.set('fill','none')
        e.set('stroke','black')
        e.set('stroke-width','23')
        e.set('stroke-linejoin','round')
    return group(''.join(ET.tostring(e,encoding='unicode') for e in root),'scale(.94)')


def nine_tomoe():
    body = group(left_three(),'scale(.38)')
    for i in range(8):
        a = 2*pi*i/8
        body += group(left_three(), f'translate({347*sin(a):.3f} {-347*cos(a):.3f}) scale(.225)')
    return body


def double_sujikai():
    pair = rect(-89,-484,65,968)+rect(24,-484,65,968)
    under, over = group(pair,'rotate(-29)'), group(pair,'rotate(29)')
    holes = group(rect(-105,-520,210,1040),'rotate(29)')
    return group(cut(under,holes,'crossing-gap')+over,'scale(.86)')


def ota_kikyo():
    petal = path('M0-61 C-68-120-82-243 0-395 C82-243 68-120 0-61Z')
    return ring(448,58)+''.join(group(petal,f'rotate({i*72})') for i in range(5))+circle(0,0,36)


def crossed_arrows():
    shaft = rect(-19,-405,38,832)
    head = path('M0-481 L-91-301 0-341 91-301Z')
    feather = path('M-28 161 L-136 247-136 424-28 335Z M28 161L136 247 136 424 28 335Z')
    veins = ''.join(path(f'M-32 {y}L-130 {y+77} M32 {y}L130 {y+77}',fill='none',stroke_width=9)
                    for y in [202,248,294])
    arrow = shaft+head+cut(feather,veins,'arrow-feathers')
    lower = group(arrow,'rotate(-36)')
    upper = group(arrow.replace('arrow-feathers','arrow-feathers-2'),'rotate(36)')
    return group(cut(lower,group(rect(-32,-480,64,960),'rotate(36)'),'arrow-crossing')+upper,'scale(.84)')


def ginkgo_pair():
    leaf = path('M-371-26 Q-445-72-410-130 Q-462-189-397-225 '
                'Q-438-294-361-315 Q-370-383-288-382 Q-253-453-180-414 '
                'Q-112-466-62-410 Q-2-444 34-385 Q80-410 103-348 '
                'Q144-361 159-311 Q168-246 139-178 C91-83-7-37-122-39 '
                'Q24 6 187-65 L199-34 Q0 61-189 18 Q-294-10-371-26Z')
    veins = ''.join(path(f'M-151-26 Q{x} {y} {xx} {yy}',fill='none',stroke_width=9,stroke_linecap='round')
                    for x,y,xx,yy in [(-350,-58,-395,-124),(-315,-101,-385,-218),
                        (-259,-145,-349,-307),(-204,-177,-278,-374),(-146,-180,-177,-400),
                        (-91,-171,-61,-393),(-54,-142,31,-373),(-22,-110,95,-333),(4,-84,132,-293)])
    half = cut(leaf,veins,'ginkgo-upper')
    other = group(half.replace('ginkgo-upper','ginkgo-lower'),'rotate(180)')
    return group(half+other,'rotate(-8) scale(.96)')


def wisteria(up=True):
    body = ''
    for side in [-1,1]:
        def point(a,rx,ry): return (side*rx*sin(a),-ry*cos(a))
        def xy(p): return f'{p[0]:.3f} {p[1]:.3f}'
        # Segmented flower clusters surround a continuous narrow stem.
        for j in range(14):
            a=.12+j*2.55/14+.012
            b=.12+(j+1)*2.55/14-.012
            m=(a+b)/2
            outer0,outer1=point(a,439,466),point(b,439,466)
            inner0,inner1=point(a,352,388),point(b,352,388)
            body += path(f'M{xy(inner0)} L{xy(outer0)} Q{xy(point(m,449,477))} {xy(outer1)} L{xy(inner1)}Z')
        pts=[point(.12+i*2.60/56,337,375) for i in range(57)]
        body += path('M'+' L'.join(xy(p) for p in pts),fill='none',stroke='black',stroke_width=15,stroke_linecap='round')
    leaf = path('M0 368 C-112 268-118 74 0-23 C118 74 112 268 0 368Z')
    body += cut(leaf,path('M0 346V5',fill='none',stroke_width=10),'fuji-leaf')
    sideleaf = path('M-10 382 C-91 377-287 341-369 230 C-196 185-76 267-10 382Z')
    sideleaf = cut(sideleaf,path('M-32 366Q-173 279-338 238',fill='none',stroke_width=10),'fuji-side-leaf')
    body += sideleaf+group(sideleaf.replace('fuji-side-leaf','fuji-side-leaf-r'),'scale(-1 1)')
    body += circle(0,384,26)
    return group(body,('' if up else 'rotate(180) ')+'scale(.98)')


def three_coins():
    coin = ring(134,21)+cut(circle(0,0,115),rect(-18,-18,36,36),'coin-hole')
    return ''.join(group(coin.replace('coin-hole',f'coin-hole-{i}'),f'translate({x} 0)')
                   for i,x in enumerate([-318,0,318]))


def five_eyes():
    one = shared.square_eye(0,0,260,43)
    return ''.join(group(one,f'translate({x} {y})') for x,y in
                   [(0,-282),(-282,0),(0,0),(282,0),(0,282)])


def oak_leaf():
    body = path('M0 70 Q-118 6-130-85 L-150-112-132-147-149-178-124-209 '
                'L-130-243-103-269-100-307-68-327-43-364 0-402 '
                'L43-364 68-327 100-307 103-269 130-243 124-209 '
                'L149-178 132-147 150-112 130-85 Q118 6 0 70Z')
    veins = path('M0 60V-367 M0 31Q-100-39-109-113 M0 2Q100-68 109-143 '
                 'M0-47Q-100-122-97-207 M0-87Q100-151 91-247 '
                 'M0-145Q-58-205-60-298 M0-178Q58-229 48-324',
                 fill='none',stroke_width=8,stroke_linecap='round')
    return cut(body,veins,'oak-leaf')


def three_oak():
    body = ring(452,55)
    for i in range(3):
        leaf = oak_leaf().replace('oak-leaf',f'oak-leaf-{i}')
        body += group(group(leaf,'translate(0 -38) scale(.79)'),f'rotate({i*120})')
    return body


def fan_surface():
    body = ''
    r,apex = 758,330
    for i in range(9):
        a = (-37+i*74/9)*pi/180+.003
        b = (-37+(i+1)*74/9)*pi/180-.003
        x1,y1,x2,y2 = r*sin(a),apex-r*cos(a),r*sin(b),apex-r*cos(b)
        body += path(f'M0 {apex} L{x1:.4f} {y1:.4f} A{r} {r} 0 0 1 {x2:.4f} {y2:.4f}Z')
    return body


def cypress_fan(with_bars=False):
    body,rivets = fan_surface(),''
    for i in range(9):
        a = (-37+(i+.5)*74/9)*pi/180
        rivets += ellipse(697*sin(a),330-697*cos(a),8,11)
    if with_bars:
        rivets += ''.join(rect(-520,y,1040,23) for y in [-255,-124,7])
    body = cut(body,rivets,'fan-rivets')
    cord = path('M-340-216 C-375-10-376 101-278 173 Q-160 209-177 310 '
                'M-340-151 Q-429 41-374 126 M-278 173Q-256 251-317 267',
                fill='none',stroke='black',stroke_width=13,stroke_linecap='round')
    body += cord+group(cord,'scale(-1 1)')
    for side in [-1,1]:
        for x,y in [(177,315),(316,276),(374,137)]:
            body += group(path('M0 0Q-38 30-23 59Q0 77 23 59Q38 30 0 0Z'),
                          f'translate({side*x} {y}) scale(.7)')
    body += circle(0,330,23)
    body += path('M-21 347L-87 396-65 420 0 365 65 420 87 396 21 347Z')
    return group(body,'scale(.97)')


def gunbai_bamboo():
    outer = path('M-42-415 C-134-405-250-437-352-365 C-458-282-460-143-435-21 '
                 'C-404 178-232 335-42 342Z M42-415 C134-405 250-437 352-365 '
                 'C458-282 460-143 435-21 C404 178 232 335 42 342Z')
    body = cut(outer,group(outer,'scale(.82 .86)'),'gunbai-frame')+rect(-27,-451,54,892)
    leaf = path('M0 0 C30-61 67-124 106-157 C103-92 55-27 0 0Z')
    branch = path('M-82 263 Q-345 61-170-327',fill='none',stroke='black',stroke_width=16)
    for x,y in [(-189,-235),(-231,-50),(-183,135)]:
        for a in [-101,-64,-25,16,57]:
            branch += group(leaf,f'translate({x} {y}) rotate({a}) scale(.67)')
    for side in [-1,1]:
        body += group(branch,f'scale({side} 1)')
    return body


def holly_pair():
    left = path('M-36 349 C-129 337-245 306-323 255 L-294 211-388 189-344 135 '
                'L-430 84-372 36-432-32-355-61-383-143-305-143-309-224 '
                'L-236-201-217-301-157-263-104-388-79-286-7-335 '
                'L-20-229 27-258-11-166 32-171-2-91 31-74-10-9 '
                'L15 12-21 83 0 108-40 171-16 204-63 267Z')
    veins = path('M-45 320 Q-226 112-110-323 M-58 275L-285 246 M-81 211L-331 178 '
                 'M-105 139L-364 78 M-126 60L-360-27 M-133-25L-324-124 '
                 'M-134-115L-269-201 M-101 205L-8 114 M-121 107L-5-2 '
                 'M-131 10L-4-81 M-127-83L-6-163 M-118-169L-23-235',
                 fill='none',stroke_width=11,stroke_linecap='round')
    left = cut(left,veins,'holly-left')
    right = group(left.replace('holly-left','holly-right'),'scale(-1 1)')
    return group(left+right,'scale(.96)')


def kiku_one_bar():
    petal = path('M-16-35 C-41-121-75-275-62-365 C-51-437 51-437 62-365 C75-275 41-121 16-35Z')
    body = ''.join(group(petal,f'rotate({i*22.5})') for i in range(16))+circle(0,0,41)
    return cut(body,rect(-470,-39,940,78),'kiku-crossbar-clear')+rect(-452,-20,904,40)


def flower_suhama():
    lobe = path('M-45 60L-45-133Q-45-160-89-177Q-148-201-137-247 '
                'L-119-293 0-381 119-293 137-247Q148-201 89-177 '
                'Q45-160 45-133L45 60Z')
    return circle(0,0,105)+''.join(group(lobe,f'rotate({i*72})') for i in range(5))


def mokko_one_bar():
    outer = path('M0-448 C101-448 204-403 220-318 C355-338 437-251 427-139 '
                 'C484-93 484 93 427 139 C437 251 355 338 220 318 '
                 'C204 403 101 448 0 448 C-101 448-204 403-220 318 '
                 'C-355 338-437 251-427 139 C-484 93-484-93-427-139 '
                 'C-437-251-355-338-220-318 C-204-403-101-448 0-448Z')
    return cut(outer,group(outer,'scale(.80 .76)'),'mokko-border')+rect(-373,-45,746,90)


def ivy():
    blade = path('M0 349 C-40 251-150 201-225 181 L-211 113-335 139-303 49 '
                 'L-406 31-333-40-389-91-291-106-304-196-217-170 '
                 'L-194-266-119-224-85-328-29-284 0-407 29-284 '
                 'L85-328 119-224 194-266 217-170 304-196 291-106 '
                 'L389-91 333-40 406 31 303 49 335 139 211 113 '
                 'L225 181C150 201 40 251 0 349Z')
    veins = path('M0 309V-346 M0 171L-300-39 M0 171L300-39 M0 71L-181-212 '
                 'M0 71L181-212 M-101 98L-277 115 M101 98L277 115',
                 fill='none',stroke_width=12,stroke_linecap='round')
    return ring(452,55)+group(cut(blade,veins,'ivy-veins'),'scale(.88)')


def facing_butterflies():
    wing = path('M-40-43 C-157-95-108-379-257-391 C-377-405-466-275-399-188 '
                'C-467-168-474-79-411-42 C-474 24-442 113-365 122 '
                'C-391 217-309 267-241 225 C-218 326-123 304-106 225 '
                'Q-36 173-40-43Z')
    veins = path('M-71 82Q-180 28-263-234 M-88 109Q-216 105-341-42 '
                 'M-104 156Q-208 178-290 192 M-140-71Q-276-132-355-122 '
                 'M-171-148Q-280-242-293-301',fill='none',stroke_width=15,stroke_linecap='round')
    left = cut(wing,veins,'facing-left')
    left += path('M-47-39Q-17-86-51-106Q-82-119-90-88 L-78 201Q-61 236-49 201Z')
    left += path('M-62-97Q-130-172-122-208 M-50-99Q-8-169 19-166',fill='none',stroke='black',stroke_width=11)
    return group(left+group(left.replace('facing-left','facing-right'),'scale(-1 1)'),'scale(.99)')


def wisteria_tomoe():
    def point(t,offset=0):
        a=(-90+280*t)*pi/180
        r=130+300*t+offset
        return (r*cos(a),r*sin(a))
    def xy(p): return f'{p[0]:.3f} {p[1]:.3f}'
    arm=''
    for j in range(32):
        a,b=(j+.10)/32,(j+.90)/32
        m=(a+b)/2
        arm += path(f'M{xy(point(a,-31))}L{xy(point(a,43))} '
                    f'Q{xy(point(m,49))} {xy(point(b,43))}L{xy(point(b,-31))}Z')
    arm += path('M'+' L'.join(xy(point(i/100,-45)) for i in range(101)),
                fill='none',stroke='black',stroke_width=13,stroke_linecap='round')
    leaf=path('M0-30C-43-56-55-111 0-169C55-111 43-56 0-30Z')
    leaf=cut(leaf,path('M0-42V-150',fill='none',stroke_width=8),'fuji-center-leaf')
    return circle(0,0,28)+''.join(group(arm+leaf.replace('fuji-center-leaf',f'fuji-center-leaf-{i}'),f'rotate({i*120})') for i in range(3))


def water_aoi():
    heart = path('M0 0 C-178-92-152-277-41-248 Q-7-239 0-206 '
                 'Q7-239 41-248 C152-277 178-92 0 0Z')
    water = path('M-308 196H186Q266 196 266 243Q266 290 186 290H-151 '
                 'Q-197 290-197 324Q-197 355-148 355H159',
                 fill='none',stroke='black',stroke_width=27,stroke_linecap='round')
    body = ring(452,57)+water
    for x,y,s in [(0,-127,.91),(-202,15,.70),(202,15,.70)]:
        body += rect(x-10,y-25,20,205-y)
        body += group(heart,f'translate({x} {y}) scale({s})')
    return body


def hachiman_banner():
    # Independently drawn brush-shaped strokes. No fonts or museum pixels used.
    hachi = path('M-93-4 L-3 29Q-78 222-262 313L-302 284Q-163 138-93-4Z '
                 'M86-7L149-13Q148 97 212 178Q257 246 333 288L287 334 '
                 'Q121 272 80 110Z')
    hata = path('M-333-291L-266-278-272 343-326 370Z '
                'M-421-178L-379-196-213-196-174-165-180 192-226 214-227-143 '
                'L-374-143-374 215-420 233Z '
                'M-160-295Q89-302 266-363L305-312Q115-243-142-250Z '
                'M30-275L85-278 83 88 31 105Z '
                'M-146-190L-113-223-37-136-70-95Z '
                'M208-236L261-207 156-114 115-135Z '
                'M-171-91L-150-133 300-133 323-90Z '
                'M-4-94L34-61Q-48 62-166 114L-192 73Q-81 0-4-94Z '
                'M107-96Q209 9 332 46L305 101Q167 42 76-59Z '
                'M-125 132L-73 114 252 114 278 148 271 377 222 391 '
                'L222 159-73 159-73 391-125 407Z '
                'M-92 241H245V281H-92Z M-95 350H245V391H-95Z '
                'M43 149H92V366H43Z')
    return group(hachi,'translate(0 -442) scale(1.10)')+group(hata,'translate(0 206) scale(1.02)')


def motif(name):
    if name == 'miura-three-bars': return clipped_bars()
    if name == 'three-vertical-bars': return ''.join(rect(x,-433,194,866) for x in [-345,-97,151])
    if name == 'maru-three-vertical-bars': return clipped_bars(vertical=True)
    if name == 'two-tomoe': return two_tomoe()
    if name == 'three-left-tomoe': return left_three()
    if name == 'nine-tomoe': return nine_tomoe()
    if name == 'outline-three-tomoe': return outline_three()
    if name == 'double-sujikai': return double_sujikai()
    if name == 'up-wisteria': return wisteria()
    if name == 'down-wisteria': return wisteria(False)
    if name == 'flat-four-eyes': return ''.join(shared.square_eye(x,y,298,50) for x in [-160,160] for y in [-160,160])
    if name == 'uesugi-sasa': return reuse('chubu/uesugi-sasa.svg')
    if name == 'moon-three-bars': return group(shared.crescent(),'translate(0 -194) scale(.68)')+''.join(rect(-325,y,650,72) for y in [190,291,392])
    if name == 'ota-kikyo': return ota_kikyo()
    if name == 'crossed-arrows': return crossed_arrows()
    if name == 'paired-ginkgo': return ginkgo_pair()
    if name == 'three-coins': return three_coins()
    if name == 'five-eyes': return five_eyes()
    if name == 'ashikaga-two-bars': return reuse('kinki/ashikaga-futatsuhiki.svg')
    if name == 'maru-three-oak': return three_oak()
    if name == 'cypress-fan': return cypress_fan()
    if name == 'fan-three-bars': return cypress_fan(True)
    if name == 'gunbai-bamboo': return gunbai_bamboo()
    if name == 'gosan-kiri': return without_ring('kinki/toyotomi-maru-gosan.svg')
    if name == 'onakaguro':
        return ring(444,44)+'<defs><clipPath id="band-disk">'+circle(0,0,442)+'</clipPath></defs><g clip-path="url(#band-disk)">'+rect(-460,-255,920,510)+'</g>'
    if name == 'nasu-one-bar': return ring(444,61)+path('M-398-43Q-221-26-27-53Q151-81 398-35L398 35Q145 12-27 34Q-217 58-398 35Z')
    if name == 'plain-one-bar': return rect(-448,-64,896,128)
    if name == 'kiku-one-bar': return kiku_one_bar()
    if name == 'paired-holly': return holly_pair()
    if name == 'maru-nail-puller': return ring(452,54)+group(shared.nail_puller(),'scale(.81)')
    if name == 'oboro-moon':
        holes = circle(0,0,288)+circle(-675,0,375)+circle(675,0,375)
        return cut(rect(-450,-300,900,600),holes,'oboro-clear')
    if name == 'one-bar-single-tomoe': return rect(-365,-451,730,93)+group(single_tomoe(),'translate(0 92) scale(.77)')
    if name == 'flower-suhama': return flower_suhama()
    if name == 'tachibana': return without_ring('chubu/ii-tachibana.svg')
    if name == 'mokko-one-bar': return mokko_one_bar()
    if name == 'maru-ivy': return ivy()
    if name == 'facing-butterflies': return facing_butterflies()
    if name == 'wisteria-tomoe': return wisteria_tomoe()
    if name == 'igeta-tachibana': return (rect(-390,-340,780,59)+rect(-390,281,780,59)+rect(-338,-393,59,786)+rect(279,-393,59,786)+group(without_ring('chubu/ii-tachibana.svg'),'scale(.55)'))
    if name == 'three-water-aoi': return water_aoi()
    if name == 'thick-ring': return ring(380,187)
    if name == 'maru-sword-katabami':
        base = group(reuse('west/chosokabe-katabami.svg'),'scale(.63)')
        blade = path('M0-393L-25-301-17-161H17L25-301Z')
        return ring(452,54)+base+''.join(group(blade,f'rotate({i*120+60})') for i in range(3))
    if name == 'hachiman-banner': return hachiman_banner()
    return shared.motif(name)


def main():
    items = json.loads((HERE/'notes.json').read_text('utf-8'))
    for key,item in items.items():
        view = '-510 -820 1020 1640' if item['kind'] == 'banner' else '-550 -550 1100 1100'
        svg = (f'<svg xmlns="{NS}" viewBox="{view}" fill="black">\n'
               f'<title>{item["clan"]} · {item["name"]}</title>\n{motif(item["motif"])}\n</svg>\n')
        ET.fromstring(svg)
        (HERE/(key+'.svg')).write_text(svg,encoding='utf8')
    print(f'Drew {len(items)} Kanto SVGs')


if __name__ == '__main__':
    main()
