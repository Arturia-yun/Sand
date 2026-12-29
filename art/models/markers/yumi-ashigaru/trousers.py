"""Loose work hakama with gravity-led folds and a soft gathered lower leg.

The concealed seat is shaped to sit inside the existing armour.  There is no
radial clipping of the visible knees. Distances are in metres before legs_fit.
"""
from kit import *


def smooth_rows(rows, x):
    """Cubic Hermite interpolation with shape-preserving scalar tangents."""
    if x <= rows[0][0]:
        return list(rows[0][1:])
    if x >= rows[-1][0]:
        return list(rows[-1][1:])
    i = next(i for i in range(len(rows)-1) if x <= rows[i+1][0])
    h = rows[i+1][0]-rows[i][0]
    u = (x-rows[i][0])/h
    result = []
    for k in range(1, len(rows[0])):
        def tangent(j):
            if j == 0:
                return (rows[1][k]-rows[0][k])/(rows[1][0]-rows[0][0])
            if j == len(rows)-1:
                return (rows[j][k]-rows[j-1][k])/(rows[j][0]-rows[j-1][0])
            a = (rows[j][k]-rows[j-1][k])/(rows[j][0]-rows[j-1][0])
            b = (rows[j+1][k]-rows[j][k])/(rows[j+1][0]-rows[j][0])
            return 0 if a*b <= 0 else 2*a*b/(a+b)
        a,b = rows[i][k], rows[i+1][k]
        result.append((2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*h*tangent(i)
                      +(-2*u**3+3*u*u)*b+(u**3-u*u)*h*tangent(i+1))
    return result


def trouser_rows(side, hip, knee, ankle):
    hip,knee,ankle=map(V,(hip,knee,ankle))
    # Extra cloth is carried by the thigh and falls over the top of the
    # leggings.  The hem continues inside the binding instead of ending in a
    # large, solid scallop. No padding or inflated knee cup is added.
    low = knee.lerp(ankle,.16)
    rows = [
        (knee.z-.083, low.x, low.y, .036, .037),
        (knee.z-.069, low.x, low.y, .039, .041),
        (knee.z-.047, knee.x, knee.y+.006, .071, .071),
        (knee.z-.018, knee.x, knee.y+.011, .109, .097),
        (knee.z+.028, knee.x-side*.005, knee.y+.017, .124, .111),
    ]
    for t,w,h in [(.27,.137,.125),(.48,.138,.127),(.70,.130,.123),(.88,.113,.111),(1,.100,.099)]:
        p = knee.lerp(hip,t)
        rows.append((p.z,p.x,p.y,w,h))
    rows += [(.912,hip.x*.86,hip.y*.95,.086,.092),
             (.951,hip.x*.83,hip.y*.83,.072,.083)]
    rows.sort()
    bottom,top = rows[0][0],rows[-1][0]
    # Long seams and narrow valleys are nearly vertical, with a small
    # directional pull toward the raised knee. The two legs remain asymmetric.
    def point(z,a):
        x,y,w,h = smooth_rows(rows,z)
        height = max(0,min(1,(z-(knee.z-.070))/(hip.z-knee.z+.070)))
        expose = sin(pi*max(0,min(1,(z-bottom)/(top-bottom))))**.55
        phase = a+.10*side+.20*(1-height)*side
        long = (.0100*cos(6*phase+.45*height)
                +.0048*cos(9*phase-.8*height+.6)
                +.0026*sin(13*phase+.5*height+side))
        # Narrow soft valleys between the broader hanging folds.
        valleys = 0
        for angle,depth,width in [(.35,.013,.12),(1.37,.017,.15),(2.54,.011,.13),
                                  (3.50,.014,.13),(4.63,.015,.15),(5.62,.012,.12)]:
            d = atan2(sin(phase-angle),cos(phase-angle))
            valleys -= depth*exp(-(d/width)**2)
        r = (long+valleys)*expose
        gather = exp(-((z-(knee.z-.021))/.055)**2)
        r += .0048*sin(12*a+.55*side)*gather
        # Relaxed cloth hangs lower at the sides of the bent knee. Keep the
        # front under mild tension and let the outer cloth fall by gravity.
        sag = .016*(.35+.65*sin(a)**2)*exp(-((z-(knee.z+.025))/.088)**2)
        zz = z-sag+.0026*sin(4*a+.3)*expose
        return V((x+(w+r)*sin(a),y-(h+r)*cos(a),zz))

    n,m = 96,68
    heights = [bottom+(top-bottom)*i/m for i in range(m+1)]
    cloth = [[point(z,tau*j/n) for j in range(n)] for z in heights]
    seams = [[point(z,side*1.62) for z in heights[4:-4]]]
    return cloth,seams


def fit_under_armour():
    """Shape the concealed seat to a smooth envelope inside the skirt.

    This broad envelope has continuously varying tangents. It deliberately
    ignores the steps between individual armour lames and releases well above
    the exposed knee, so armour cannot imprint horizontal ledges into cloth.
    """
    envelope=[(.55,.49,.42,.40),(.61,.39,.33,.31),(.68,.288,.224,.218),
              (.75,.245,.184,.176),(.82,.210,.153,.146),
              (.89,.175,.125,.119),(.957,.151,.110,.105)]
    center=V((0,-.004,0))
    for ob in bpy.context.scene.objects:
        if not ('gathered work trousers' in ob.name or 'trouser seam' in ob.name):continue
        for v in ob.data.vertices:
            p=v.co
            if p.z<envelope[0][0]:continue
            w,front,back=smooth_rows(envelope,p.z)
            delta=V((p.x-center.x,p.y-center.y,0))
            dist=delta.length
            if not dist:continue
            depth=front if delta.y<0 else back
            limit=dist/sqrt((delta.x/w)**2+(delta.y/depth)**2)
            k=.014;t=max(0,min(1,.5+.5*(limit-dist)/k))
            fitted=limit*(1-t)+dist*t-k*t*(1-t)
            if fitted<dist:
                p.x=center.x+delta.x*fitted/dist
                p.y=center.y+delta.y*fitted/dist
        ob.data.update()


def settle_from_cache():
    from pathlib import Path
    import hashlib,numpy as np
    cache=Path(__file__).with_name('trouser-drape.npz')
    if not cache.exists():return
    with np.load(cache) as stored:
        for tag in ('L','R'):
            ob=bpy.data.objects[tag+' | gathered work trousers']
            xyz=np.array([v.co[:] for v in ob.data.vertices],dtype=np.float32)
            signature=hashlib.sha256(xyz.tobytes()).hexdigest()
            if signature!=str(stored[tag+'_initial']):
                print('Drape cache needs regeneration for',tag)
                continue
            delta=stored[tag]-xyz
            # Keep the sewn, tucked cuff in its regular construction. The
            # simulated drape is released progressively above the knee gather.
            blend=np.clip((xyz[:,2]-.490)/.075,0,1)
            blend=blend*blend*(3-2*blend)
            delta*=blend[:,None]
            seam=bpy.data.objects.get(tag+' | trouser seam')
            if seam:
                fraction=((1.62 if tag=='L' else -1.62)%tau)/tau*96
                column=int(fraction);weight=fraction-column
                for i,v in enumerate(seam.data.vertices):
                    row=i//5+4
                    change=delta[row*96+column]*(1-weight)+delta[row*96+(column+1)%96]*weight
                    v.co+=V(change)
                seam.data.update()
            ob.data.vertices.foreach_set('co',(xyz+delta).ravel())
            ob.data.update()
            ob['drape']='gravity settled, static bake'


def finish_fit():
    """Tuck the hem and give the settled cloth a soft clearance under the skirt."""
    for ob in objects:
        if not ('gathered work trousers' in ob.name or 'trouser seam' in ob.name):continue
        side=1 if ob.name.startswith('L') else -1
        ankle=V((.319,.019,.143) if side==1 else (-.305,.035,.143))
        knee=V((.235,-.034,.500) if side==1 else (-.221,-.014,.503))
        envelope=[(.60,.40,.33,.31),(.65,.315,.231,.225),
                  (.68,.270,.186,.202),(.75,.231,.157,.163),
                  (.82,.201,.140,.138),(.89,.170,.117,.114),(.957,.148,.105,.102)]
        for vertex in ob.data.vertices:
            p=vertex.co
            # The bound opening continues inside the linen and shin backing.
            if p.z<knee.z-.044:
                t=(p.z-ankle.z)/(knee.z-ankle.z);center=ankle.lerp(knee,t)
                d=V((p.x-center.x,p.y-center.y,0));r=d.length
                q=max(0,min(1,(p.z-(knee.z-.069))/.025))
                q=q*q*(3-2*q);limit=.030+.039*q
                if r>limit:
                    p.x=center.x+d.x*limit/r;p.y=center.y+d.y*limit/r
            if p.z<.60:continue
            w,front,back=smooth_rows(envelope,p.z)
            d=V((p.x,p.y+.004,0));r=d.length
            if not r:continue
            depth=front if d.y<0 else back
            limit=r/sqrt((d.x/w)**2+(d.y/depth)**2)
            k=.014;t=max(0,min(1,.5+.5*(limit-r)/k))
            fitted=limit*(1-t)+r*t-k*t*(1-t)
            if fitted<r:p.x=d.x*fitted/r;p.y=-.004+d.y*fitted/r
        ob.data.update()
