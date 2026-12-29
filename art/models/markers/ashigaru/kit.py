"""Geometry vocabulary for the Sand yari ashigaru. World distances in metres."""
import bpy, bmesh
from mathutils import Vector as V, Matrix, Quaternion
from math import *

mats = {}
objects = []
collection = None

def paint(name,hex_string,roughness=.55,metallic=0):
    if name in mats: return name
    m=bpy.data.materials.new(name)
    h=hex_string.lstrip('#')
    rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    color=[(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in rgb]+[1.0]
    m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=color
    bs.inputs['Metallic'].default_value=metallic
    bs.inputs['Roughness'].default_value=roughness
    m.diffuse_color=color
    m.roughness=roughness
    m.metallic=metallic
    mats[name]=m
    return name

for entry in [('skin','a96e4d',.55),('skinLit','ce8d64',.56),('skinShade','8c5138',.59),('hair','211c19',.58),
 ('cloth','acaea9',.76),('clothDark','817e74',.8),('linen','ded3b6',.75),('cord','ad9469',.66),('lacquer','1c1f24',.408,.28),
 ('edge','51545b',.38,.46),('iron','797871',.36,.72),('leather','453026',.57),('silk','e3decf',.7),('black','111215',.52),
 ('mail','34363a',.4,.6),('twill','99968c',.74),('wood','542c1c',.36),('grain','78442a',.36),('wrap','202021',.59),('steel','a4a6a8',.27,.8),
 ('blade','d4d8db',.205,.82),('white','f4f3ef',.72),('hem','deddd8',.74),('plinth','121416',.47,.19),('pewter','999894',.33,.79)]: paint(*entry)

def mesh(name,verts,faces,mat,smooth=True,sub=0,bevel=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.materials.append(mats[mat] if isinstance(mat,str) else mat)
    data.update()
    ob=bpy.data.objects.new(name,data)
    (collection or bpy.context.collection).objects.link(ob)
    objects.append(ob)
    if smooth: data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    if bevel:
        mod=ob.modifiers.new('Edge catch','BEVEL')
        mod.width=bevel; mod.segments=2; mod.harden_normals=True
    if sub:
        mod=ob.modifiers.new('Sculpt','SUBSURF')
        mod.levels=sub; mod.render_levels=sub
    return ob

def surface(name,rows,mat,close=True,caps=False,**kw):
    n=len(rows[0]); f=[]
    for j in range(len(rows)-1):
        for i in range(n if close else n-1):
            a=i+j*n; b=(i+1)%n+j*n
            f.append((a,b,b+n,a+n))
    if caps: f.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
    return mesh(name,[p for row in rows for p in row],f,mat,**kw)

def ell(name,center,radii,mat,n=20,rings=12):
    x,y,z=center; a,b,c=radii
    rows=[]
    for j in range(1,rings):
        t=pi*(j/rings-.5)
        rows.append([(x+a*cos(t)*cos(i*tau/n),y+b*cos(t)*sin(i*tau/n),z+c*sin(t)) for i in range(n)])
    return surface(name,rows,mat,caps=True)

def basis(d,ref=None):
    d=V(d).normalized()
    if ref is None: ref=(0,0,1) if abs(d.z)<.92 else (1,0,0)
    u=V(ref)-d*d.dot(V(ref)); u.normalize()
    return u,d.cross(u)

def tube(name,points,radii,mat,n=8,caps=True):
    ps=list(map(V,points)); rows=[]; u=None
    for j,p in enumerate(ps):
        d=(ps[min(j+1,len(ps)-1)]-ps[max(j-1,0)]).normalized()
        u,v=basis(d,u)
        r=radii if isinstance(radii,(int,float)) else radii[j]
        rows.append([p+r*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)])
    return surface(name,rows,mat,caps=caps)

def band(name, rows, mat, thickness=.003, bevel=.001, close=False,smooth=True):
    ob=surface(name,rows,mat,close=close,smooth=smooth)
    m=ob.modifiers.new('Thickness','SOLIDIFY'); m.thickness=thickness; m.offset=0
    if bevel:
        b=ob.modifiers.new('Edge relief','BEVEL'); b.width=bevel; b.segments=2; b.harden_normals=True
    return ob

def loop(name,ps,r,mat,n=6):
    return tube(name,list(ps)+[ps[0]],r,mat,n,False)


def closed_thread(name,ps,r,mat,n=6):
    # Use a cyclic frame with the residual twist evenly distributed so that
    # the last ring has the same vertices as the first, even on a bent cuff.
    pts=list(map(V,ps)); m=len(pts)
    ts=[(pts[(j+1)%m]-pts[j-1]).normalized() for j in range(m)]
    u=basis(ts[0])[0]; us=[u]
    for j,t in enumerate(ts):us.append(t.rotation_difference(ts[(j+1)%m])@us[-1])
    theta=atan2(ts[0].dot(us[-1].cross(u)),us[-1].dot(u))
    verts=[]; faces=[]
    for j,p in enumerate(pts):
        v=ts[j].cross(us[j]);off=theta*j/m
        for k in range(n):
            a=tau*k/n+off
            verts.append(p+r*(us[j]*cos(a)+v*sin(a)))
            q=j*n+k;w=j*n+(k+1)%n
            faces.append((q,w,(w+n)%(n*m),(q+n)%(n*m)))
    return mesh(name,verts,faces,mat)


def closed_patch(name,outer,inner,mat,sub=0):
    # Front/back grids of a shallow, pressed surface with a joined lip.
    nw,nh=len(outer[0]),len(outer); n=nw*nh
    vs=[p for rows in (outer,inner) for row in rows for p in row];fs=[]
    for i in range(nh-1):
        for j in range(nw-1):
            a=i*nw+j;b=a+1
            fs.extend([(a,b,b+nw,a+nw),(a+n+nw,b+n+nw,b+n,a+n)])
    rim=list(range(nw-1))+list(range(nw-1,n-1,nw))+list(range(n-1,n-nw,-1))+list(range(n-nw,0,-nw))
    for a,b in zip(rim,rim[1:]+rim[:1]):fs.append((a,a+n,b+n,b))
    return mesh(name,vs,fs,mat,sub=sub)

def spline(points,steps=5):
    ps=list(map(V,points)); out=[]
    for i in range(len(ps)-1):
        a,b,c,d=ps[max(i-1,0)],ps[i],ps[i+1],ps[min(i+2,len(ps)-1)]
        for j in range(steps):
            t=j/steps
            out.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))))
    return out+[ps[-1]]
