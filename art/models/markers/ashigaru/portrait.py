"""Anatomical study for the yari ashigaru. Coordinates here are in mm, chin at z=0."""
from kit import *
from math import sin, cos, sqrt, pi, exp
from bisect import bisect_right

# Cross sections (elevation, half width, foremost plane, occiput).
_SECTIONS = [
    (0, 6, 73, -58), (2, 22, 84, -36), (7, 38, 93, -20),
    (15, 47, 97, -7), (26, 60, 95, 6), (39, 70, 96, 20),
    (55, 75, 98, 41), (71, 78, 98, 61), (82, 82, 96, 78),
    (97, 87, 98, 93), (109, 88, 97, 101), (124, 87, 96, 108),
    (144, 88, 99, 112), (163, 89, 99, 114), (182, 88, 95, 110),
    (201, 83, 88, 103), (216, 74, 80, 95), (230, 61, 67, 81),
    (241, 46, 50, 62), (249, 28, 30, 39), (253, 3, 0, 8)]


def interp(rows,t):
    j = max(0,min(len(rows)-2,bisect_right([r[0] for r in rows],t)-1))
    a,b,c,d = rows[max(j-1,0)], rows[j], rows[j+1], rows[min(j+2,len(rows)-1)]
    span = c[0]-b[0]
    u = min(1,max(0,(t-b[0])/span))
    return tuple(b[k]+(c[k]-b[k])*u*u*(3-2*u)+span*u*(1-u)*(
        (1-u)*(c[k]-a[k])/(c[0]-a[0])-u*(d[k]-b[k])/(d[0]-b[0]))
        for k in range(1,len(a)))


def g(x,w):
    return exp(-(x/w)**2)


def p(x,y,z):
    return (x*.001,y*.001,z*.001)


def field(x,z):
    # Surface displacement in front of the cranium. Broad facial planes precede detail.
    a = abs(x)
    q = 6.1*g(a-55,20)*g(z-101-.23*(a-48),14) - 6.7*g(a-58,15)*g(z-73,15)
    q += 3.5*g(a-26,22)*g(z-88,13) + 3.1*g(a,27)*g(z-15,13)
    q -= 3.2*g(a,24)*g(z-28,4.7)
    q -= 1.6*g(a-32,4)*g(z-43,4)
    # Brow, sockets and lower orbital rim.
    q += 6.0*g(a-28,25)*g(z-140-.15*(a-26),8) + 3.0*g(a,12)*g(z-139,12)
    q -= 7.1*g(a-36,24)*g(z-123-.12*(a-35),11)
    q += 1.4*g(a-33,21)*g(z-111-.10*(a-35),4.5)
    q -= 1.3*g(a-12,7)*g(z-117,9)
    # Bridge, tip cartilage, nasal wings and alar crease.
    q += 16.1*g(a,10.8)*g(z-102,28)+1.8*g(a,11)*g(z-132,20)
    q += 18.7*g(a,11.3)*g(z-87,9.0)+6.5*g(a,4.0)*g(z-78,5.5)
    q += 9.0*g(a-13.8,6.4)*g(z-82,6.2) - 1.3*g(a-20,2.8)*g(z-80,6)
    q -= 3.2*g(a-9.5,3.9)*g(z-77-.14*(a-10),2.2)
    q -= 1.65*g(a-18-(78-z)*.47,3.0)*g(z-67,13)
    # Philtrum and a closed mouth with slightly compressed corners.
    q += 1.55*g(a-4.4,2.8)*g(z-65,8) - .65*g(a,2)*g(z-65,9)
    q += 2.4*g(a,26)*g(z-55,15) - 1.4*g(a-29,4.1)*g(z-46,6)
    h = z-lipline(x)
    q += (3.5*g(h-3,3.9)+4.4*g(h+4,4.7)-1.35*g(h,1.15))*g(a,20)
    return q


def lipline(x):
    return 46.6-2.55*(x/28)**2+.58*g(abs(x)-6,3.3)-.7*g(x,4)-.017*x


def plane(x,z,sec=None):
    w,f,b = sec or interp(_SECTIONS,z)
    u = min(1,abs(x)/w)
    d = (b+f)*.5
    v = sqrt(max(0,1-u*u))
    # Slightly squared face in the malar and temporal region.
    return -f + d*(1-v)*(1-.47*v*g(z-106,101))-field(x,z)*min(1,v*2.7)


def on(x,z,lift=0):
    return p(x,plane(x,z)-lift,z)


def patch(name,rows,mat,flip=False,loop=False,close=False):
    n=len(rows[0])
    faces=[]
    for j in range(len(rows)-1):
        for i in range(n if loop else n-1):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if close:
        faces.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
    if flip:
        faces = [tuple(reversed(f)) for f in faces]
    mesh(name,[v for row in rows for v in row],faces,mat)


def cranium():
    # Extra rows and columns where the facial relief changes most rapidly.
    zs = [0,1,2,4,6,9,12,16,20,23,25,27,29,31,33,35]+list(range(36,57))+list(range(58,74,2))
    zs += list(range(74,92))+list(range(92,151,2))+list(range(151,225,5))+[226,230,234,238,242,246,249,251,252,253]
    angles = [i*.030 for i in range(-28,29)]
    angles = [-1.571,-1.44,-1.31,-1.19,-1.09,-1,-.92,-.88]+angles+[.88,.92,1,1.09,1.19,1.31,1.44,1.571]
    angles += [pi*(.5+i/24) for i in range(1,24)]
    rows=[]
    for z in zs:
        w,f,b=sec=interp(_SECTIONS,z)
        rows.append([p(w*sin(t),plane(w*sin(t),z,sec) if cos(t)>0 else .5*(b-f-(b+f)*cos(t)),z) for t in angles])
    ink=paint('Portrait | complexion','#aa7051',.59)
    patch('Portrait • cranium and facial planes',rows,ink,loop=True,close=True)
    surface=objects[-1].data
    colors=surface.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT')
    for vert in surface.vertices:
        x,y,z=vert.co*1000
        a=abs(x); front=min(1,max(0,-y/52))
        shade=g(z-123,13)*g(a-36,25)+.33*g(z-75,5)*g(x,22)+.3*g(z-33,4)*g(x,21)
        cheeks=g(z-91,21)*g(a-55,22)+.6*g(z-85,10)*g(x,16)
        sun=g(z-105,8)*g(a-48,22)+.61*g(z-100,21)*g(x,7)+.6*g(z-17,10)*g(x,21)
        jaw=min(1,max(0,(56+.21*a-z)/30))*g(a,73)
        tones=[1-.33*shade+.105*cheeks+.13*sun-.22*jaw,1-.39*shade-.11*cheeks+.15*sun-.115*jaw,1-.24*shade-.07*cheeks+.18*sun+.034*jaw]
        colors.data[vert.index].color=[val*(1+front*(mult-1)) for val,mult in zip(mats[ink].diffuse_color[:3],tones)]+[1]
    material=mats[ink]
    shader=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node=material.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='Complexion';node.location=(-430,235)
    material.node_tree.links.new(node.outputs[0],shader.inputs['Base Color'])


def lids(s):
    # The eyeball is visible only within the actual palpebral opening. All the
    # inlaid iris, limbus and pupil surfaces follow the same corneal curvature.
    def bounds(u):
        arc = max(0,1-u*u)**.76
        z=120.3+1.67*u
        return z-3.85*arc*(1+.13*u),z+4.95*arc*(1-.24*u)
    def cornea(u,z,offset=0):
        x=35+18.5*u
        lo,hi=bounds(u)
        dy = 1.15 + 4.55*(1-u*u) - .027*(z-121)**2
        return p(s*x,plane(x,z)-dy-offset,z)
    us = [i/16 for i in range(-16,17)]
    patch('Eyes • sclera',[[cornea(u,lo+(hi-lo)*j/5) for u in us for lo,hi in [bounds(u)]] for j in range(6)],'ivoryEye',s<0)
    for r,c,off in [(7.8,'hair',.34),(6.75,'iris',.55),(4.7,'pupil',.77)]:
        rows=[]
        for j in range(7):
            row=[]
            for i in range(21):
                dx = (i/10-1)*r
                u = (dx+1.9*s-.4)/18.5
                h = sqrt(max(.01,r*r-dx*dx))
                lo,hi = bounds(u)
                low = max(lo-.35,121.2-h)
                high = min(hi+.2,121.2+h)
                row.append(cornea(u,low+(high-low)*j/6,off))
            rows.append(row)
        patch('Eyes • '+c,rows,c,s<0)
    pt=cornea((-.4-.3*s)/18.5,123.6,1.04)
    ell('Eyes • pin light',pt,(.00095,.00060,.00093),'glint',10,6)
    for k in (1,-1):
        rows=[]
        for delta,lift in [(0,0),(1.2,1.18),(2.25,.96),(3.7,-.48),(5.9,-2.8),(9,-7.0)]:
            row=[]
            for u in us:
                z0=bounds(u)[int(k>0)]
                edge=cornea(u,z0,.7)
                amp=1-.68*abs(u)**4
                z=z0+k*delta*amp
                x=35+u*(18.5+delta*.45)
                f=max(0,1-delta/8.8)
                y=plane(x,z)-(plane(35+18.5*u,z0)-edge[1]*1000)*f-lift*amp
                row.append(p(s*x,y,z))
            rows.append(row)
        patch('Eyes • folded lids',rows,'skin',s*k<0)
        tube('Eyes • lash margin',rows[0],[.00013+(.00104 if k>0 else .00038)*(1-u*u)**.52 for u in us], 'lash' if k>0 else 'tear',7)
        if k>0:
            tube('Eyes • lid crease',rows[3],[.00013+.00048*(1-u*u) for u in us],'crease',6)
    # Tapered oblique brow with a subtly raised centre and brushed tail.
    brow=[(12,133,1),(14,133.5,3.1),(21,134.5,3.5),(33,137.5,3.5),(48,141,3.0),(54,141,2.4),(62,139,1.65),(69,135,.1)]
    rows=[]
    for j in range(6):
        row=[]
        for i in range(26):
            x=12+57*i/25
            z,h=interp(brow,x)
            v=j/2.5-1
            row.append(on(s*x,z+h*v+.2*sin(1.5*x),.37+1.38*(1-v*v)))
        rows.append(row)
    patch('Brows • brush',rows,'hair',s<0)
    for i in range(4):
        x=11.8+1.5*i
        tube('Brows • inner taper',[on(s*(x+u*4),131.3+u*6,.75) for u in (0,.35,.72,1)], [.00016,.0005,.00045,.0001],'hair',5)


def mouth():
    xs=[i*1.15 for i in range(-25,26)]
    for k,c in [(1,'upperLip'),(-1,'lowerLip')]:
        rows=[]
        for j in range(6):
            row=[]
            for x in xs:
                w=max(0,1-(x/28.75)**2)
                h=(5.1+1.7*g(abs(x)-6.5,4)) if k>0 else 7.8*w
                row.append(on(x,lipline(x)+k*j*h*w/5,.38+.68*w*sin(pi*j/5)))
            rows.append(row)
        patch('Mouth • vermilion',rows,c,k<0)
    tube('Mouth • seam',[on(x,lipline(x),.87) for x in xs],[.00018+.00068*(1-abs(x/29)**4) for x in xs],'lipSeam',7)
    for s in (-1,1):
        tube('Nose • nostril',[on(s*x,76.5+1.75*sin((x-5)/10*pi),.15) for x in range(5,16)],
            [.0002+.0014*sin(i*pi/10) for i in range(11)],'nostril',8)


def ear(s):
    # Helix, antihelix, ear well and lobe. The ear tilts outward at the top.
    def shell(t,r,lift):
        z=101+32*r*sin(t)
        y=1+17*r*cos(t)*(1+.16*sin(t))+.18*(z-101)
        return p(s*(90+.135*(z-101)+.31*(y-1)+lift),y,z)
    ts=[2*pi*i/32 for i in range(32)]
    prof = [(.02,3),(.30,3),(.46,5),(.61,9),(.72,6),(.81,8),(.88,11),(.96,9),(1,4),(.91,-5),(.77,-10),(.02,-11)]
    patch('Ear • helix',[[shell(t,r,l) for t in ts] for r,l in prof],'skin',s>0,loop=True,close=True)
    patch('Ear • concha',[[shell(t,r,l) for t in ts] for r,l in [(.01,3.5),(.31,3.6),(.44,5.1)]],'earWell',s>0,loop=True,close=True)
    ell('Ear • tragus',p(s*94,-10,97),(.0048,.0055,.008),'skin',12,8)


def hair():
    hairline=[(0,181),(.33,184),(.71,179),(.87,170),(.99,148),(1.12,138),(1.18,103),(1.28,94),(1.39,128),(1.56,135),(1.77,124),(1.86,85),(2.03,71),(2.44,58),(pi,58)]
    def root(t):
        return interp(hairline,abs(t))[0]+.9*sin(t*17)
    def scalp(t,z,depth):
        w,f,b=sec=interp(_SECTIONS,z)
        x=w*sin(t)
        y=plane(x,z,sec) if cos(t)>0 else .5*(b-f-(b+f)*cos(t))
        return p(x+depth*sin(t),y-depth*cos(t),z+depth*max(0,(z-200)/53))
    ts=[pi*i/52 for i in range(-52,52)]
    rows=[]
    for j in range(-1,23):
        row=[]
        for t in ts:
            z0=root(t)
            u=max(0,j/22)
            z=z0+(253-z0)*sin(u*pi/2)
            d=[-1.5,1.2][j+1] if j<1 else 2.5+.5*sin(t*40-u*9)*sin(pi*u)
            row.append(scalp(t,z,d))
        rows.append(row)
    patch('Hair • swept back',rows,'hair',loop=True,close=True)
    for s in (1,-1):
        for i in range(12):
            t=1.172+.016*i if i<8 else 1.92+(i-8)*.05
            z0=root(t*s)
            pts=[scalp(s*(t+.088*u*u),z0-7+(166-z0)*u,2.5) for u in [j/10 for j in range(11)]]
            tube('Hair • side locks',pts,[.00022+.0016*sin(pi*i/10) for i in range(11)],'hair' if i%3 else 'strand',5)


def build():
    for key,color in [('ivoryEye','#c4b49f'),('iris','#593425'),('pupil','#140f10'),('glint','#fff8e9'),('lash','#321c1c'),('tear','#864839'),('crease','#83422d'),('upperLip','#834e3b'),('lowerLip','#a96851'),('lipSeam','#592c26'),('nostril','#542b23'),('earWell','#99543b'),('strand','#39302b')]:
        paint(key,color,.26 if key in {'pupil','iris','ivoryEye'} else .58)
    cranium()
    for s in (-1,1):
        lids(s)
        ear(s)
    mouth()
    hair()
