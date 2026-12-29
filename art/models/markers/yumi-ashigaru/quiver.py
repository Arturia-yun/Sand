"""Open ebira. Measurements in the carrier frame are millimetres.

The low tray and waisted upright use the general form of Kyoto National
Museum F甲227. The field finish, straps, load and dimensions are a study.
"""
from kit import *


def build(arrow):
    # Local z points from the iron heads towards the nocks. The tray sits
    # on the outer face of the right tasset. The hanade is against the body.
    foot = V((-.219, -.186, .785))
    zaxis = V((-.490, .689, .534)).normalized()
    xaxis = V((-.795, -.598, -.010)).cross(zaxis).normalized()
    yaxis = zaxis.cross(xaxis)

    def p(x,y,z):
        return foot + .001 * (xaxis*x + yaxis*y + zaxis*z)

    def roundrect(w, d, z, r, cx=0, cy=0):
        row = []
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(5):
                a = (i + j/4)*pi*.5
                row.append(p(cx + sx*(w-r) + r*cos(a), cy + sy*(d-r) + r*sin(a), z))
        return row

    def cord(tag, path, radius, mat, smooth=1):
        pts = [p(*q) for q in path]
        tube('Ebira | '+tag, spline(pts,smooth) if smooth>1 else pts, radius*.001, mat,7)

    # Hollow hôdate with a turned-over lip and a replaceable hide floor.
    walls = [(74,42,0,8),(78,46,3,9),(78,46,9,9),(79,47,86,9),
             (79,47,89,9),(77,45,90,8),(73,41,90,7),(72,40,88,6),
             (71,39,14,6),(69,37,11,5)]
    surface('Ebira | hōdate', [roundrect(*q) for q in walls],'lacquer',caps=True)
    surface('Ebira | hide bed',[roundrect(69,36,z,5) for z in (10,16)],'leather',caps=True)
    for level, w,d in [(6,78,46),(82,79,47)]:
        rows = [roundrect(w+b,d+b,level+k,9+b) for b,k in ((-.6,-4),(.9,-3),(1,3),(-.6,4))]
        surface('Ebira | reinforcing band',rows,'mail')
        loop('Ebira | rolled selvage',rows[1],.00095,'iron',5)
        for s in (-1,1):
            for t in (-1,1):
                ell('Ebira | iron tack',p(t*62,s*(d+1),level),(.0027,)*3,'iron',8,5)
                ell('Ebira | iron tack',p(t*(w+1),s*27,level),(.0027,)*3,'iron',8,5)

    # Two uprights are riveted to a wide curved crosspiece. A dark rawhide
    # pad on the inside lifts the shafts clear of the lashing holes.
    for s in (-1,1):
        upright=[(23,43,8),(25,44,10),(79,45,10),(105,41,10),
                 (175,34,9),(236,32,8),(297,39,10)]
        rails=[roundrect(w,5,z,3,s*x,-50) for z,x,w in upright]
        surface('Ebira | hanade stile',rails,'lacquer',caps=True)
        cord('ridge',[(s*(x+w-2),-55,z) for z,x,w in upright],1.25,'edge')
        for z,x in ((39,44),(70,45),(264,35),(288,38)):
            ell('Ebira | rivet',p(s*x,-55,z),(.0037,)*3,'iron',10,6)
    crosshead = [(48,6,248,4),(50,7,252,4),(50,7,286,4),
                 (53,7,309,4),(60,7,321,4),(62,7,332,4),(60,6,335,4)]
    rows = [roundrect(w,d,z,r,0,-42) for w,d,z,r in crosshead]
    surface('Ebira | hanade crown', rows, 'lacquer', caps=True)
    for row in (rows[1],rows[-2]):
        loop('Ebira | crown welt',row,.00145,'edge',6)
    surface('Ebira | shaft bolster',[roundrect(49,5,z,3,0,-31) for z in (256,319)],'leather',caps=True)

    # Two staggered files. A small fan gives each feather room to stand proud.
    lengths=(.884,.907,.895,.913,.902,.912,.898,.906,.887,.901)
    for i,length in enumerate(lengths):
        f = i//5
        x = i%5 - 2
        tip = p(x*23+f*4-2, f*22-13, 15)
        nock_guide = p(x*40+f*15-7.5, f*43-22+sin(2.1*i)*2, 900)
        vec = (nock_guide-tip).normalized()
        arrow(tip+vec*length, -vec, length, i+1)

    # A broad bight of braid under tension at the crown. Each turn passes
    # behind the wood and around the outer shafts, ending in a reef knot.
    for j in range(3):
        z = 280+j*7
        path=[(0,21,z),(35,21,z+1),(61,20,z+1),(70,15,z),(72,1,z),
              (70,-19,z),(58,-44,z),(49,-56,z),(32,-58,z),(0,-58,z)]
        path += [(-x,y,h) for x,y,h in reversed(path[:-1])]
        cord('binding',path,3.35,'cord' if j==1 else 'linen',3)
    for s in (-1,1):
        cord('knot',[(s*16,22,287), (s*10,25,295), (-s*4,27,298),
                     (-s*10,27,290),(-s*8,26,277),(s*3,25,279),
                     (s*7,30,287),(s*16,25,275)],3.35,'cord',3)
        # Gravity in carrier coordinates is mostly along +x and -z.
        tail = [(s*16,25,275),(s*18+8,26,267),(s*13+28,25,255),
                (s*11+46,25,243+s*4),(s*11+53,25,236+s*5)]
        cord('short tie',tail,3.4,'cord',3)
        cord('tie end',tail[-2:],4.1,'linen')

    # Separate front and back hangers thread over the waist sash. An iron
    # loop at each end lets the tray rotate when the archer takes a step.
    for angle,eye in [(-.933,(-55,-53,63)),(-2.070,(-33,-60,207))]:
        anchor=p(*eye)
        radial=V((sin(angle),-cos(angle),0)).normalized()
        tangent=V((.170*cos(angle),.133*sin(angle),0)).normalized()
        belt=V((.170*sin(angle),-.133*cos(angle),.966))
        a=(belt-anchor).normalized()
        normal=a.cross(tangent).normalized()
        side=normal.cross(a).normalized()
        hoop=[anchor+.0105*(a*cos(i*tau/20)+side*sin(i*tau/20)) for i in range(20)]
        loop('Ebira | hanger ring',hoop,.0023,'iron',7)
        tube('Ebira | staple',[anchor-.014*a,anchor-.010*a,anchor+.013*yaxis],.004,'mail',8)
        top=belt+.012*radial+V((0,0,.014))
        mid=top.lerp(anchor,.48)+.008*radial
        pts=spline([belt-.013*radial,belt-.009*radial+V((0,0,.021)),
                    belt+V((0,0,.027)),belt+.009*radial+V((0,0,.024)),top,
                    mid,anchor+.024*a,anchor+.010*a+.003*normal],3)
        pts.extend([anchor+.008*a-.001*normal,anchor+.010*a-.004*normal,
                    anchor+.034*a-.004*normal])
        rows=[]
        for k,v in enumerate(pts):
            u=tangent.lerp(side,max(0,min(1,(k-12)/6))).normalized()
            rows.append([v+u*w for w in (-.008,0,.008)])
        band('Ebira | leather hanger',rows,'leather',.0028,.0008)
        for j in (0,2):
            tube('Ebira | binding edge',[r[j] for r in rows],.0015,'cord',6)
        ell('Ebira | hanger rivet',anchor+.026*a,(.0037,)*3,'iron',10,5)
