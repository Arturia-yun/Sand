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


def build_leg(tag, ankle, knee, hip, side):
    paint('Hakama hemp', 'b9b9ad', .86)
    paint('Hakama seam', 'a4a497', .88)
    # Extra cloth is carried by the thigh and falls over the top of the
    # leggings.  The hem continues inside the binding instead of ending in a
    # large, solid scallop. No padding or inflated knee cup is added.
    low = knee.lerp(ankle,.16)
    rows = [
        (knee.z-.083, low.x, low.y, .043, .044),
        (knee.z-.069, low.x, low.y, .050, .050),
        (knee.z-.047, knee.x, knee.y+.006, .079, .078),
        (knee.z-.018, knee.x, knee.y+.011, .109, .097),
        (knee.z+.028, knee.x-side*.005, knee.y+.017, .124, .111),
    ]
    for t,w,h in [(.27,.137,.125),(.48,.138,.127),(.70,.130,.123),(.88,.113,.111),(1,.100,.099)]:
        p = knee.lerp(hip,t)
        rows.append((p.z,p.x,p.y,w,h))
    rows += [(.851,hip.x*.86,hip.y*.95,.092,.102),
             (.891,hip.x*.83,hip.y*.83,.076,.092)]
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
    ob = surface(tag+' | gathered work trousers',
        [[point(z,tau*j/n) for j in range(n)] for z in heights],
        'Hakama hemp',caps=False,sub=1)
    thickness=ob.modifiers.new('Thin hemp shell','SOLIDIFY')
    thickness.thickness=.00035
    thickness.offset=-1
    ob['garment'] = 'loose work hakama'
    ob['fabric_thickness_m'] = .00035
    ob['revision'] = 4
    # Subtle stitched side seam, kept close enough to follow the actual cloth.
    angle = side*1.62
    ps = [point(z,angle) for z in heights[4:-4]]
    tube(tag+' | trouser seam',ps,.00065,'Hakama seam',n=5)
    return ob


def fit_under_armour(post=False):
    """Shape the concealed seat to a smooth envelope inside the skirt.

    This broad envelope has continuously varying tangents. It deliberately
    ignores the steps between individual armour lames and releases well above
    the exposed knee, so armour cannot imprint horizontal ledges into cloth.
    """
    envelope=[(.54,.49,.60,.43),(.61,.37,.46,.32),(.68,.284,.348,.235),
              (.75,.245,.265,.190),(.82,.207,.193,.155),
              (.89,.174,.138,.124),(.946,.150,.112,.107)]
    if post:
        envelope=[(.54,.49,.60,.43),(.61,.315,.46,.245),(.68,.250,.348,.180),
                  (.75,.232,.265,.164),(.82,.207,.193,.150),
                  (.89,.174,.138,.124),(.946,.150,.112,.107)]
    center=V((-.007,-.023,0))
    for ob in bpy.context.scene.objects:
        if not ('gathered work trousers' in ob.name or 'trouser seam' in ob.name):continue
        for v in ob.data.vertices:
            p=v.co
            if p.z<envelope[0][0]:continue
            active=envelope
            if post and ob.name.startswith('L'):
                active=[(.54,.49,.60,.43),(.61,.37,.46,.32),(.68,.284,.348,.235),
                        (.75,.245,.265,.190),(.82,.207,.193,.155),
                        (.89,.174,.138,.124),(.946,.150,.112,.107)]
            w,front,back=smooth_rows(active,p.z)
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
        if post and ob.name.startswith('R') and 'gathered work trousers' in ob.name:
            import numpy as np
            xyz=np.array([v.co[:] for v in ob.data.vertices],dtype=np.float64)
            weight=np.clip((xyz[:,2]-.565)/.045,0,1)*np.clip((.858-xyz[:,2])/.050,0,1)
            weight*=np.clip((xyz[:,1]-.015)/.050,0,1)
            a=np.array([e.vertices[0] for e in ob.data.edges]);b=np.array([e.vertices[1] for e in ob.data.edges])
            count=np.bincount(np.concatenate([a,b]),minlength=len(xyz))[:,None]
            for iteration in range(26):
                sums=np.zeros_like(xyz)
                np.add.at(sums,a,xyz[b]);np.add.at(sums,b,xyz[a])
                xyz+=(sums/count-xyz)*(.52*weight[:,None])
            ob.data.vertices.foreach_set('co',xyz.astype(np.float32).ravel())
            ob.data.update()
    if post:
        from mathutils.bvhtree import BVHTree
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        for tag in ('L','R'):
            cloth=bpy.data.objects[tag+' | gathered work trousers']
            seam=bpy.data.objects[tag+' | trouser seam']
            tree=BVHTree.FromObject(cloth,graph)
            for i in range(0,len(seam.data.vertices),5):
                ring=[seam.data.vertices[i+j] for j in range(5)]
                center=sum((v.co for v in ring),V())/5
                point,normal,index,distance=tree.find_nearest(center)
                shift=point+normal*.00025-center
                for v in ring:v.co+=shift
            seam.data.update()


def settle_from_cache():
    from pathlib import Path
    import hashlib,numpy as np
    cache=Path(__file__).with_name('trouser-drape.npz')
    if not cache.exists():
        raise RuntimeError('Run drape.py to generate the static trouser cache.')
    with np.load(cache) as stored:
        for tag in ('L','R'):
            ob=bpy.data.objects[tag+' | gathered work trousers']
            xyz=np.array([v.co[:] for v in ob.data.vertices],dtype=np.float32)
            signature=hashlib.sha256(xyz.tobytes()).hexdigest()
            if signature!=str(stored[tag+'_initial']):
                raise RuntimeError('Drape cache needs regeneration for '+tag+'; run drape.py.')
            # The tucked lower hem is kept smooth inside the shin binding.
            # Blend out small simulation pinches before adding the thin shell.
            knee=.513 if tag=='L' else .460
            knee=.055+(knee-.055)*1.052
            q=np.clip((xyz[:,2]-(knee-.005))/.092,0,1)
            weight=(q*q*(3-2*q))[:,None]
            settled=xyz+(stored[tag]-xyz)*weight
            delta=settled-xyz
            seam=bpy.data.objects.get(tag+' | trouser seam')
            if seam:
                fraction=((1.62 if tag=='L' else -1.62)%tau)/tau*96
                column=int(fraction);weight=fraction-column
                for i,v in enumerate(seam.data.vertices):
                    row=i//5+4
                    change=delta[row*96+column]*(1-weight)+delta[row*96+(column+1)%96]*weight
                    v.co+=V(change)
                seam.data.update()
            ob.data.vertices.foreach_set('co',settled.ravel())
            ob.data.update()
            ob['drape']='gravity settled, static bake'
