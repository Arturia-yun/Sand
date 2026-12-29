"""Draw the Koshin additions from traditional motif descriptions.

Uses the Python standard library. No reference-site image is embedded or traced.
The flat notes.json is authoritative for the catalog and the motif used here.
Run this script before ../export.py after changing a motif recipe.
"""
import json
from math import cos, sin, pi
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
NS = 'http://www.w3.org/2000/svg'


def group(body, transform=''):
    return f'<g transform="{transform}">{body}</g>'


def path(d, **attrs):
    extra = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<path d="{d}" {extra}/>'


def circle(x, y, r):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}"/>'


def ring(r=460, width=44):
    return f'<circle r="{r}" fill="none" stroke="black" stroke-width="{width}"/>'


def rect(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>'


def reuse(relative):
    root = ET.parse(SRC / relative).getroot()
    for element in root.iter():
        element.tag = element.tag.removeprefix('{'+NS+'}')
    return ''.join(ET.tostring(e, encoding='unicode') for e in root)


def cut(body, holes, ident):
    return (f'<defs><mask id="{ident}" maskUnits="userSpaceOnUse" '
            'x="-520" y="-520" width="1040" height="1040">'
            '<rect x="-520" y="-520" width="1040" height="1040" fill="white"/>'
            f'<g fill="black" stroke="black">{holes}</g></mask></defs>'
            f'<g mask="url(#{ident})">{body}</g>')


def spoke_wheel(n=7):
    body = ring(436, 68) + ring(338, 24) + ring(85, 35)
    for i in range(n):
        body += group(rect(-21, -403, 42, 315), f'rotate({i*360/n:.6f})')
    return body


def stars(n=8, orbit=335, satellite=105, core=162):
    return circle(0, 0, core) + ''.join(
        circle(orbit*sin(2*pi*i/n), -orbit*cos(2*pi*i/n), satellite) for i in range(n))


def crescent():
    return path('M-255-350 A440 440 0 1 1-365-165 '
                'A348 348 0 1 0-255-350Z')


def moon_stars():
    # The crescent and its star remain separate silhouettes.
    return crescent() + circle(-206, -222, 94)


def eight_moon():
    return ''.join(circle(339*sin(2*pi*i/8), -339*cos(2*pi*i/8), 107) for i in range(8)) + group(crescent(), 'scale(.35)')


def triple_diamond():
    return path('M0-395 L240-248 155-198 338-83 235-21 450 112 '
                'L0 395-450 112-235-21-338-83-155-198-240-248Z')


def square_eye(x, y, outer, inner):
    o, j = outer/2, inner/2
    return path(f'M{x-o} {y-o}h{outer}v{outer}h{-outer}Z '
                f'M{x-j} {y-j}v{inner}h{inner}v{-inner}Z', fill_rule='evenodd')


def four_eyes():
    body = ''.join(square_eye(x, y, 298, 50) for x in (-160,160) for y in (-160,160))
    return group(body, 'rotate(45) scale(1.05)')


def nail_puller():
    return group(square_eye(0, 0, 635, 108), 'rotate(45)')


def stones(n=4):
    if n == 3:
        return rect(-100,-363,200,200)+rect(-331,-105,200,200)+rect(131,-105,200,200)
    return ''.join(rect(x,y,260,260) for x in (-277,17) for y in (-277,17))


def upper_character(short=False):
    body = path('M-41-327 Q-5-346 33-311 L25 247 371 247 '
                'Q406 244 417 278 L413 309 -412 309 -415 272 Q-401 246-370 247 '
                'L-38 247Z')
    if short:
        body += path('M94-268 Q132-245 127-210 Q119-189 96-207 L78-221 80-237 99-225 102-241Z')
    else:
        body += path('M15-132 L242-132 274-104 264-63 16-63Z')
    return body


def moon_character():
    body = path('M-234-354 H249 V274 Q249 345 181 354 L89 354 66 302 156 301 '
                'Q181 301 181 274 V-290 H-159 V24 Q-157 244-261 359 L-307 323 '
                'Q-236 203-234 24Z')
    return body + rect(-169,-127,358,54) + rect(-169,69,358,54)


def kikyo():
    petal = path('M-12-34 C-60-86-172-158-177-273 C-172-336-85-351 0-427 '
                 'C85-351 172-336 177-273 C172-158 60-86 12-34 '
                 'L8-187 -8-187Z')
    body = ''.join(group(petal, f'rotate({i*72})') for i in range(5))
    return body + ring(44, 17)


def fan_pine():
    # Three fan-shaped pine crowns and the supporting trunk.
    body = path('M-26-347H26L40 304 Q154 364 281 306 L299 335 '
                'Q163 425 7 347 Q-146 415-298 336 L-280 306 Q-143 365-41 304Z')
    for y, sx, sy in [(-250,.57,.60),(-46,.76,.76),(170,1,.85)]:
        crown = path('M-310 75 Q-349 6-301-31 Q-311-100-246-112 '
                     'Q-235-169-176-158 Q-128-216-76-189 Q0-243 76-189 '
                     'Q128-216 176-158 Q235-169 246-112 Q311-100 301-31 '
                     'Q349 6 310 75Z')
        veins = ''.join(path(f'M0 78L{x} {yy}', fill='none', stroke_width=10)
                        for x,yy in [(-281,-9),(-224,-94),(-149,-145),(-73,-176),(0,-195),(73,-176),(149,-145),(224,-94),(281,-9)])
        body += group(cut(crown,veins,f'pine{y+300}'), f'translate(0 {y}) scale({sx} {sy})')
    return ring() + group(body,'scale(.79)')


def bamboo():
    trunk = path('M-43-423 L43-423 43 414 Q0 437-43 414Z')
    holes = ''.join(rect(-43,y,86,12) for y in (-287,-74,153,381)) + path('M-22-405V399 M21-405V399',fill='none',stroke_width=5)
    body = cut(trunk,holes,'bamboo-stem')
    leaf = path('M0 0 C54-34 142-28 207 0 C142 28 54 34 0 0Z')
    leaf = cut(leaf, path('M21 0H179',fill='none',stroke_width=4),'bamboo-leaf')
    for ident,(x,y,angles) in enumerate([(-16,-238,[-150,-110,-70,-30,10,50,90]),
                                       (12,22,[-175,-137,-99,-61,-23]),
                                       (15,206,[-60,-17,26])]):
        for j,angle in enumerate(angles):
            item=leaf.replace('bamboo-leaf',f'bamboo-leaf-{ident}-{j}')
            body += group(item,f'translate({x} {y}) rotate({angle}) scale(1.27)')
    return body


def goose():
    return path('M0 102 Q-149-98-397-157 Q-203-171-17-20 '
                'L-1-65 Q9-92 42-74 L98-42 45-26 34 8 '
                'Q183-164 399-155 Q167-91 0 102Z')


def two_geese():
    return group(goose(),'translate(0 -113) scale(.98)') + group(goose(),'translate(0 159) scale(.98)')


def tomoe_three_head():
    # Three comma heads, joined along the outside of the circular swirl.
    part = path('M0-448 A448 448 0 0 1 388 224 '
                'C391 56 207 16 90 78 C-23 153-46 268 13 365 '
                'C-139 253-147 89-32 4 C83-83 212-38 212-192 '
                'C212-322 99-391 0-448Z')
    return ''.join(group(part,f'rotate({i*120})') for i in range(3))


def leaf_arrow():
    return path('M0 0 C-25-61-84-104-105-139 '
                'Q-35-133 0-202 Q35-133 105-139 C84-104 25-61 0 0Z')


def water_plant():
    # A pair of curved arrowhead-leaf branches around a central flowering stem.
    body = ring()
    body += path('M-35 367V-154H-19V367Z M19 367V-154H35V367Z')
    branch = path('M-17 370 C-312 332-397 84-302-207 '
                  'C-364 63-245 267-17 326Z')
    body += branch + group(branch,'scale(-1 1)')
    for x,y,r in [(-223,240,-52),(-306,28,-24),(-279,-158,-8),(223,240,52),(306,28,24),(279,-158,8)]:
        body += group(leaf_arrow(),f'translate({x} {y}) rotate({r}) scale(.91)')
    for x,y,s in [(0,-214,1),(-101,-87,.68),(101,-87,.68)]:
        flower=''.join(group(path('M-7 0 Q-90-63-50-113 Q-20-131 0-107 Q20-131 50-113 Q90-63 7 0Z'),f'rotate({i*120})') for i in range(3))
        body += group(flower,f'translate({x} {y}) scale({s})')
    return body


def sasa_rindo():
    stem=path('M-13 391V-199H13V391Z M-10 297Q-197 221-282 16L-265 5Q-159 194 3 242Z '
              'M10 297Q197 221 282 16L265 5Q159 194-3 242Z')
    leaf=path('M0 0 C-56-103-40-251 0-367 C40-251 56-103 0 0Z')
    leaves=''.join(group(leaf,f'translate({x} {y}) rotate({r}) scale({s})') for x,y,r,s in [
        (0,394,0,.86),(-8,330,-38,.96),(8,330,38,.96),
        (-10,180,-65,.90),(10,180,65,.90),
        (-107,-28,-33,.48),(107,-28,33,.48)])
    flower=path('M0-109 Q20-75 55-91 L49-25 86-52 99-15 56 13 9 38 '
                'L0 22-9 38-56 13-99-15-86-52-49-25-55-91Q-20-75 0-109Z')
    body=stem+leaves
    for x,y,s in [(-171,-115,.93),(171,-115,.93),(0,-274,1.10)]:
        holes=path('M0-90V17 M-38-49L0 8 38-49',fill='none',stroke_width=10)
        body+=group(cut(flower,holes,f'rindo{x+200}'),f'translate({x} {y}) scale({s})')
    return body


def kaji_leaf():
    blade=path('M0 322 C-15 238-39 180-74 133 L-154 159-143 116-221 111 '
               'L-197 71-269 31-216 10-275-53-209-58-245-123-170-105 '
               'L-189-174-123-139-127-215-66-166-53-246-14-197 '
               'L0-283 14-197 53-246 66-166 127-215 123-139 '
               'L189-174 170-105 245-123 209-58 275-53 216 10 '
               'L269 31 197 71 221 111 143 116 154 159 74 133 '
               'C39 180 15 238 0 322Z')
    veins=path('M0 278V-223 M0 144L-199-39 M0 78L199-39 M0 33L-134-134 '
               'M0-16L134-134 M-34 135L-177 86 M34 135L177 86',fill='none',stroke_width=8,stroke_linecap='round')
    return cut(blade,veins,'kaji-leaf')


def suwa_kaji():
    leaf=kaji_leaf()
    body=path('M-15 345V-174H15V345Z M0 187Q-145 130-244 34L-228 14Q-118 105 0 144Z '
              'M0 187Q145 130 244 34L228 14Q118 105 0 144Z')
    for x,y,r in [(0,-178,0),(-237,39,-44),(237,39,44)]:
        # Each leaf uses its own mask id to keep the SVG self contained.
        blade=leaf.replace('kaji-leaf',f'kaji-leaf-{x+300}')
        body+=group(blade,f'translate({x} {y}) rotate({r}) scale(.46)')
    for x in (-184,-62,62,184):
        body+=path(f'M{x-22} 324Q{x-21} 270 {x} 247Q{x+21} 270 {x+22} 324Z')
    body+=rect(-225,320,450,26)
    return group(body,'scale(1.16)')


def butterfly():
    # A generic raised-wing butterfly. Fine feathering is simplified for tokens.
    left=path('M-24-80 C-74-214-60-389-164-421 '
              'C-280-457-368-323-337-234 C-434-247-472-175-429-107 '
              'C-493-22-429 54-362 48 C-427 127-371 229-292 209 '
              'C-313 300-211 349-160 292 C-137 373-48 348-37 263 '
              'L-9 71Z')
    holes=path('M-39 160Q-107 66-129-53Q-147-201-177-294 '
               'M-68 184Q-165 149-220 68L-334-98 M-75 242Q-166 214-245 130 '
               'M-57 15Q-116-155-194-245 M-167-339Q-281-334-254-256 '
               'Q-228-218-198-248Q-184-271-214-282 '
               'M-195-145Q-285-171-319-149 M-159-70Q-285-73-367-25 '
               'M-139 6Q-255 10-327 89 M-105 96Q-201 87-270 183',
               fill='none',stroke_width=15,stroke_linecap='round',stroke_linejoin='round')
    side=cut(left,holes,'butterfly-left')
    mirrored=cut(group(left,'scale(-1 1)'),group(holes,'scale(-1 1)'),'butterfly-right')
    body=side+mirrored
    body+=path('M-17 237Q-42 111-32 10L-18-82Q-48-110-27-140 '
               'Q0-173 27-140Q48-110 18-82L32 10Q42 111 17 237Z')
    body+=path('M-13-133Q-68-218-104-198 M13-133Q68-218 104-198',
               fill='none',stroke='black',stroke_width=11,stroke_linecap='round')
    return body


def three_butterflies():
    body=ring()
    for i in range(3):
        item=butterfly().replace('butterfly-left',f'triple-left-{i}').replace('butterfly-right',f'triple-right-{i}')
        body+=group(group(item,'translate(0 -234) rotate(180) scale(.405)'),f'rotate({i*120})')
    return body


def standing_kaji():
    blade=path('M0 112 C-80-11-172-232-95-346 Q-65-399-25-376 '
               'Q0-418 25-376 Q65-399 95-346 C172-232 80-11 0 112Z')
    veins=path('M0 93V-347 M0 4Q-86-150-70-308 M0-72Q66-208 60-301 '
               'M0 55Q-61-28-81-153 M0 55Q61-28 81-153',fill='none',stroke_width=8,stroke_linecap='round')
    leaf=cut(blade,veins,'standing-kaji')
    body=path('M-19 168Q-19 309-45 403H45Q19 309 19 168Z')
    for i,(x,y,r,s) in enumerate([(0,-10,0,.96),(-12,61,-78,.85),(12,61,78,.85),(-8,190,-134,.59),(8,190,134,.59)]):
        item=leaf.replace('standing-kaji',f'standing-kaji-{i}')
        body+=group(item,f'translate({x} {y}) rotate({r}) scale({s})')
    return body


def cross_matsukawa():
    outline=reuse('chubu/takeda-matsukawa.svg')
    border=cut(outline,group(outline,'scale(.77 .69)'),'matsukawa-border')
    return border + rect(-30,-174,60,348)+rect(-174,-30,348,60)


def manji():
    return (rect(-41,-331,82,662)+rect(-331,-41,662,82)+
            rect(-331,-331,82,316)+rect(-303,249,303,82)+
            rect(249,20,82,311)+rect(21,-331,310,82))


def motif(name):
    hana=reuse('chubu/takeda-hana.svg')
    matsu=reuse('chubu/takeda-matsukawa.svg')
    hishi=reuse('chubu/takeda-hishi.svg')
    if name=='hanabishi':return hana
    if name=='maru-hanabishi':return ring()+group(hana,'scale(.77)')
    if name=='jiguro-hanabishi':return cut(circle(0,0,462),group(hana,'scale(.77)'),'jiguro')
    if name=='three-hanabishi':return ''.join(group(hana,f'translate({x} {y}) scale(.48)') for x,y in [(0,-218),(-244,159),(244,159)])
    if name=='takeda-hishi':return hishi
    if name=='matsukawabishi':return matsu
    if name=='maru-matsukawabishi':return ring()+group(matsu,'scale(.73)')
    if name=='matsukawa-cross':return cross_matsukawa()
    if name=='sankaibishi':return triple_diamond()
    if name=='maru-sankaibishi':return ring()+group(triple_diamond(),'scale(.78)')
    if name=='kuyo':return stars()
    if name=='shichiyo':return stars(6,322,109,169)
    if name=='maru-shichiyo':return ring()+group(stars(6,322,109,169),'scale(.77)')
    if name=='juuboshi':return stars(9,335,103,176)
    if name=='narabi-kuyo':return ''.join(circle(x,y,117) for x in (-264,0,264) for y in (-264,0,264))
    if name=='moon-star':return moon_stars()
    if name=='eight-stars-moon':return eight_moon()
    if name=='maru-moon-character':return ring()+group(moon_character(),'scale(.85)')
    if name=='kikyo':return kikyo()
    if name=='sasa-rindo':return sasa_rindo()
    if name=='four-eyes':return four_eyes()
    if name=='nail-puller':return nail_puller()
    if name=='three-stones':return stones(3)
    if name=='four-stones':return stones()
    if name=='maru-two-bars':return ring()+group(rect(-399,-151,798,102)+rect(-399,49,798,102),'scale(.96)')
    if name=='three-pines':return fan_pine()
    if name=='bamboo-753':return bamboo()
    if name=='three-head-right-tomoe':return tomoe_three_head()
    if name=='maru-right-manji':return ring()+group(manji(),'scale(1.02)')
    if name=='maru-kami':return ring()+group(upper_character(),'scale(.88)')
    if name=='maru-kami-short':return ring()+group(upper_character(True),'scale(.90)')
    if name=='kami-short':return upper_character(True)
    if name=='suwa-kaji':return suwa_kaji()
    if name=='standing-kaji':return standing_kaji()
    if name=='butterfly':return butterfly()
    if name=='maru-butterfly':return ring()+group(butterfly(),'scale(.78)')
    if name=='maru-three-butterflies':return three_butterflies()
    if name=='seven-spoke-wheel':return spoke_wheel()
    if name=='two-geese':return two_geese()
    if name=='flying-goose':return goose()
    if name=='maru-water-plant':return water_plant()
    if name=='rokumonsen':return reuse('chubu/sanada-rokumonsen.svg')
    if name=='karigane-knot':return reuse('chubu/sanada-karigane.svg')
    if name=='suhama':return reuse('chubu/sanada-suhama.svg')
    raise ValueError(f'Unknown motif {name}')


def main():
    items=json.loads((HERE/'notes.json').read_text('utf-8'))
    for key,item in items.items():
        content=motif(item['motif'])
        text=(f'<svg xmlns="{NS}" viewBox="-510 -510 1020 1020" fill="black">\n'
              f'<title>{item["clan"]} · {item["name"]}</title>\n{content}\n</svg>\n')
        ET.fromstring(text)
        (HERE/(key+'.svg')).write_text(text,encoding='utf-8')
    print(f'Drew {len(items)} Koshin SVGs')


if __name__=='__main__':
    main()
