"""Knotted work trousers, splinted suneate, tabi and hand-laced waraji."""
from kit import *
from math import pi, cos, sin, exp, copysign, sqrt

Z = V((0, 0, 1))
TAU = pi*2


def lerp_rows(rows, q):
    for a, b in zip(rows, rows[1:]):
        if q <= b[0]:
            t = max(0, (q - a[0]) / (b[0] - a[0]))
            return [u + (v-u)*t for u,v in zip(a[1:], b[1:])]
    return rows[-1][1:]


def loft(name, rows, material, wrap=True, close=True, smooth=True):
    count = len(rows[0])
    verts = [v for row in rows for v in row]
    faces = []
    for i in range(len(rows)-1):
        for j in range(count if wrap else count-1):
            a, b = i*count+j, i*count+(j+1)%count
            faces.append((a, b, b+count, a+count))
    if close:
        faces += [tuple(reversed(range(count))), tuple(range(len(verts)-count, len(verts)))]
    return mesh(name, verts, faces, material, smooth=smooth)


def waraji(tag, ankle, f, s):
    r = Z.cross(f)
    def point(x,y,z):
        return ankle + (r*x+f*y+Z*(z-155))*.001

    # The toe bed and heel each have their own width.  The toe rises clear of the floor.
    widths = [(-76,2,0),(-73,19,0),(-67,34,0),(-54,43,0),(-28,47,0),(-7,47,1),
              (27,46,4),(59,49,4),(87,54,2),(112,57,0),(136,56,-2),(155,49,-5),
              (169,37,-9),(178,20,-12),(181,2,-14)]
    def lift(y):
        return 55+max(0,(y-136)/45)**2*9
    rim = [(s*c+w,y) for y,w,c in widths] + [(s*c-w,y) for y,w,c in reversed(widths)]
    rim.reverse()
    loft(tag+' | rice straw sole', [[point(x*k,y,lift(y)+z) for x,y in rim] for k,z in
                                 [(.92,0), (1,3), (1,13), (.96,17)]], 'straw')
    for z, mat in [(4,'rush'),(12,'rush')]:
        ring=[point(x,y,lift(y)+z) for x,y in rim]
        tube(tag+' | rolled selvage', ring+[ring[0]],.0031,mat,n=6)
    for sign in [-1,1]:
        # Winding crossing the side of the sole, dark gaps between wraps
        for i in range(29):
            y=-69+i*8.5
            line=[]
            for d,off,z in [(-3,-2,1),(-1,1,5),(1,1,12),(3,-2,17),(4,-10,17.4)]:
                w,c=lerp_rows(widths,y+d)
                line.append(point(s*c+sign*(w+off),y+d,lift(y+d)+z))
            tube(tag+' | braided edge',line,.0024,'rush' if i%3 else 'cord',n=5)

    # Split-toed sock. The groove in the toe box receives the thong.
    sock=[(-72,5,84,98,0),(-68,21,75,120,0),(-56,34,71,149,0),
          (-38,40,70,165,0),(-17,42,70,175,0),(0,42,70,181,1),(18,42,70,170,1),
          (33,41,70,153,2),(45,41,70,139,3),(64,44,70,129,3),(82,48,70,121,2),
          (105,51,70,115,0),(124,51,70,111,-1),(142,48,70,109,-3),
          (154,44,71,107,-5),(164,37,74,105,-9),(171,26,79,102,-13),(175,11,84,97,-20)]
    def sq(v): return copysign(abs(v)**.67,v)
    def sock_pt(y,a):
        w,b,t,c=lerp_rows(sock,y)
        x=s*c+w*sq(cos(a))
        z=b+(t-b)*(.5+.5*sq(sin(a)))
        k=max(0,min(1,(y-118)/35))*exp(-((s*x+16)/5)**2)
        return point(x,y-k*max(0,y-150)*.6,z-k*6)
    loft(tag+' | tabi',[[sock_pt(y,TAU*j/32) for j in range(32)] for y,*_ in sock],'tabi')
    tube(tag+' | split toe',[point(-s*16,y,z) for y,z in [(123,110),(134,109),(143,108),(158,105),(169,102),(172,91)]],.0019,'clothDark',n=6)
    for sign in [-1,1]:
        def lace(coords,rad=.0045,mat='linen'):
            tube(tag+' | rice straw ties',[point(sign*x,y,z) for x,y,z in coords],rad,mat,n=8)
        lace([(-s*sign*16,129,83),(-s*sign*16,129,114),(-s*sign*8,112,119),(16,92,122),(37,66,118),(46,50,104),(49,42,73),(47,39,64)],.0067,'rush')
        lace([(47,42,69),(48,48,90),(45,58,107),(40,63,114),(45,59,106),(46,48,87)],.003,'straw')
        lace([(48,45,68),(48,46,87),(46,45,111),(40,39,134),(26,31,150),(5,24,158),(-28,20,155),(-40,9,146),(-41,-14,136),(-38,-41,126),(-28,-59,118),(0,-67,116)],.0048,'rush')
        lace([(43,-42,65),(43,-40,97),(42,-30,124),(43,-16,139),(42,6,150),(38,24,152)],.0056,'rush')
        lace([(44,-38,69),(44,-36,96),(43,-25,123),(43,-15,133)],.0028,'cord')
    # Fine sewn hem along the outer instep
    tube(tag+' | tabi seam',[sock_pt(y, .29 if s==1 else pi-.29) for y,*_ in sock[1:-2]],.0014,'linen',n=5)


def suneate(tag,ankle,knee,f,s):
    axis=knee-ankle
    up=axis.normalized()
    right=up.cross(f).normalized()
    front=right.cross(up)
    shape=[(-.1,40,47,-5),(-.063,44,48,-5),(.01,46,49,-4),(.09,42,44,-3),
           (.18,43,46,-2),(.29,47,51,-2),(.48,57,62,-5),(.6,61,67,-6),
           (.71,63,68,-5),(.79,62,65,-3),(.88,57,60,0),(.935,55,58,1)]
    def pt(t,a,pad=0,wrinkle=False):
        w,h,b=lerp_rows(shape,t)
        if wrinkle:
            k=t*54+sin(a*2+5*t+s)*1.4
            pad+=(1.45*sin(3*a+14*t)+2*sin(k)+1.7*cos(k*1.87+a))*max(.25,1-1.5*t)
        return ankle+axis*t+.001*(right*((w+pad)*sin(a))+front*(b+(h+pad)*cos(a)))
    loft(tag+' | kyahan',[[pt(i/42-.1,TAU*j/24,0,True) for j in range(24)] for i in range(44)],'linen')

    def band(t,width,offset,mat,rake):
        loft(tag+' | calf binding',[[pt(t+d*width+rake*sin(TAU*j/28),TAU*j/28,offset+pad) for j in range(28)]
             for d,pad in [(-.5,-1.3),(-.44,0),(.42,.35),(.5,-1.5)]],mat,True,False)

    for i in range(3):
        band(-.008+i*.043,.04,5,'linen' if i!=1 else 'cord',.016*(-1)**i)
    # Individually cambered iron splints. Bevels are modeled explicitly.
    for p in range(-2,3):
        ca=p*.506
        low=.114+.034*abs(p)
        high=.838-.045*abs(p)
        contour=[(-.24,1.2),(-.24,4.5),(-.21,6.4),(0,9.5),(.21,6.4),(.24,4.5),(.24,1.2),(0,.3)]
        def level(t,a):
            return low + (high-low)*t + (.009 if t>.5 else -.009)*(1-(a/.24)**2)
        rows=[]
        for u in [0,.007,.1,.29,.41,.54,.67,.79,.89,.993,1]:
            rows.append([pt(level(u,a),ca+a,height-(1.2 if u in [0,1] else 0)) for a,height in contour])
        loft(tag+' | suneate iron',rows,'lacquer',smooth=False)
        tube(tag+' | ridge',[pt(level(u,0),ca,9.2) for u in [0,.1,.29,.41,.54,.67,.79,.89,1]],.001,'edge',n=5)
        for u in [.05,.95]:
            ell(tag+' | iron tack',pt(level(u,0),ca,9.4),(.0025,)*3,'iron',n=7,rings=4)
    for t,rake in [(.235,.04*s),(.665,-.025*s)]:
        band(t,.039,10.4,'cord',rake)
        for k in [-1,1]:
            path=[pt(t+k*.014+rake*sin(TAU*i/32),TAU*i/32,10.55) for i in range(33)]
            tube(tag+' | binding edge',path,.0017,'linen',n=5)
    band(.818,.052,9.5,'linen',.006)
    band(.856,.032,8.4,'cord',-.011)
    origin=pt(.82,s*1.43,11)
    ell(tag+' | side knot',origin,(.010,.009,.009),'linen',n=9,rings=6)
    for k in [-1,1]:
        tube(tag+' | side tie',[origin+.001*(front*k*x+up*z+right*s*y) for x,y,z in
            [(0,0,0),(11,3,3),(21,6,2),(23,6,-5),(18,5,-9),(3,3,-2),(4,6,-13),(10,10,-34),(15,9,-45-k*6)]],.0035,'linen',n=7)


def breeches(tag,ankle,knee,hip,s):
    # Horizontal cut sections follow the bent knee and the relaxed seat.
    low=knee.lerp(ankle,.15)
    sections=[(-.078,low.x,low.y,.045,.047),(-.057,low.x,low.y,.060,.058),
              (-.042,low.x,low.y,.070,.067),(-.029,low.x,low.y,.081,.080),
              (-.014,knee.x,knee.y,.090,.091),(.013,knee.x,knee.y,.094,.102)]
    for t,w,h in [(.12,.095,.108),(.26,.088,.115),(.41,.092,.122),(.64,.102,.128),(.81,.113,.124),(1,.122,.112)]:
        center=knee.lerp(hip,t)
        sections.append((center.z-knee.z,center.x,center.y,w,h))
    sections.extend([(.850-knee.z,hip.x*.86,hip.y*.95,.114,.113),(.886-knee.z,hip.x*.83,hip.y*.83,.093,.094)])

    def point(d,a):
        x,y,w,h=lerp_rows(sections,d)
        t=(d+.064)/(.84-knee.z+.064)
        angle=a+.08*sin(9*t+s)+.09*sin(4*a+t*5+s)+.21*s*t
        long_fold=sin(7*angle+.7)+.5*cos(10*angle+2*t+s)+.26*sin(14*angle)
        # Gathered pleats at the ties, broad long folds across the upper leg.
        wave=15.8*t+1.65*sin(2*a+5*t)+s*a
        gathered=sin(28*t+1.8*sin(3*a+11*t)+a*2)*exp(-((t-.13)/.23)**2)
        r=(.0075*long_fold+.005*sin(wave)+.008*gathered-.005*exp(-((cos(wave)+.91)/.28)**2))
        r*=min(1,max(0,(d+.063)*21))*max(.22,1-2*max(0,t-.76))
        pt=V((x+(w+r)*sin(a),y-(h+r)*cos(a),knee.z+d+.0035*sin(2*a+t*18+s)))
        # Constrain the concealed upper trousers to the inside of the hanging lames.
        t0=max(0,min(1,(.871-pt.z)/.298))
        fit=max(0,min(1,(pt.z-(.538 if s<0 else .562))/.059))
        if fit:
            delta=.023*min(t0*2.8,1)
            xx=pt.x+.009*t0
            yy=pt.y+.014
            halfwidth=.171+.115*t0+(delta if xx<0 else 0)
            depth=(.137+.079*t0 if yy>=0 else .134+(.206 if s>0 else .105)*t0)
            k=sqrt((xx/halfwidth)**2+(yy/depth)**2)
            if k>1:
                factor=1+fit*(1/k-1)
                pt.x=xx*factor-.009*t0; pt.y=yy*factor-.014
        return pt

    heights=sorted(set([d for d,*_ in sections]+[-.063+i*(.949-knee.z)/34 for i in range(1,34)]))
    loft(tag+' | gathered work trousers',[[point(d,TAU*j/48) for j in range(48)] for d in heights],'cloth')
    for j in [-1,1]:
        path=[point(d,s*(1.61+j*.023)) for d in heights if -.027<d<.81-knee.z]
        tube(tag+' | trouser seam',path,.0017,'cloth' if j<0 else 'clothDark',n=5)


def build():
    paint('straw','#806342',.88)
    paint('rush','#c3a875',.8)
    paint('tabi','#a9a397',.88)
    for s, tag, hip, knee, ankle, f in [
        (1,'L',(.104,-.045,.802),(.182,-.308,.513),(.170,-.238,.155),(.15,-.99,0)),
        (-1,'R',(-.104,.045,.802),(-.255,.045,.460),(-.222,.253,.155),(-.85,-.50,0))]:
        hip,knee,ankle=map(V,(hip,knee,ankle))
        f=V(f).normalized()
        waraji(tag,ankle,f,s)
        suneate(tag,ankle,knee,f,s)
        from trousers import build_leg
        build_leg(tag,ankle,knee,hip,s)
