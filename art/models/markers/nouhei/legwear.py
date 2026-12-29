"""One-piece working trousers, tied linen kyahan and the Sand waraji last."""
from kit import *
import legs


# The centre of each ankle is 100 mm above the top of the silver-edged base.
STANCE = [
    (1, 'L', (.202, -.295, .514), (.189, -.255, .155), (.205, -.979, 0)),
    (-1, 'R', (-.251, .017, .474), (-.237, .206, .155), (-.71, -.70, 0)),
]


def sandals(tag, ankle, foot, side):
    start = len(objects)
    legs.waraji(tag, ankle, foot, side)
    # Ease the two long heel ties around the tabi so they read continuously
    # from the outside loop to the back seam, including in the rear view.
    lateral = V((0, 0, 1)).cross(foot)
    for ob in objects[start:]:
        verts = ob.data.vertices
        if 'rice straw ties' not in ob.name or len(verts) != 12*8:
            continue
        sign = 1 if (verts[0].co-ankle).dot(lateral) > 0 else -1
        for i, (dx, dy) in enumerate([(2.5, 0), (4.5, 0), (6, -1), (5.5, -4), (0, -5)], 7):
            for j in range(8):
                verts[i*8+j].co += .001*(lateral*sign*dx+foot*dy)
        ob.data.update()


def kyahan(tag, ankle, knee, foot, side):
    direction = knee-ankle
    up = direction.normalized()
    right = up.cross(foot).normalized()
    front = right.cross(up)
    # Width, depth and forward offset in millimetres. The calf bulges to the rear.
    section = [(-.080, 39, 43, -5), (-.034, 43, 47, -5), (.05, 43, 46, -4),
               (.12, 40, 43, -3), (.24, 44, 48, -2), (.38, 50, 53, -3),
               (.52, 56, 62, -6), (.62, 58, 64, -6), (.70, 58, 64, -5),
               (.76, 55, 61, -2), (.82, 54, 57, 0), (.88, 48, 49, 0), (.96, 35, 38, 0)]

    def point(t, a, extra=0):
        w, d, bias = legs.lerp_rows(section, t)
        wrinkle = 52*t+1.6*sin(2*a+7*t+side)
        r = extra + (2.1*sin(wrinkle)+1.5*sin(wrinkle*1.52+2*a))*(.4+.65*exp(-((t-.18)/.18)**2))
        r += 1.25*sin(4*a+11*t)+1.6*cos(6*a-6*t)
        return ankle+t*direction+.001*(right*(w+r)*sin(a)+front*(bias+(d+r)*cos(a)))

    surface(tag+' | kyahan', [[point(-.08+j*.022, tau*i/28) for i in range(28)]
                              for j in range(48)], 'Hemp gaiter', caps=True)

    # The outer selvage wraps over the inner leaf down the outside of the leg.
    def edge(t, w=0):
        return point(t, side*(1.25+.41*t+w+.03*sin(t*21)), 2.15)
    band(tag+' | folded kyahan', [[edge(t/50, w) for w in (-.128, 0, .128)]
                                  for t in range(42)], 'Hemp hem', .002, 0)

    def strip(t, width, tilt):
        profile = [(-.5, .3), (-.45, 3.4), (0, 4.2), (.45, 3.8), (.5, .2)]
        surface(tag+' | calf binding', [[point(t+width*z+tilt*sin(a), a, r)
                for a in [tau*i/32 for i in range(32)]] for z, r in profile], 'Hemp hem')
    strip(.048, .091, .014*side)
    strip(.74, .107, -.019*side)

    # One cord rises in opposed helices from the ankle and ties at the outside.
    for j in (-1, 1):
        path = []
        for k in range(89):
            u = k/88
            # Let the second crossing sit over the front of the shin and
            # pull both ends laterally for the last quarter-turn.
            a = side*(.08+j*tau*2*(u-1)+1.04*u**7)
            t = .078+.641*u+.008*sin(a+side)+.008*j
            offset = 3.35+j*1.84+2.55*exp(-((u-.98)/.05)**2)+2.75*exp(-(u/.07)**2)
            path.append(point(t, a, offset))
        tube(tag+' | gaiter lace', path, .0037, 'Bast cord', 6)
    for t, slope in [(.043, .013), (.763, -.018)]:
        path = [point(t+side*slope*sin(a), a, 5.95) for a in (tau*i/36 for i in range(36))]
        loop(tag+' | gaiter lace', path, .0046, 'Bast cord', 7)
    knot = point(.734, 1.12*side, 7)
    ell(tag+' | side knot', knot, (.011, .010, .011), 'Bast cord', 10, 6)
    outward = (right*side*.90+front*.436).normalized()
    tangent = up.cross(outward)
    for turn in (-1, 1):
        pts = [knot+.001*(tangent*x*turn+up*z+outward*y) for x,y,z in
               [(0, 0, 2), (14, 3, 3), (21, 4, -1), (18, 4, -7), (6, 5, -4),
                (2, 6, -3), (8, 7, -18), (12, 8, -36), (12+turn*4, 9, -45+turn*9)]]
        tube(tag+' | side tie', spline(pts, 2), .0035, 'Bast cord', 6)


def trousers(stance):
    # The inside arcs of both legs meet at a shared saddle, then a single loop
    # follows the seat up to the waist. Each leg is cut on its own grain.
    outer, inner = 56, 28
    count = outer+inner
    yaw = radians(-24)
    right = V((cos(yaw), sin(yaw), 0))
    back = V((-sin(yaw), cos(yaw), 0))
    up = V((0, 0, 1))
    verts, faces, charts = [], [], []
    crotch, halves = {}, {}

    def vertex(p):
        verts.append(p)
        return len(verts)-1

    def bridge(a, b, side):
        for j in range(len(a)):
            k = (j+1) % len(a)
            face = (a[j], a[k], b[k], b[j])
            faces.append(face if side == 1 else face[::-1])

    def seat(j, side, z, w, h, cy, ease):
        if j > outer:
            a = pi*(j-outer)/inner
            return V((0, cy, z-.078*sin(a)))+back*h*cos(a)
        a = side*pi*j/outer
        # Thin panels hang from the waist. Small recessed creases replace
        # broad rounded rolls across the seat.
        wavy = ease*(.0013*cos(9*a+4*z)+.0008*sin(7*a+.25)) * sin(a)**2
        return V((0, cy, z))+right*(w+wavy)*sin(a)-back*(h+wavy)*cos(a)

    def bell(x,w):
        return exp(-(x/w)**2)

    def pinch(x,w):
        # A shallow, narrow fold with little mass on either side.
        return .32*bell(x+w*1.48,1.22*w)-.84*bell(x,w)+.10*bell(x-1.6*w,1.3*w)

    def cloth(d, angle, s, t):
        # Angle around each knee from the actual direction of the foot.
        q=angle-(.62 if s==1 else .38)
        behind=(.5-.5*cos(q))**1.4
        front=bell(2*sin(q*.5),.62)
        outside=bell(2*sin((q-1.18)*.5),.75)
        inside=bell(2*sin((q+1.35)*.5),.89)
        # Smooth cloth across the patella. Surplus folds into the hollow of
        # the bent knee, with inclined edges where it rolls round the side.
        r=1.8*front*bell(d-.006,.037)
        r+=behind*((7.4+1.0*s)*pinch(d+.026-.012*sin(q+.3*s),.0075)
                   +9.3*pinch(d-.009+.019*sin(q-.2*s)+.007*cos(2*q),.008)
                   +6.5*pinch(d-.058+.026*sin(q+.66*s),.009))
        r+=outside*(5.2*pinch(d+.020-.028*cos(q-.8)+.005*s,.009)
                    +4.1*pinch(d-.056-.026*sin(2*q+.5*s),.009))
        r+=inside*(7.5*pinch(d-.015+.037*sin(q+.36*s),.007)
                   +5.4*pinch(d+.030+.019*sin(2*q+s),.008))
        # Long bias folds fan up the thigh from the bound trouser hem. They
        # taper before reaching the centre of the knee or the fork.
        a=q-.092*sin(14*d+1.4*s)
        for centre,slope,span,depth in [(-.95,2.9,.084,5.3),(-.52,-2.2,.096,3.5),
                                         (.58,2.3,.091,4.8),(1.43,-1.0,.089,3.1),
                                         (2.2,1.6,.116,5.2),(-2.3,-.91,.098,5.6)]:
            x=2*sin(.5*(a-centre-d*slope-.064*s))
            r+=depth*pinch(x,span)*bell(d-.098,.099)
        # Short radial gathers around the opening above the calf wrap.
        r+=(1.7*cos(10*q+24*d+s)+1.1*sin(14*q-17*d))*bell(d+.046,.030)*(1-.44*front)
        r+=2.8*pinch(d+.039+.008*sin(3*q+s),.0065)*(.96-.64*front)
        # A few long, low-contrast diagonal pulls between knee and waistband.
        r+=4.1*pinch(d-.113-.058*sin(q-.51*s),.009)*bell(2*sin((q-.55)*.5),.76)
        r+=2.9*pinch(d-.138+.053*cos(2*q+.3),.008)*inside
        r+=.35*sin(5*q+16*d)*cos(7*q-23*d)
        return .001*r*min(1,max(0,(d+.077)/.027))*(1-t**3)

    # Radii perpendicular to a vertical slice, in millimetres. The hem tucks
    # into the gaiter. Smooth tangents prevent a shelf just above the binding.
    sections = [(-.090,35,36),(-.076,43,44),(-.064,52,54),(-.051,59,63),
                (-.031,62,67),(-.008,65,72),(.020,69,77),(.053,75,84),
                (.102,83,94),(.162,92,104),(.25,102,116)]

    def leg_ring(knee, ankle, side, z):
        d=z-knee.z
        t=min(1,max(0,d/(.71-knee.z)))
        w,h=tailor_curve(sections,d)
        if side<0:
            h+=5*bell(d+.036,.032)
        # Round the turn from tibia to femur before shaping the cloth. This
        # eases the knee inward gradually even on the more flexed front leg.
        radius=.063 if side>0 else .052
        bend=max(0,d+radius)**2/(4*radius) if d<radius else d
        hip=V((0,-.041,.71))+right*(side*.108)
        center=knee+(knee-ankle)*((d-bend)/(knee.z-ankle.z))+(hip-knee)*(bend/(.710-knee.z))
        center.z=z
        endw,endh=tailor_curve(sections,.71-knee.z)
        result=[]
        for j in range(count):
            angle=-pi/6+tau*j/count
            sx,sy=side*sin(angle),-cos(angle)
            ray=right*sx+back*sy
            r=cloth(d,angle,side,t)
            ring=center+right*(w*.001*sx)+back*(h*.001*sy)
            tip=hip+right*(endw*.001*sx)+back*(endh*.001*sy)
            joint=seat(j,side,.71,.192,.140,-.036,1)
            pt=ring+(joint-tip)*(t*t*(2.45-1.45*t))
            pt.z=z+t*t*(joint.z-.71)
            pt+=r*ray+up*(.0018*sin(4*angle+side+11*d)*bell(d+.05,.039))
            result.append(pt)
        return result

    seams=[]
    for side,tag,knee,ankle,_ in stance:
        levels=[knee.z-.09+(.80-knee.z)*i/72 for i in range(73)]
        rings,prev=[],[]
        for index,z in enumerate(levels):
            ring=leg_ring(knee,ankle,side,z)
            rings.append(ring)
            ids=[]
            for j,pt in enumerate(ring):
                if index==len(levels)-1 and (j==0 or j>=outer):
                    if j not in crotch: crotch[j]=vertex(pt)
                    ids.append(crotch[j])
                else:
                    ids.append(vertex(pt))
            if prev:
                bridge(prev,ids,side)
            else:
                faces.append(tuple(ids[::-1] if side==1 else ids))
                charts.append((len(faces),rings,side))
            prev=ids
        halves[side]=prev[:outer+1]
        # Narrow self-coloured felled seam with one shaded margin.
        for j,mat,radius in ((31,'Bark seam',.00052),(32,'Worn fold',.00072)):
            path=[]
            for i in range(6,len(rings)-1):
                n=(rings[i][j+1]-rings[i][j-1]).cross(rings[i+1][j]-rings[i-1][j]).normalized()*side
                path.append(rings[i][j]+n*.00032)
            seams.append((tag,path,radius,mat,side,j))
        if side==-1:
            mend(rings,tag)

    prev=halves[1]+halves[-1][-2:0:-1]
    seat_rows=[[verts[v] for v in prev]]
    charts.append((len(faces),seat_rows,1))
    for params in [(.728,.191,.139,-.032,.87),(.75,.187,.136,-.028,.72),
                   (.801,.177,.121,-.02,.45),(.856,.164,.11,-.012,0)]:
        ids=[vertex(seat(j,1,*params)) for j in range(outer+1)]
        ids.extend(vertex(seat(j,-1,*params)) for j in range(outer-1,0,-1))
        bridge(prev,ids,1)
        seat_rows.append([verts[v] for v in ids])
        prev=ids
    faces.append(tuple(prev))
    for tag,path,radius,mat,side,j in seams:
        for row in seat_rows[:4]:
            path.append(row[side*j]+right*(.00042*side))
        tube(tag+' | trouser seam',path,radius,mat,6)
    ob=mesh('Hakama | gathered work trousers',verts,faces,'Earth trouser')
    # Blend tangents where the two rear panels converge into the saddle.
    # The small neighbourhood is hidden under the back of the jacket.
    weights={}
    for v in ob.data.vertices:
        pos=v.co-V((0,-.041,.71))
        if abs(pos.dot(right))<.077 and .635<v.co.z<.754:
            weights[v.index]=.67*bell(pos.dot(right),.049)*bell(pos.z,.05)
    nearby={idx:[] for idx in weights}
    for edge in ob.data.edges:
        a,b=edge.vertices
        if a in nearby:nearby[a].append(b)
        if b in nearby:nearby[b].append(a)
    points=ob.data.vertices
    for _ in range(8):
        updates={i:points[i].co.lerp(sum((points[k].co for k in adj),V((0,0,0)))/len(adj),weights[i]) for i,adj in nearby.items()}
        for idx,pt in updates.items():points[idx].co=pt
    ob.data.update()
    # Each panel is continuous through the bend, including the back of the knee.
    from grain import drape
    for first,rows,side in charts:
        drape(ob.data,rows,True,first,side<0)


def tailor_curve(rows,x):
    # Cubic Hermite interpolation across the measured sections.
    j=0
    while j<len(rows)-2 and x>rows[j+1][0]: j+=1
    a,b,c,d=rows[max(0,j-1)],rows[j],rows[j+1],rows[min(len(rows)-1,j+2)]
    span=c[0]-b[0]
    t=min(1,max(0,(x-b[0])/span))
    return [b[i]+(c[i]-b[i])*t*t*(3-2*t)+span*t*(1-t)*(
        (1-t)*(c[i]-a[i])/(c[0]-a[0])-t*(d[i]-b[i])/(d[0]-b[0])) for i in (1,2)]


def mend(rings,tag):
    # A rectangular piece cut slightly off the grain. Even the corners follow
    # the bent knee. The basting dives through the top layer on each return.
    def point(i,j,lift):
        a=int(i); b=int(j); u=i-a; v=j-b
        p=rings[a][b].lerp(rings[a][b+1],v).lerp(rings[a+1][b].lerp(rings[a+1][b+1],v),u)
        n=(rings[a+1][b]-rings[a-1][b]).cross(rings[a][b+1]-rings[a][b-1]).normalized()
        return p+n*lift
    def corner(s,t,h=0):
        i=12.8+16.2*t+1.4*s+.21*sin(8*s+3*t)
        j=7.6+12.7*s-1.1*t+.26*sin(8*t+3*s)
        return point(i,j,.00123+h+.00012*sin(4*s+8*t))
    rows=[[corner(1-j/17,i/20) for j in range(18)] for i in range(21)]
    band(tag+' | knee repair',rows,'Walnut patch',.00085,.00016)
    for edge in range(4):
        count=7 if edge<2 else 8
        for i in range(count):
            def stitch(k,height):
                a=(i+.5+.14*sin(2*i+edge)+.076*k)/count
                b=.028+(.060+.012*sin(i+2*edge))*k
                s,t=[(a,b),(a,1-b),(b,a),(1-b,a)][edge]
                return corner(s,t,height)
            tube(tag+' | repair tack',[stitch(k,h) for k,h in ((-1,-.0015),(-.55,.00085),(.08,.0013),(.74,.0010),(1,-.0006))],.00052,'Flax stitch',6)


def build():
    for name, col in [('rush', 'b39661'), ('straw', '73512c'), ('tabi', '7c7360'),
                      ('Earth trouser', '806044'), ('Bark seam', '60442e'), ('Walnut patch', '604636'),
                      ('Worn fold', '927157'),
                      ('Flax stitch', 'bfac88'), ('Hemp gaiter', 'ada088'), ('Hemp hem', '94846c'),
                      ('Bast cord', '76603d')]:
        paint(name, col, .81)
    stance = [(s, tag, V(k), V(a), V(f).normalized()) for s, tag, k, a, f in STANCE]
    for side, tag, knee, ankle, foot in stance:
        sandals(tag, ankle, foot, side)
        kyahan(tag, ankle, knee, foot, side)
    trousers(stance)
