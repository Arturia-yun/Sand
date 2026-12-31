"""Geometry and materials for the Toyotomi marker. In Blender, +Z up, -Y front."""
from pathlib import Path
from math import sin,cos,pi,tau
import bpy
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
WORK=ROOT/'build'/HERE.name
TEX=WORK/'finishes'
DEST=ROOT/'public/assets/models/markers'
O=V((0,0,0));X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
SURF={}

def ray(a):return V((sin(a),-cos(a),0))
def side(a):return V((cos(a),sin(a),0))
def smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)

def color(code):
    def lin(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    return tuple(lin(int(code[j:j+2],16)/255) for j in (0,2,4))+(1.,)

def paint(name,hexcode,rough,metal=0,coat=0,bump=None,maps=None):
    m=bpy.data.materials.new(name);SURF[name]=m
    m.diffuse_color=color(hexcode);m.metallic=metal;m.roughness=rough;m.use_nodes=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    def add(tag,x,y):
        n=nodes.new('ShaderNode'+tag);n.location=(x,y);return n
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    bs.inputs['Coat Weight'].default_value=coat;bs.inputs['Coat Roughness'].default_value=.17
    if bump:
        scale,h,amt,stretch=bump
        u=add('TexCoord',-1010,185);vec=add('VectorMath',-811,186);vec.operation='MULTIPLY'
        vec.inputs[1].default_value=stretch;link(u.outputs['Object'],vec.inputs[0])
        tex=add('TexNoise',-604,185);link(vec.outputs[0],tex.inputs['Vector'])
        tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3.4
        tex.inputs['Roughness'].default_value=.6
        relief=add('Bump',-363,84);relief.inputs['Strength'].default_value=amt
        relief.inputs['Distance'].default_value=h
        link(tex.outputs['Fac'],relief.inputs['Height']);link(relief.outputs[0],bs.inputs['Normal'])
    if maps:
        def tex(name,yy,data=False):
            img=bpy.data.images.load(str(TEX/name),check_existing=True)
            if data:img.colorspace_settings.name='Non-Color'
            img.pack();img.filepath='//'+name
            n=add('TexImage',-794,yy);n.image=img;n.interpolation='Linear';n.extension='REPEAT'
            return n
        base=tex(maps+'.jpg',460);link(base.outputs[0],bs.inputs['Base Color']);nodes.active=base
        normal=tex(maps+'-normal.png',-214,True);nt=add('NormalMap',-409,-200)
        nt.inputs['Strength'].default_value=.85 if maps=='gilt' else .78
        link(normal.outputs[0],nt.inputs['Color']);link(nt.outputs['Normal'],bs.inputs['Normal'])
        if maps=='gilt':
            orm=tex('gilt-orm.jpg',130,True);sep=add('SeparateColor',-405,116);link(orm.outputs['Color'],sep.inputs[0])
            link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
        else:bs.inputs['Sheen Weight'].default_value=.095
    return m

def palette():
    SURF.clear()
    paint('Gilded gourd','f6b94d',.31,.86,maps='gilt')
    paint('Gold silk','ecae40',.445,.57,maps='silk')
    paint('Selvedge','fac565',.47,.48)
    paint('Ochre thread','ac6723',.52,.34)
    paint('Silk fold','d78e2e',.44,.51)
    paint('Gold inlay','f5c265',.316,.80,.10,(433,.00016,.27,(1,1,1)))
    paint('Gilt','e6ad4c',.286,.855,.10,(362,.00014,.23,(1,1,1)))
    paint('Rolled edge','ffda84',.263,.88)
    paint('Antique brass','a66a29',.357,.76,.07,(212,.00034,.2,(1,1,1)))
    paint('Patina','623b1b',.409,.728)
    paint('Iron','39312c',.375,.655,.035,(424,.00031,.22,(1,1,1)))
    paint('Urushi','201917',.252,.11,.36,(144,.00026,.2,(1,1,.057)))
    paint('Plum lacquer','291511',.308,.11,.31,(243,.00035,.21,(1,1,.111)))
    paint('Sumi','171718',.314,.168,.203,(175,.00021,.21,(1,1,.25)))
    paint('Charcoal lacquer','1a1d20',.246,.167,.36,(224,.00018,.2,(1,1,1)))
    paint('Stone ground','22252a',.686,.105,.055,(491,.00065,.38,(1,1,1)))
    paint('Braided silk','362121',.61,.066,0,(855,.00038,.27,(1,1,1)))
    paint('Saddle','603520',.44,.212)

def group(name):
    global active
    active=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(active)
    return active

def mesh(name,verts,faces,mat,uv=None,sm=True,origin=None):
    m=bpy.data.meshes.new(name)
    if origin is not None:verts=[V(v)-origin for v in verts]
    m.from_pydata(verts,[],faces);m.materials.append(SURF[mat])
    if sm:m.polygons.foreach_set('use_smooth',[True]*len(faces))
    if uv is not None:
        layer=m.uv_layers.new(name='UVMap');layer.data.foreach_set('uv',[f for v in uv for f in v])
    m.update()
    o=bpy.data.objects.new(name,m);active.objects.link(o)
    if origin is not None:o.location=origin
    return o

def shell(name,rows,mat,cyclic=False,cap=True,origin=None):
    w=len(rows[0]);h=len(rows);faces=[]
    for k in range(h if cyclic else h-1):
        a=k*w;b=((k+1)%h)*w
        for i in range(w):
            j=(i+1)%w;faces.append((a+i,a+j,b+j,b+i))
    if cap and not cyclic:faces.extend([tuple(range(w-1,-1,-1)),tuple(range((h-1)*w,h*w))])
    out=mesh(name,[v for row in rows for v in row],faces,mat,origin=origin)
    if cap and not cyclic:
        for f in out.data.polygons[-2:]:f.use_smooth=False
        for e in out.data.edges:
            a,b=e.vertices
            if a//w==b//w and a//w in (0,h-1):e.use_edge_sharp=True
    return out

def turn(name,points,mat,n=64,axis=Z,center=O,cyclic=False):
    axis=axis.normalized()
    u=axis.orthogonal().normalized() if abs(axis.z)<.9 else axis.cross(X).normalized()
    v=axis.cross(u);dirs=[u*cos(tau*j/n)+v*sin(tau*j/n) for j in range(n)]
    org=center+axis*((min(z for z,r in points)+max(z for z,r in points))*.5)
    return shell(name,[[center+axis*z+d*r for d in dirs] for z,r in points],mat,cyclic=cyclic,origin=org)

def ring(name,z,r,thick,mat,n=80,m=8,flat=1):
    return turn(name,[(z+sin(tau*j/m)*thick*flat,r+cos(tau*j/m)*thick) for j in range(m)],mat,n,cyclic=True)

def wire(name,path,rad,mat,n=6,loop=False):
    rows=[];u=None;last=len(path)-1
    for i,p in enumerate(path):
        d=(path[(i+1)%(last+1) if loop else min(last,i+1)]-path[(i-1) if loop else max(i-1,0)]).normalized()
        u=d.orthogonal().normalized() if u is None else (u-d*d.dot(u)).normalized()
        v=d.cross(u);rows.append([p+(u*cos(tau*j/n)+v*sin(tau*j/n))*rad for j in range(n)])
    return shell(name,rows,mat,cyclic=loop,origin=path[len(path)//2])

def inlay(name,scale,base,sidewall,far):
    # Front and top are independent, dimensional inlays. Flatten all five islands
    # into one mesh and retain the negative spaces between the paulownia veins.
    forms=json.loads((TEX/('kiri-map.json' if far else 'kiri.json')).read_text('utf8'))
    vs=[];fs=[]
    def wrap(x,y,h):
        if sidewall:return ray(x/.714)*(.714+h)+Z*(y+base)
        return V((x,-.425+y,base+h))
    for form in forms:
        loops=[];coords=[]
        for curve in form:
            p=len(coords);coords.extend(V(v) for v in curve)
            loops.append(list(range(p,len(coords))))
        # Tell the tessellator about the holes explicitly. With these very
        # slender leaf veins, ear clipping can drop vertices on straight edges.
        contour=[loops[0]]+[loop[::-1] for loop in loops[1:]]
        pts,_,tris,original,_,regions=delaunay_2d_cdt(coords,[],contour,0,1e-7)
        assert len(pts)==len(coords) and all(len(ids)==1 for ids in original)
        start=len(vs);pv=[v*scale for v in coords];n=len(pv)
        hh=.00085 if sidewall else .00062
        vs.extend(wrap(v.x,v.y,hh) for v in pv)
        if not far:vs.extend(wrap(v.x,v.y,-.00044) for v in pv)
        for tri,inside in zip(tris,regions):
            if inside!=[0]:continue
            a,b,c=[original[k][0] for k in tri]
            if (pv[b]-pv[a]).cross(pv[c]-pv[a])<0:b,c=c,b
            fs.append((start+a,start+b,start+c))
            if not far:fs.append((start+c+n,start+b+n,start+a+n))
        if not far:
            p=start
            for loop in loops:
                for i in range(len(loop)):
                    a=p+i;b=p+(i+1)%len(loop);fs.append((a,a+n,b+n,b))
                p+=len(loop)
    obj=mesh(name,vs,fs,'Gold inlay',sm=False,origin=wrap(0,0,0));obj['kamon']='Toyotomi | 五七桐'
    return obj
