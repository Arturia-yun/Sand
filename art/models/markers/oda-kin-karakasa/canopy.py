"""Karakasa. The crown silhouette follows the open parasol in 御馬印 IV, frame 6.
The folded paper, stay count and fastening details are construction choices.
"""
from math import pi, sin, cos, tau, exp, hypot
from craft import Z, X, V, ray, mesh, surface_rows, lathe, torus, collection, array_polar

R = .784
ROOT_R = .038
RIBS = 32
STAYS = 16
HUB_Z = 3.605


def height(r):
    return 4.219 - .242*r - .272*r*r


def drape(r, t):
    # Tension peaks over the bamboo and fades into the bound rim. Small,
    # continuous variations stop the gilded panels behaving like a metal cone.
    a, f = tau*t, t*RIBS
    a1, a2 = sin(a*3+.38), sin(a*5-.41)
    valley = abs(sin(pi*f))
    q = r/R
    w = (1+.047*a1+.034*a2) * q**1.24
    soften = 1 - .64*exp(-((1-q)/.055)**2)
    sag = -w*soften*(.0057*valley**1.07 + .00105*(1-exp(-36*valley**2)))
    rumple = q * (.00039*sin(58*r+6*a) + .00046*sin(33*r-9*a)) * valley**2
    return (r - .0022*q**4*valley**2, height(r) + sag + rumple)


def washi(col, far):
    # Two connected skins with individually mapped sides, hem and inner wall.
    n, m = RIBS*(3 if far else 12), (7 if far else 36)
    vs, fs, uv = [], [], []
    radii = [ROOT_R + (R-ROOT_R)*i/m for i in range(m+1)]
    length = [0.]
    for x, y in zip(radii, radii[1:]):
        length.append(length[-1]+hypot(y-x,height(y)-height(x)))
    vals = [.011+.978*s/length[-1] for s in length]
    w = n*(m+1)
    for underside in (False,True):
        for r in radii:
            for j in range(n):
                rr, zz = drape(r, j/n)
                vs.append(ray(tau*j/n)*rr+Z*(zz-(.0042 if underside else 0)))
    def strip(first, second, va, vb, reverse):
        for j in range(n):
            k = (j+1)%n
            face = (first+j,second+j,second+k,first+k)
            coords = ((j/n,va),(j/n,vb),((j+1)/n,vb),((j+1)/n,va))
            fs.append(face[::-1] if reverse else face)
            uv.extend(coords[::-1] if reverse else coords)
    for i in range(m):
        strip(i*n,(i+1)*n,vals[i],vals[i+1],False)
        strip(w+i*n,w+(i+1)*n,vals[i],vals[i+1],True)
    strip(m*n,w+m*n,vals[-1],.995,False)
    strip(0,w,vals[0],.005,True)
    cover = mesh(col,'傘紙 | Gilded paper','foil',vs,fs,uv,origin=Z*3.99)
    for e in cover.data.edges:
        i, k = e.vertices
        if i//n == k//n and (i//n)%(m+1) in (0,m):
            e.use_edge_sharp = True
            e.use_seam = True
        if i%n == k%n == 0:
            e.use_seam = True
    cover['panels'] = RIBS
    cover['finish'] = 'Gold leaf on folded paper, gilt on both sides'
    return cover


def crown(col, far):
    # Wide, low button with a rolled lower seat, no spire or emblem.
    n = 40 if far else 160
    profile = [(.018,4.214),(.167,4.167),(.1665,4.193),(.1649,4.207),(.160,4.229),
               (.150,4.251),(.134,4.273),(.111,4.295),(.086,4.311),(.060,4.3218),
               (.037,4.327),(.016,4.3295),(.0045,4.33)]
    if far:
        profile = [profile[i] for i in (0,1,4,6,8,10,12)]
    else:
        # Subdivide along a non-uniform curve, retaining the edge of the brim.
        v = [V(p) for p in profile]
        smooth = [profile[0]]
        for i in range(1,len(v)-1):
            a, b = v[i], v[i+1]
            d = (b-a).length
            m0 = (b-v[i-1]).normalized()*d if i > 1 else V((0,d))
            m1 = (v[i+2]-a).normalized()*d if i+2 < len(v) else V((-d,0))
            for j in range(3):
                t = j/3
                smooth.append(tuple(a*(1-3*t*t+2*t**3)+b*(3*t*t-2*t**3)
                                    +m0*(t-2*t*t+t**3)+m1*(t**3-t*t)))
        profile = smooth + [profile[-1]]
    cap = lathe(col,'天蓋 | Low gilt crown','foil',profile,n,sharp=50)
    # Slightly stretched azimuthal projection, independent of the canopy UV seam.
    arc = [0.]*len(profile)
    for i in range(len(profile)-2,-1,-1):
        arc[i] = arc[i+1]+hypot(profile[i+1][0]-profile[i][0],profile[i+1][1]-profile[i][1])
    layer = cap.data.uv_layers.new(name='UVMap')
    uv = []
    for loop in cap.data.loops:
        i,j = divmod(loop.vertex_index,n)
        a, d = tau*j/n,(arc[i]+.0045)
        # The unseen mounting surface needs its own non-degenerate projection.
        if loop.index >= len(cap.data.loops)-2*n:
            d = profile[i][0]
        uv.extend((.479+sin(a)*d/3.36,.53-cos(a)*d/.84))
    layer.data.foreach_set('uv',uv)
    if far:
        lathe(col,'Crown shoe','bronze',[(.159,4.171),(.180,4.164),(.171,4.178),(.161,4.178)],40,True)
        return
    lathe(col,'天蓋座 | Crown seating','bronze',[(.158,4.171),(.171,4.165),(.179,4.164),
          (.1794,4.166),(.178,4.167),(.171,4.1695),(.16,4.174)],n,True)
    lathe(col,'覆輪 | Crown foot','gold',[(.16,4.172),(.177,4.1635),(.182,4.1648),
          (.183,4.167),(.182,4.1691),(.179,4.17),(.173,4.171),(.171,4.173),(.17,4.1785),
          (.1695,4.181),(.157,4.181)],n,True)
    torus(col,'Edge | Burnished bead','edge',.170,4.18,.0028,.0029,n,10)
    torus(col,'Edge | Shadow line','shade',.1685,4.183,.00155,.00135,n,8)


def rim(col, far):
    # A folded-over hem catches the cut ends of all the ribs.
    n = 64 if far else 320
    z = height(R)
    if far:
        return lathe(col,'Bound rim','gold',[(R-.014,z-.012),(R+.001,z-.007),(R+.002,z+.001),
                     (R-.01,z+.008)],n,True)
    lathe(col,'軒 | Folded gold hem','gold',[(R-.014,z-.009),(R-.009,z-.012),(R-.003,z-.0118),
          (R+.0007,z-.009),(R+.002,z-.006),(R+.0018,z-.002),(R+.0004,z+.0004),
          (R-.013,z+.0108),(R-.019,z+.015),(R-.020,z+.0138),(R-.011,z+.005),(R-.006,z-.003),
          (R-.013,z-.0055)],n,True)
    torus(col,'Rim | Copper lining','bronze',R-.008,z-.0116,.0036,.0027,n,10)
    torus(col,'Rim | Bright face','edge',R+.00042,z-.0035,.00235,.0023,n,10)
    # Deliberately slim line where the leaf is folded back onto the paper.
    torus(col,'Rim | Fold return','bronze',R-.0196,z+.01364,.00165,.00158,n,8)


def rafter(col, far):
    # Shallow split bamboo under each ridge. The top of its rounded rectangle
    # tucks into the paper. Gilt shoes hold the outside ends under the binding.
    steps = 6 if far else 24
    def dims(r):
        return (.0045 + .0025*(r/R), .006 + .0038*(r/R))
    def basis(r):
        d = (ray(0)-Z*(.242+.544*r)).normalized()
        up = d.cross(X)
        return d, up
    def point(r):
        return ray(0)*r + Z*(height(r)-.00325) - basis(r)[1]*dims(r)[1]
    def rib_rows(radii, offset):
        sections = []
        for r in radii:
            w, h = dims(r)
            up = basis(r)[1]
            profile = [(1,-1),(1,1),(-1,1),(-1,-1)] if far else [
                (.67,-1),(.91,-.92),(1,-.71),(1,.76),(.86,1),(-.86,1),(-1,.76),
                (-1,-.71),(-.91,-.92),(-.67,-1)]
            sections.append([point(r) + X*(w+offset)*i+up*(h+offset)*j for i,j in profile])
        return sections
    rows = rib_rows([.073+.703*j/steps for j in range(steps+1)],0)
    surface_rows(col,'親骨 | Bamboo rafter','bamboo',rows,origin=point(.407),sharp=33)
    if far:
        return
    surface_rows(col,'露先 | Copper shoe','bronze',rib_rows([.746,.751,.762,.774,.778],.0013),origin=point(.763))
    surface_rows(col,'Shoe | Gilt lip','gold',rib_rows([.747,.753],.002),origin=point(.75))
    # Small windings have independent geometry, leaving the underside readable
    # even in oblique reflected light, with no painted black lines on the face.
    for i, r in enumerate((.186,.357,.606,.726)):
        for k in range(3):
            s = r + k*.0028
            surface_rows(col,'巻糸 | Binding %d.%d'%(i+1,k+1),'silk',
                         rib_rows([s,s+.00222],.00092),origin=point(s),sharp=30)


def stay_path(t):
    # Two cubic arcs with a continuous tangent give the open S shape visible
    # below the rim. They run from the black ball to every other bamboo rib.
    if t < .5:
        pts = ((.049,3.644),(.197,3.664),(.203,3.766),(.243,3.887))
        s = t*2
    else:
        pts = ((.243,3.887),(.283,4.008),(.384,4.049),(.454,4.037))
        s = t*2-1
    q = 1-s
    a,b,c,d = [V((0,-r,z)) for r,z in pts]
    p = a*q**3 + b*3*s*q*q + c*3*s*s*q + d*s**3
    tangent = ((b-a)*q*q + (c-b)*2*s*q + (d-c)*s*s).normalized()
    return p, tangent


def brace(col, far):
    n = 6 if far else 14
    def section(t, add=0):
        p, d = stay_path(t)
        z = d.cross(X)
        half = .0087 + .00185*(1-t) + add
        depth = .011 + .00165*sin(pi*t) + add
        return [p+X*(half*cos(tau*i/n))+z*(depth*sin(tau*i/n)) for i in range(n)]
    m = 9 if far else 46
    rows = [section(i/m) for i in range(m+1)]
    surface_rows(col,'弓骨 | Curved black stay','lacquer',rows,origin=stay_path(.5)[0],sharp=0)
    # Saddle on the underside of the bamboo. Using a pin through the side of
    # the shoe makes the junction read as a physical, two-piece attachment.
    r = .451
    seat = ray(0)*r + Z*(height(r)-.0203)
    axis = (ray(0)-Z*(.242+.544*r)).normalized()
    if far:
        lathe(col,'Saddle','bronze',[(.014,-.026),(.014,.022)],6,center=seat,axis=axis,sharp=0)
        return
    for t0,t1,name in ((.025,.065,'Hub'),(.917,.990,'Shoe')):
        surface_rows(col,name+' | Bronze binding','bronze',[
            section(t0,.0004), section(t0+.004,.0018),section((t0+t1)*.5,.002),
            section(t1-.004,.0018),section(t1,.0004)],origin=stay_path(t0)[0])
        for j, t in enumerate((t0+.006,t1-.008)):
            surface_rows(col,name+' | Gold edge %d'%(j+1),'edge',[
                section(t-.0019,.0016),section(t,.0028),section(t+.0019,.0016)],origin=stay_path(t)[0])
    lathe(col,'留金 | Rib saddle','bronze',[(.01,-.032),(.015,-.03),(.0165,-.025),
          (.0165,.023),(.015,.028),(.0105,.031)],20,center=seat,axis=axis)
    for i in (-1,1):
        torus(col,'Saddle | Band '+str(i),'gold',.0164,.021*i,.0014,.002,20,8,seat,axis)
    pin = stay_path(.973)[0] + Z*.004
    lathe(col,'鋲 | Cross pin','gold',[(.002,-.018),(.005,-.0175),(.0063,-.014),(.0056,-.012),
          (.0056,.012),(.0063,.014),(.005,.0175),(.002,.018)],16,center=pin,axis=X)


def build(col, far):
    shell = collection('01 | 金唐傘 · Canopy', col)
    washi(shell,far)
    rim(shell,far)
    crown(shell,far)
    ribs = collection('02 | 親骨 · Rafters', col)
    rafter(ribs,far)
    array_polar(ribs, RIBS)
    stays = collection('03 | 弓骨 · Curved stays', col)
    brace(stays,far)
    array_polar(stays, STAYS)
