"""Draw Noto crests from the shared catalogue, using only the standard library."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent


def path(d):
    return f'<path d="{d}" fill-rule="evenodd"/>'


def disc(x,y,r):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}"/>'


def stroke(d,w):
    return f'<path d="{d}" fill="none" stroke="black" stroke-width="{w}" stroke-linecap="round"/>'


def group(body,transform):
    return f'<g transform="{transform}">{body}</g>'


def repeat(body,n):
    return ''.join(group(body,f'rotate({i*360/n:g})') for i in range(n))


def ring(width=52):
    return f'<circle r="{490-width/2}" stroke="black" stroke-width="{width}" fill="none"/>'


def cut(body,gaps,label):
    return (f'<defs><mask id="{label}" maskUnits="userSpaceOnUse" x="-550" y="-550" width="1100" height="1100">'
            '<rect x="-550" y="-550" width="1100" height="1100" fill="white"/>'
            f'<g fill="black">{gaps}</g></mask></defs><g mask="url(#{label})">{body}</g>')


def shared(name):
    # Existing project drawings of the same traditional, non-exclusive motifs.
    root=ET.parse(HERE.parent/'kinki'/name).getroot()
    for elem in root.iter():
        elem.tag=elem.tag.rsplit('}',1)[-1]
    return ''.join(ET.tostring(e,encoding='unicode') for e in root if e.tag!='title')


def coins():
    coin=path('M0-130 A130 130 0 1 1 0 130 A130 130 0 1 1 0-130Z M-25-25h50v50h-50Z')
    return group(coin,'scale(1.63)')+''.join(group(coin,f'rotate({a}) translate(0 -359) rotate({-a})') for a in range(0,360,45))


def rokka():
    lobe=path('M-153-279L-195-360C-229-429-170-489 0-489S229-429 195-360L153-279Q131-344 0-344T-153-279Z')
    curl=stroke('M-141-251C-163-277-108-320 0-320S163-277 141-251',17)+disc(-141,-251,16)+disc(141,-251,16)
    bloom=path('M-7-56L-100-217C-130-269-89-302-51-277C-43-340 43-340 51-277C89-302 130-269 100-217L7-56Z')
    bloom=group(bloom,'scale(.91)')
    return repeat(lobe+curl,6)+disc(0,0,41)+cut(repeat(bloom,6),repeat(stroke('M0-40V-113',13),6),'filaments')


def butterfly():
    # Profile of an agehacho. Eye spots, wing ribs and the tail are negative cuts.
    front=path('M-81 298Q-249 232-444-90Q-396-141-342-110Q-318-169-243-142Q-188-201-113-145L-28 247Z')
    gaps=stroke('M-435-9Q-312 20-261-50Q-179-19-110-97 M-435 10Q-312 39-258-31Q-179 0-110-78 M-319 7Q-221 157-90 255 M-246-13Q-190 125-59 264 M-173-33Q-159 122-44 240',9)
    for x,y in [(-327,-71),(-206,-102)]:
        gaps+=group(stroke('M-45 7Q-7 85 44 5M-56 14Q-7 113 54 14',7)+disc(0,0,18),f'translate({x} {y})')
    front=cut(front,gaps,'forewing')
    for x,y in [(-327,-71),(-206,-102)]:
        front+=disc(x,y,9)
    main=path('M-83 247C-178-22-67-251-158-430Q-18-484 66-321Q204-350 233-191Q345-93 169 171L-26 289Z')
    gaps=stroke('M-135-161Q-46-92 0-109Q49-28 121-41Q154 12 234 19 M-135-140Q-46-71-4-88Q49-7 117-20Q154 33 234 40 M-86-101Q-110 38-54 208 M-21-72Q-54 45-20 239 M50-14Q13 43 15 217 M102 3Q54 81 48 207 M163 40L75 208',10)
    spots=[(-44,-320),(84,-215),(183,-106)]
    for x,y in spots:
        gaps+=group(stroke('M-57 2Q-30 97 54 32M-73 8Q-35 132 71 44',8)+disc(0,0,21),f'translate({x} {y})')
    main=cut(main,gaps,'mainwing')+''.join(disc(x,y,11) for x,y in spots)
    tail=path('M12 271Q99 6 311-97L364-208C382-250 423-223 408-188L380-139Q456-198 447-158Q384-83 422-67C488-66 492-12 445 32C476 76 411 190 339 239Q380 310 295 305Q267 350 218 337L256 388L186 389L75 272Z')
    outline=tail
    tail=cut(tail,stroke('M66 259Q172 33 302-34 M120 257Q209 57 330-7 M179 246Q247 78 378 13 M233 242Q305 80 414 46 M285 231Q346 121 429 86 M69 275Q208 179 356 235 M143 243L83 319 M208 225L133 314L204 394 M277 225L206 310L246 353',10),'tail')
    feeler=stroke('M-116-260C-198-440-420-269-313-201C-265-171-211-196-254-227',16)+disc(-254,-227,20)
    legs=stroke('M-137 292L-211 331L-277 337M-150 260L-239 305L-299 307M-164 232L-268 280L-314 279 M-62 316Q-127 360-115 406',19)
    head=path('M-124 320Q-133 234-61 211C27 182 59 280-31 306Q-74 317-122 373Z')
    # Separate overlapping wing and head outlines, even at small sizes.
    front=cut(front,stroke('M-110-229C-97-100-174 35-83 247',25),'front-seam')
    body=cut(feeler+front+cut(main,outline,'tail-overlap')+tail,stroke('M16 261Q99 6 311-97 M-142 317Q-151 218-61 196C27 167 76 273-15 318',12),'profile')
    return group(cut(legs+body+head,disc(-58,273,24),'eye')+disc(-58,273,13),'translate(-8 12) scale(.99)')


def hiogi():
    blade=path('M-2-4L-52-487A490 490 0 0 1 52-487L2-4Z')
    ribs=''.join(group(blade,f'rotate({angle})') for angle in range(-52,53,13))
    stitch=stroke('M-361-240L-326-280L-286-245L-249-285L-270-330L-212-373L-187-335L-116-363L-132-413L-62-430L-61-383L0-389',5)
    ribs=cut(ribs,stitch+group(stitch,'scale(-1 1)'),'lacing')
    cord=stroke('M-337-18Q-332 86-247 61Q-148 45-155 165 M-307 2Q-281 98-212 84 M-278 45Q-211 75-231 163',9)
    tassel=path('M-245 156q14-20 28 0l7 36q-20 12-42 0Z M-169 155q15-20 30 0l8 40q-22 13-46 0Z')
    heel=''.join(group(path('M-2 8L-9 78Q0 88 9 78L2 8Z'),f'rotate({a})') for a in range(-52,53,15))
    inner=cord+tassel+group(cord+tassel,'scale(-1 1)')+group(ribs+heel,'translate(0 213)')
    return ring(60)+group(inner,'scale(.953)')


def spool():
    frame=path('M-438-471Q0-204 438-471L471-438Q204 0 471 438L438 471Q0 204-438 471L-471 438Q-204 0-471-438Z M-293-293Q0-203 293-293Q203 0 293 293Q0 203-293 293Q-203 0-293-293Z')
    bar=path('M-222 121Q-143 165 8 153Q132 151 205 115Q252 141 222 205Q49 181-164 209C-226 226-265 163-222 121Z')
    return frame+disc(0,-132,99)+disc(-103,43,96)+disc(103,43,96)+bar


def sasa():
    leaf=path('M0-7C-108-108-192-297-96-433Q0-535 96-433C192-297 108-108 0-7Z')
    side=path('M-419-245Q-229-167-90-224L-2-484Q-271-480-419-245Z')
    back=repeat(side+group(side,'scale(-1 1)'),3)
    veins=stroke('M-419-245Q-263-334-89-360M419-245Q263-334 89-360',10)
    top=repeat(leaf,3)
    back=cut(back,repeat(veins,3)+f'<g stroke="black" stroke-width="20">{top}</g>','overlap')
    return back+cut(top,repeat(stroke('M0 0V-490',10),3),'veins')


def tomoe():
    return repeat(path('M-16-490C-258-481-240-125-13-139C100-146 140-227 262-178C369-135 454-55 487 54A490 490 0 0 0-16-490Z'),3)


def motif(name):
    return {
        'hatakeyama-bars':lambda:shared('ashikaga-futatsuhiki.svg'),
        'hatakeyama-kiri':lambda:shared('toyotomi-goshichi-kiri.svg'),
        'cho-coins':coins,'cho-butterfly':butterfly,'yusa-rokka':rokka,
        'tokuda-fan':hiogi,'takago-spool':spool,'okumura-sasa':sasa,
        'okumura-ring-sasa':lambda:ring()+group(sasa(),'scale(.86)'),
        'okabe-tomoe':tomoe,'kita-bar':lambda:ring()+path('M-409-194H409A453 453 0 0 1 409 194H-409A453 453 0 0 1-409-194Z'),
        'tokikuni-butterfly':lambda:ring()+group(butterfly(),'scale(.80)')
    }[name]()


def main():
    for key,entry in json.loads((HERE/'notes.json').read_text('utf8')).items():
        if not key.startswith('noto-'):
            continue
        title=escape(f"{entry['clan']} · {entry['name']}")
        body=motif(entry['motif'])
        text=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-550 -550 1100 1100" fill="black">\n'
              f'<title>{title}</title>\n{body}\n</svg>\n')
        ET.fromstring(text)
        (HERE/(key+'.svg')).write_text(text,encoding='utf8')


if __name__=='__main__':
    main()
