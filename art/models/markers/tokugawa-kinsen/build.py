"""Sand | Tokugawa Ieyasu's gold fan, in metres. Run only in background Blender."""
import bpy
import math
import sys
from pathlib import Path
from math import pi, tau, cos, sin, radians, exp, sqrt
from mathutils import Vector as V

if not bpy.app.background:
    raise RuntimeError('Run in a separate background Blender process.')
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import plinth
ROOT = HERE.parents[3]
TEMP = ROOT / 'build' / HERE.name
TEXTURES = TEMP / 'textures'
DEST = ROOT / 'public/assets/models/markers'
ARGS = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
QUICK = 'draft' in ARGS
X,Y,Z = V((1,0,0)),V((0,1,0)),V((0,0,1))
# The hanging edge stays almost parallel to the pole, the free cheek falls below the pivot.
HUB = V((.115,0,2.456))
TOP = 4.715
OUTER,INNER = 2.181,.875
STEP = radians(100.25/9)
ANGLES = [STEP*i+radians(d) for i,d in enumerate((0,.09,-.12,.025,.1,-.093,.06,-.08,.045,0))]
MAT = {}

def color(hexcode):
    def lin(c):return c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4
    return tuple(lin(int(hexcode[i:i+2],16)/255) for i in (0,2,4)) + (1,)

def newmat(label,tint,rough,metal=0,coat=0,bump=None):
    m = MAT[label] = bpy.data.materials.new(label)
    m.diffuse_color = color(tint)
    m.roughness, m.metallic, m.use_nodes = rough, metal, True
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=rough*.64
    if bump:
        scale,height,amt,aniso=bump
        def node(t,x,y):
            n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
        uv=node('TexCoord',-1070,0)
        mult=node('VectorMath',-875,0);mult.operation='MULTIPLY'
        mult.inputs[1].default_value=aniso
        tex=node('TexNoise',-635,0);tex.inputs['Scale'].default_value=scale
        tex.inputs['Detail'].default_value=3.5
        depth=node('Bump',-355,0);depth.inputs['Strength'].default_value=amt
        depth.inputs['Distance'].default_value=height
        nt.links.new(uv.outputs['Object'],mult.inputs[0]);nt.links.new(mult.outputs[0],tex.inputs['Vector'])
        nt.links.new(tex.outputs['Fac'],depth.inputs['Height']);nt.links.new(depth.outputs['Normal'],bs.inputs['Normal'])
    return m,bs

def palette():
    plinth.palette(newmat)
    m,bs = newmat('Gold on silk','efb550',.41,.76)
    nt=m.node_tree
    def tex(file,y):
        im=bpy.data.images.load(str(TEXTURES/file))
        if not file.startswith('leaf'): im.colorspace_settings.name='Non-Color'
        im.pack();im.filepath='//'+file
        n=nt.nodes.new('ShaderNodeTexImage');n.image=im;n.location=(-775,y)
        n.interpolation='Linear';n.extension='REPEAT'
        return n
    base=tex('leaf.jpg',390);finish=tex('finish.jpg',70);normal=tex('normal.png',-270)
    separate=nt.nodes.new('ShaderNodeSeparateColor');separate.location=(-385,55)
    n=nt.nodes.new('ShaderNodeNormalMap');n.location=(-379,-260);n.inputs['Strength'].default_value=.82
    nt.links.new(base.outputs[0],bs.inputs['Base Color']);nt.links.new(finish.outputs[0],separate.inputs[0])
    nt.links.new(separate.outputs[1],bs.inputs['Roughness']);nt.links.new(separate.outputs[2],bs.inputs['Metallic'])
    nt.links.new(normal.outputs[0],n.inputs['Color']);nt.links.new(n.outputs[0],bs.inputs['Normal'])
    nt.nodes.active=base
    newmat('Silk piping','c78a38',.49,.54,0,(572,.00022,.21,(1,1,1)))
    newmat('Gold thread','f3c567',.45,.58)
    newmat('Smoked gold','9b6125',.51,.63)
    newmat('Black urushi','1c1614',.28,.09,.34,(198,.00036,.24,(1,1,.35)))
    newmat('Lacquered shaft','281b17',.34,.075,.3,(167,.00027,.29,(1,1,.063)))
    newmat('Leather','251d1b',.54,.015,.04,(504,.00036,.37,(1,1,1)))
    newmat('Braid','201b1a',.71,0,0,(830,.0009,.29,(1,1,1)))
    newmat('Edge','523324',.49,.07,.145)
    newmat('Waxed stitch','876142',.66,.03)
    newmat('Patinated iron','302a28',.40,.69,.065,(286,.00048,.27,(1,1,1)))
    newmat('Bronze','966033',.37,.77,.08,(277,.00022,.25,(1,1,1)))
    newmat('Gilt lip','e2aa53',.31,.84,.095,(429,.00016,.17,(1,1,1)))

def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection

def obj(name,vs,fs,finish,uv=None,smooth=True):
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs);me.materials.append(MAT[finish])
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(fs))
    if uv:
        layer=me.uv_layers.new(name='Silk')
        for i,l in enumerate(me.loops):layer.data[i].uv=uv[l.vertex_index]
    me.update()
    ob=bpy.data.objects.new(name,me);collection.objects.link(ob)
    return ob

def grid(name,rows,finish,closed=True,wrap=False,caps=True,uv=None):
    k=len(rows);n=len(rows[0]);fs=[]
    for j in range(k if wrap else k-1):
        base=j*n;top=(j+1)%k*n
        for l in range(n if closed else n-1):
            m=(l+1)%n;fs.append((base+l,base+m,top+m,top+l))
    if caps and closed and not wrap:
        fs.extend([tuple(range(n))[::-1],tuple(range((k-1)*n,k*n))])
    ob=obj(name,[p for row in rows for p in row],fs,finish,uv)
    if caps and closed and not wrap:
        for f in ob.data.polygons[-2:]:f.use_smooth=False
        for e in ob.data.edges:
            a,b=e.vertices
            if a//n==b//n and a//n in (0,k-1):e.use_edge_sharp=True
    return ob

def lathe(name,center,axis,profile,mat,n=36):
    u=axis.orthogonal().normalized();v=axis.cross(u)
    rays=[cos(tau*j/n)*u+sin(tau*j/n)*v for j in range(n)]
    return grid(name,[[center+axis*z+r*d for d in rays] for z,r in profile],mat)

def tube(name,path,radius,mat,n=7,wrap=False):
    vs=[];u=None;count=len(path)
    for i,p in enumerate(path):
        d=(path[(i+1)%count if wrap else min(i+1,count-1)]-path[i-1 if wrap else max(i-1,0)]).normalized()
        u=d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v=d.cross(u);r=radius[i] if isinstance(radius,list) else radius
        vs.append([p+(u*cos(tau*j/n)+v*sin(tau*j/n))*r for j in range(n)])
    return grid(name,vs,mat,wrap=wrap)

def rounded(w,t,r,n=3):
    r=min(w*.499,t*.499,r)
    return [(a*(w*.5-r)+r*cos((j+i/n)*pi/2),b*(t*.5-r)+r*sin((j+i/n)*pi/2))
        for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for i in range(n+1)]

def ease(t):
    t=max(0,min(t,1));return t*t*(3-2*t)

def radial(a):return V((sin(a),0,cos(a)))
def lateral(a):return V((cos(a),0,-sin(a)))

def frame(i,r):
    a=ANGLES[i];p=HUB+radial(a)*r
    # Each stick occupies a different layer of the pivot. They spring together
    # at the lower hem and slip behind the gilded fabric in stitched channels.
    slide=ease((r-.171)/.7)
    offset=(i-4.5)*.01065*(1-slide) + (.0 if i in (0,9) else .0093)*slide
    p.y=offset + .006*sin(a*3.1)*slide + .0035*sin(r*5.5+i*3.8)*slide
    return p

def ribs(far=False):
    for i,a in enumerate(ANGLES):
        outer=i in (0,9)
        specs=[(-.048,.015),(-.046,.033),(-.040,.048),(-.025,.055),(.003,.056),(.046,.053),
               (.102,.045),(.229,.035),(.44,.029),(.605,.026),(.814,.023),(.862,.022),(.892,.021)]
        specs+= [(z,.021-.005*(z-.892)/1.3) for z in (1.002,1.161,1.362,1.571,1.8,2.007,2.163,2.177,2.18)]
        sections=[]
        if far:
            specs=[specs[k] for k in [0,2,4,6,7,9,10]]
            for j in range(13):
                r=INNER+(OUTER-INNER)*j/12
                specs.append((r,.021-.005*(r-.892)/1.3))
        for r,w in specs:
            width=w+(.011*ease((r-.05)/.54) if outer else 0)
            thickness=.01035+(.008 if outer else .002)*ease((r-.19)/.681)
            if r>2.179:width-=.004;thickness-=.003
            profile=rounded(width,thickness,.00245,1 if far else 3)
            if not far:
                # A slight crown on each polished face breaks up the reflections.
                for pos,sign in [(12,-1),(4,1)]:
                    profile[pos:pos]=[(t*width*sign,sign*(thickness/2+(.000073+.00051*ease((r-.195)/.176))*(1-5*t*t))) for t in (.25,0,-.25)]
            sections.append([frame(i,r)+lateral(a)*x+Y*y for x,y in profile])
        part=grid('Rib %02d | '%(i+1)+('guard' if outer else 'black lacquer'),sections,'Black urushi')
        part['rib number']=i+1
        if outer and not far:
            for s in (-1,1):
                path=[frame(i,r)+lateral(a)*s*(w*.5+.0029)+Y*(-.00909) for r,w in specs if r>.6 and r<2.179]
                tube('Guard | polished arris',path,.00068,'Edge',6)

# Continuous fan: 9 valleys on the frame and 9 mountain folds, with softer
# secondary puckering along the three lapped seams. The outer rim is faceted.
def pleat(u,r):
    i=max(0,min(8,math.floor(u)));q=u-i
    # The cloth follows the *front* of each rib; keep both black guards exposed.
    e=frame(i,r);f=frame(i+1,r)
    for p,h in ((e,i),(f,i+1)):
        if h not in (0,9):p.y-=.00945
    v=e.lerp(f,q)
    bulge=sin(pi*q)
    fac=(r-INNER)/(OUTER-INNER)
    crown=.493+.025*sin(i*2.085+.71*r)
    flute=min(q/crown,(1-q)/(1-crown))
    depth=r*(.0178+.0033*sin(i*4.72+.44*r))
    # Small differences in tension keep the glints from repeating mechanically.
    v.y-=depth*(.90*flute+.10*bulge)
    v.y+=bulge*(.0047*sin(4.81*r+1.34*i+3*q)+.0028*sin(9.2*r+2.1*i+q*6.45)+.0015*sin(r*15.4+10*i-q*8))
    v.y+=.00118*bulge*sin(28*u+5.41*r)*sin(14.03*r+2*u)
    # Fine radial wrinkles sit between the nine principal folds.
    v.y+=bulge*(.0023*sin(u*24.33+sin(4.21*r+i)*.72)+.0013*sin(u*52.74-r*2.07+.42*cos(7*r)))
    v.y+=bulge*.0014*sin(32.28*u+2.93*r)*sin(14*r-11.84*u)
    v+=radial(ANGLES[i]*(1-q)+ANGLES[i+1]*q)*bulge*(.0024*sin(15.13*u+2.7*r)+.0018*sin(8.45*r+3.1*u))
    for band in range(1,4):
        d=(fac-band/4)*(OUTER-INNER)
        if abs(d)<.07:
            v.y-=.0022*exp(-((d+.002)/.004)**2)+.0013*exp(-((d+.009)/.009)**2)
            v.y+=.00125*sin(45*u+17*fac)*exp(-abs(d)*39)
    v.y+=.0017*bulge*(sin(u*49+fac*14)+.43*cos(u*36))*(exp(-fac*35)+exp(-(1-fac)*33))
    return v

def silk(far=False):
    # Align the seam and crease samples with the actual folds. The lower-detail
    # export keeps the points which define the silhouette, not a decimated shard.
    cols=([0,.07,.42,.5,.58,.93] if far else
          [0,.015,.032,.056,.09,.147,.205,.26,.33,.382,.427,.459,.48,.50,.52,.541,.573,.618,.67,.74,.795,.853,.91,.944,.968,.985])
    us=[i+t for i in range(9) for t in cols]+[9.]
    frac=[j/(12 if far else 76) for j in range(13 if far else 77)]
    if not far:
        frac.extend([.002,.007,.993,.998])
        for j in range(1,4):frac.extend([j/4+v for v in (-.007,-.003,-.001,.002,.006)])
    rs=[INNER+(OUTER-INNER)*t for t in sorted(frac)]
    sheet=[];uv=[]
    for r in rs:
        row=[]
        for u in us:
            p=pleat(u,r);row.append(p)
            # Planar gold leaves are laid across the cloth before folding.
            sector=min(math.floor(u),8)
            a=ANGLES[sector]+(u-sector)*(ANGLES[sector+1]-ANGLES[sector])
            uv.append((.021+sin(a)*r/1.12,.024+cos(a)*r/1.12))
        sheet.append(row)
    paper=grid('Nine bays | gilded silk',sheet,'Gold on silk',closed=False,uv=uv)
    paper['channels']=10;paper['radius (m)']=OUTER
    if far:
        # On the map, a five-point cover hides each of the eight back stays.
        for i in range(1,9):
            a=ANGLES[i];data=[];tex=[]
            for r in rs:
                s=pleat(i,r);section=[]
                for t,h in [(1,-.006),(.70,.0183),(0,.0215),(-.70,.0183),(-1,-.006)]:
                    p=s+Y*h+lateral(a)*t*.02
                    section.append(p);tex.append(((p.x-HUB.x)/1.12,(p.z-HUB.z)/1.12))
                data.append(section)
            grid('Sleeve %02d | folded silk'%i,data,'Gold on silk',False,uv=tex)
        return
    for r,name,rad in ((INNER,'inner',.00435),(OUTER,'outer',.00385)):
        tube('Edge | '+name+' silk roll',[pleat(u,r) for u in us],rad,'Silk piping',9)
        inset=r+(.010 if r==INNER else -.010)
        tube('Edge | '+name+' thread',[pleat(u,inset)-Y*.00032 for u in us],.00111,'Gold thread',6)
    for j in range(1,4):
        r=INNER+(OUTER-INNER)*j/4
        tube('Seam %d | shadow'%j,[pleat(u,r)-Y*.00046 for u in us],.00139,'Smoked gold',6)
        tube('Seam %d | selvage'%j,[pleat(u,r-.0039)-Y*.00047 for u in us],.00122,'Gold thread',6)
    # Gilded silk channels enclosing the backs of the intermediate sticks.
    for i in range(1,9):
        a=ANGLES[i];data=[];pair=[[],[]];tex=[]
        for r in rs:
            c=frame(i,r);s=pleat(i,r)
            w=.0197-.003*(r-INNER)/(OUTER-INNER)
            section=[]
            for t,h in [(-1,-.0042),(-.92,.001),(-.75,.011),(-.60,.0188),(-.46,.0201),
                         (0,.0215),(.46,.0201),(.60,.0188),(.75,.011),(.92,.001),(1,-.0042)]:
                p=s+Y*h+lateral(a)*t*w
                section.append(p);tex.append(((p.x-HUB.x)/1.12,(p.z-HUB.z)/1.12))
            data.append(section[::-1]);pair[0].append(section[1]);pair[1].append(section[-2])
            tex[-len(section):]=tex[-len(section):][::-1]
        grid('Sleeve %02d | back of silk'%i,data,'Gold on silk',False,uv=tex)
        # A pinched fold closes the outer pocket. The inner end stays open.
        cap=data[-1]
        obj('Sleeve | closed tip',cap,[tuple(range(len(cap)))],'Silk piping',smooth=False)
        for line in pair:tube('Sleeve | raised seam',line,.00112,'Silk piping',5)
        # A pair of retaining stitches catches the sleeve at the inner hem.
        for offset in (.007,.016):
            c=frame(i,INNER-offset)
            path=[c+lateral(a)*x+Y*y for x,y in rounded(.0235,.015,.004,4)]
            tube('Rib | sleeve tie',path,.00166,'Braid',7,True)

def staff(far=False):
    def turn(name,profile,mat,n=36):return lathe(name,V((0,0,0)),Z,profile,mat,10 if far else n)
    def rad(z):return .0226-.0048*z/TOP
    turn('Staff | dark lacquer',[(z,rad(z)) for z in (.053,.20,1,2,2.5,3.25,4,TOP-.045)],'Lacquered shaft')
    turn('Shoe | blackened iron',[(0,.019),(.003,.0235),(.008,.0248),(.023,.025),(.135,.0249),(.140,.024),(.142,.0217)],'Patinated iron')
    turn('Crown | cap',[(TOP+z,r) for z,r in [(-.085,.0175),(-.082,.0201),(-.078,.0208),(-.014,.0209),(-.008,.0218),(-.004,.019),(-.001,.012),(0,.005)]],'Patinated iron')
    for z,r in [(.121,.0253),(.144,.0235),(TOP-.074,.0215),(TOP-.013,.0222),(2.341,.0225),(2.569,.0225)]:
        turn('Staff | chased lip',[(z+k,r*f) for k,f in [(-.005,.88),(-.0034,1),(.0029,1.008),(.0049,.89)]],'Bronze')
        if not far:turn('Staff | polished edge',[(z-.002,r),(z-.0011,r+.00055),(z-.0001,r)],'Gilt lip')
    turn('Grip | hide',[(.735,.021),(.747,.023),(.765,.024),(1.456,.0237),(1.479,.023),(1.49,.0201)],'Leather')
    for top in (.751,1.474):
        turn('Grip | ferrule',[(top+d,r) for d,r in [(-.017,.021),(-.014,.024),(-.012,.0247),(.011,.0247),(.014,.024),(.017,.021)]],'Patinated iron')
        if not far:
            for s in (-1,1):
                z=top+s*.007
                turn('Grip | fine wire',[(z-.0016,.0243),(z-.0009,.025),(z+.0006,.025),(z+.0015,.0244)],'Bronze')
    if far:return
    # Subtle reinforcement bands and a low-relief spiral overlap on the handle.
    for z in (1.944,2.311,2.608,3.183,3.503,4.08,4.478):
        r=rad(z)
        turn('Staff | black collar',[(z+d,r*f) for d,f in [(-.013,.998),(-.01,1.061),(-.005,1.08),(.006,1.068),(.012,.997)]],'Black urushi')
    for s in (-.00086,.0009):
        ps=[]
        for j in range(36*24+1):
            a=tau*j/36;t=j/(36*24);z=.7665+t*.691+s
            ps.append(V((cos(a)*(.02393-.00031*t),sin(a)*(.02393-.00031*t),z)))
        tube('Grip | wrapped edge',ps,.00068,'Edge' if s>0 else 'Braid',6)
    for z in (2.362,2.541):
        for i in range(7):
            turn('Throat | serving',[(z+i*.0027+d,r) for d,r in [(-.0015,.02005),(-.0008,.0217),(.00005,.0220),(.0014,.02025)]],'Braid',24)

def pivot(far=False):
    # The sticks pivot between two cheeks beneath a small bronze washer.
    for s in (-1,1):
        def turned(name,spec,mat):return lathe(name,HUB,s*Y,spec,mat,12 if far else 48)
        turned('Pivot | cheek',[(.0524,.026),(.0544,.029),(.058,.029),(.059,.027),(.060,.022)],'Patinated iron')
        turned('Pivot | bronze washer',[(.0598,.022),(.0614,.023),(.0633,.0225),(.0647,.0178)],'Bronze')
        turned('Pivot | domed nail',[(.063,.012),(.065,.013),(.068,.011),(.0698,.007),(.0704,.003)],'Gilt lip')
        if not far:
            turned('Pivot | bright rim',[(.0618,.0221),(.0627,.0232),(.0637,.0224)],'Gilt lip')
            turned('Pivot | inset line',[(.0635,.0169),(.0649,.0162),(.065,.0143),(.064,.0136)],'Patinated iron')
            for k in range(12):
                a=tau*k/12;dot=HUB+Y*s*.0640+radial(a)*.0187
                lathe('Pivot | stamped ring',dot,s*Y,[(-.0003,.0012),(.00062,.001),(.00081,.0005)],'Gilt lip',9)
    lathe('Pivot | through pin',HUB,Y,[(-.057,.009),(.057,.009)],'Patinated iron',12)

def bindings(far=False):
    # Three suspension straps along the silk edge. A heel strap
    # secures the outer cheeks to each other underneath the pivot.
    # Narrow black cord takes the base of the folded stack back to the staff.
    for j in range(3 if not far else 1):
        q=(j-1)*.006 if not far else 0.
        c=HUB.z-.057+q
        path=[]
        for k in range(7 if far else 25):
            t=pi*k/(6 if far else 24)+pi*.5
            path.append(V((.023*cos(t),.023*sin(t),c+.0017*cos(t))))
        for k in range(1,9):
            u=k/8
            path.append(V((.082*u,-.023-.031*ease(u),c+.013*ease(u))))
        for k in range(1,13):
            a=-pi/2+pi*k/12
            path.append(V((.082+.019*cos(a),.054*sin(a),c+.013+.005*cos(a))))
        for k in range(7,0,-1):
            u=k/8
            path.append(V((.082*u,.023+.031*ease(u),c+.013*ease(u))))
        tube('Heel | black cord',path,.00345 if not far else .008,'Braid',8 if not far else 5,True)
    for ix,(r,h) in enumerate(((0,.096),(.938,.121),(1.501,.126),(2.09,.178))):
        z=HUB.z+r;cy=frame(0,r).y if ix else 0
        label=['Heel','Lower','Middle','Upper'][ix]
        a=.0226-.0048*z/TOP+.0041
        b=.0237 if ix in (1,2) else .0219
        N=6 if far else 24
        # A leather web runs around the pole and turns back around the fixed rib.
        def outline(d,t):
            def pt(x,y,zz=0):return V((x,y,z+t*h+zz))
            # At the pivot the return is a U around the stack of rib ends.
            if ix==0:
                rim=[]
                D=V((-.669,0,-.743))
                W=V((.743,0,-.669))
                radius=.0095+d
                for q in range(2):
                    sign=1-2*q
                    s=HUB+W*(t*.046)
                    for j in range(3):
                        r=(j if q==0 else 2-j)*.024
                        rim.append(s+D*r+Y*sign*(.059+d-.00021*sin(r*41)))
                    if q==0:
                        for j in range(1,N+1):
                            theta=.5*pi*j/N
                            rim.append(s+D*(.048+radius*sin(theta))+Y*(.050+radius*cos(theta)))
                        for j in range(1,N+1):
                            val=j/N
                            rim.append(s+D*(.048+radius-.0021*sin(pi*val))+Y*(.05-.1*val))
                        for j in range(1,N):
                            theta=.5*pi*j/N
                            rim.append(s+D*(.048+radius*cos(theta))-Y*(.050+radius*sin(theta)))
                return rim
            points=[]
            for k in range(N+1):
                m=pi*.5+pi*k/N
                points.append(pt((a+d)*cos(m),(a+d)*sin(m)))
            for s in (-1,1):
                seq=[.12,.25,.395,.495,.62,.74,.867] if not far else [.27,.64]
                if s==1:seq=seq[::-1]
                for u in seq:
                    y=s*(a+(b-a)*ease(u*1.2)+d-.0037*sin(pi*u)) + u*cy
                    dz=-.0049*sin(u*pi)+.0015*sin(5*u+ix)*sin(pi*u)
                    dz-=t*.011*sin(pi*u)
                    points.append(pt(u*HUB.x,y,dz))
                if s==-1:
                    for j in range(N+1):
                        ang=-pi*.5+pi*j/N
                        points.append(pt(HUB.x+(b+d)*cos(ang),cy+(b+d)*sin(ang)))
            return points
        # Rounded leather edges are separate from the gilded headwork.
        cross=[(-.0046,-.477),(0,-.491),(.001,.476),(-.0046,.49)] if far else [
            (-.0048,-.464),(-.0038,-.49),(-.0021,-.5),(-.00045,-.493),(.0005,-.474),
            (.0006,-.413),(.00017,-.38),(.00051,-.34),(.00076,-.24),(.00081,.13),
            (.0005,.35),(.00015,.396),(.00076,.428),(.0006,.477),(-.00038,.496),
            (-.0022,.5),(-.0039,.488),(-.0048,.461)]
        rows=[outline(d,t) for d,t in cross]
        # The two open ends of the lower strap are captured under the washers.
        grid(label+' | turnback',rows,'Leather',closed=bool(ix),wrap=True,caps=False)
        if not ix:
            for end in (0,-1):
                c=[q[end] for q in rows];obj('Heel | cut edge',c,[tuple(range(len(c)))[::1 if end==0 else -1]],'Edge',smooth=False)
        if not far:
            for sign in (-1,1):
                tube(label+' | welt',outline(.00055,sign*.446),.00138,'Edge',7,bool(ix))
                pts=outline(.00067,sign*.364)
                if ix:pts=pts+[pts[0]]
                # The saddle stitch is intentionally subdued on the black bands.
                vertices=[];faces=[];step=.0084;carry=.0015
                for p,q in zip(pts,pts[1:]):
                    dist=(q-p).length
                    if dist<1e-7:continue
                    d=(q-p)/dist;normal=d.cross(Z).normalized()
                    while carry < dist:
                        pivotpt=p+d*carry
                        offset=len(vertices)
                        for k,rad in ((-.0028,.00024),(-.0016,.0007),(.0017,.0007),(.0028,.00021)):
                            for side in range(5):
                                ang=tau*side/5
                                vertices.append(pivotpt+d*k+(Z*cos(ang)+normal*sin(ang))*rad+Z*(k*.17))
                        for k in range(3):
                            for side in range(5):
                                v=offset+5*k+side;n=offset+5*k+(side+1)%5
                                faces.append((v,n,n+5,v+5))
                        carry+=step
                    carry-=dist
                obj(label+' | saddle stitch',vertices,faces,'Waxed stitch')
        if not ix:continue
        for s in (-1,1):
            for u in (.26,.69):
                y=a+(b-a)*ease(u*1.2)-.0037*sin(pi*u)
                axis=V((.05,s,0)).normalized()
                p=V((u*HUB.x,s*y+u*cy,z-.0044))
                lathe(label+' | dark rivet',p,axis,[(-.002,.0062),(.0007,.0066),(.0022,.0054),(.0029,.0026)],'Patinated iron',8 if far else 20)
                if not far:lathe(label+' | peen',p,axis,[(.00252,.0029),(.0034,.0023),(.00362,.0011)],'Bronze',12)
        if not far:
            # Two lacquered stops hold the loop at the corresponding height.
            for sign in (1,-1):
                p=V((0,0,z+sign*(.5*h+.0019)))
                lathe(label+' | retaining lip',p,Z,[(-.004,a-.004),(-.0017,a+.0001),(.0016,a+.0002),(.0039,a-.004)],'Black urushi',32)

def toggles(far):
    # Five dark crosspieces are visible below the silk on the free side of
    # the museum example. Their precise fixing is an artistic interpretation.
    for i in range(5,10):
        a=ANGLES[i];d=radial(a);w=lateral(a);p=frame(i,.819+.0012*sin(i))
        bar=p-Y*(.0121 if i<9 else .0153)
        sections=[]
        for dist,k in [(-.036,.71),(-.034,.97),(-.031,1),(.030,1),(.034,.97),(.036,.68)]:
            sections.append([bar+w*dist-d*x+Y*y for x,y in rounded(.015*k,.013*k,.003,1 if far else 2)])
        grid('Toggle %02d | dark bamboo'%i,sections,'Black urushi')
        if not far:
            for side in (-1,1):
                path=[p+d*y+w*side*.007-Y*.0061+Y*x for x,y in rounded(.0295 if i!=9 else .036,.018,.005,5)]
                tube('Toggle | silk lashing',path,.00186,'Braid',7,True)
            lathe('Toggle | pin',bar,-Y,[(.0055,.0024),(.0072,.0026),(.0080,.0014)],'Patinated iron',12)

def make(far):
    group('01 | Standard');staff(far)
    group('02 | Frame');ribs(far);pivot(far);toggles(far)
    group('03 | Silk');silk(far)
    group('04 | Mounts');bindings(far)
    for col in bpy.context.scene.collection.children:
        for ob in col.objects:ob.location.z+=plinth.DECK
    group('05 | Plinth');plinth.build(far,TEXTURES,lathe,grid,obj)
    bpy.context.view_layer.update()

if __name__=='__main__':
    import studio
    target=TEMP if QUICK else HERE
    target.mkdir(exist_ok=True,parents=True)
    blend=target/(HERE.name+'.blend')
    if 'reuse' in ARGS:
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        scene=bpy.context.scene
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        scene.name='Sand | 德川家康 · 金扇马印'
        scene.unit_settings.system='METRIC'
        scene['description']='Tokugawa gold fan on a removable chess base. No bearer. Pivot at 2.532 m.'
        scene['deck height (m)']=plinth.DECK
        scene['reference']='Kunozan Toshogu Museum | 金扇馬標'
        palette();make(False)
        print('Editable parts:',len(scene.objects),flush=True)
        studio.build(scene,group('06 | Studio'))
        studio.setup(scene,QUICK)
        bpy.context.view_layer.update()
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=not QUICK)
    studio.setup(scene,QUICK)
    studio.render(scene,ARGS,TEMP if QUICK else HERE/'renders',QUICK)
    if 'export' in ARGS:
        import pack
        out=TEMP if QUICK else DEST
        pack.export(scene,out,TEXTURES,False)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        MAT.clear();palette();make(True)
        pack.export(bpy.context.scene,out,TEXTURES,True)
