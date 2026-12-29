"""Shared materials, model scale and graphic inlays for the Uesugi column."""
from pathlib import Path
import json
from mathutils.geometry import tessellate_polygon
from kit import *
import kit
import hands

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
UP=V((0,0,1)); RIGHT=V((1,0,0)); FRONT=V((0,-1,0))
DECK=.076
STEP=-1.035
PLACE=Matrix.Translation((-.035,.033,DECK)) @ Matrix.Rotation(radians(3),4,'Z')


def palette():
    hands.handshake_materials()
    defs=[
       ('cloth','212229',.89),('clothDark','101219',.88),('Sleeve hemp','222329',.86),
       ('tabi','23252b',.84),('straw','6f5233',.88),('rush','a89165',.81),
       ('linen','3e4247',.81),('Wrist cloth','2c3036',.84),('twill','393c41',.82),
       ('silk','33353b',.66),('cord','88816f',.7),('Obi charcoal','3a3b40',.75),
       ('Navy braid','293345',.68),('Smoke braid','888b87',.68),('Pale silk','d3c7ab',.62),
       ('Leather lace','8f8168',.62),('Grip | binding','706755',.61),('Grip | margin','242021',.61),
       ('leather','35251e',.59),('Mail ground','242629',.81),('Grip lining','232126',.72),
       ('lacquer','171b21',.325,.36),('Raven','10121a',.304,.31),('Urushi rim','373e46',.29,.46),
       ('Raised iron','24282e',.314,.41),('edge','444951',.316,.52),('iron','a69b84',.334,.68),
       ('Brass','b69356',.338,.69),('Electrum','d3b277',.31,.67),('Old brass','806238',.39,.6),
       ('Rings','535456',.401,.62),('Shino','202327',.36,.48),('Ink','111318',.8),
       ('Mast','5d3929',.398,.09),('Stem joint','876142',.462,.08),('Fibre','bbA37e',.79),
       ('Rope','9d815a',.78),('Rope shade','745b40',.76),('Heirloom','b6b2a0',.74),
       ('Rope silk','434853',.72),('Sleeve turn','535960',.69),('Mon paint','dcd5bd',.5,.09),
       ('Flag tape','d8ceb1',.79),('Flag lip','cfc6ac',.81),('Linen stitch','f4edd6',.83),
       ('Sumi on hemp','ebe7d8',.84),('Lacquered rim','151920',.31,.28),
       ('Slate','424750',.74,.1),('Base silver','797c7d',.315,.69),('Pewter','494d54',.37,.57),
       ('Backdrop','777c82',.89),('Sash knot','aaa18b',.7),('Cuff binding','6a6a69',.74),
       ('Kote seam','928774',.71),('Kote fold','333541',.77),('Sheath','19181c',.32,.23),('Thread','8e9594',.65)]
    defs.extend([('Forged lacquer','202529',.35,.22),('Light hemp','3b3e43',.93),
                 ('Sword silk','222327',.77),('Sword horn','24211e',.32,.02),
                 ('Sword same','aca48c',.7),('Sword iron','282725',.36,.53)])
    for key,h,rough,metal in [(d if len(d)==4 else (*d,0.)) for d in defs]:
        paint(key,h,rough,metal)
        m=mats[key]; m.roughness=rough; m.metallic=metal
        rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
        m.diffuse_color=tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in rgb)+(1,)
        nt=m.node_tree; bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        for name,level in [('Base Color',m.diffuse_color),('Roughness',rough),('Metallic',metal)]:
            bs.inputs[name].default_value=level
        if key in ('lacquer','Raven','Raised iron','Urushi rim','Mast','Sheath','Lacquered rim'):
            bs.inputs['Coat Weight'].default_value=.19
            bs.inputs['Coat Roughness'].default_value=.268
        if key in ('cloth','Sleeve hemp','linen','Obi charcoal','silk','Navy braid','Flag tape','Sumi on hemp','Slate','Mast','tabi'):
            tex=nt.nodes.new('ShaderNodeTexNoise'); tex.location=(-590,-150)
            xyz=nt.nodes.new('ShaderNodeTexCoord'); xyz.location=(-990,-120)
            vector=nt.nodes.new('ShaderNodeVectorMath'); vector.operation='MULTIPLY'; vector.location=(-800,-130)
            vector.inputs[1].default_value=(1,1,.036 if key=='Mast' else 1)
            nt.links.new(xyz.outputs['Object'],vector.inputs[0]); nt.links.new(vector.outputs[0],tex.inputs['Vector'])
            tex.inputs['Scale'].default_value=340 if key!='Slate' else 81
            tex.inputs['Detail'].default_value=2.4
            bump=nt.nodes.new('ShaderNodeBump');bump.location=(-268,-176)
            bump.inputs['Distance'].default_value=.00083 if key!='Mast' else .00017
            bump.inputs['Strength'].default_value=.22
            nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
            if rough>.68 and key!='Slate':bs.inputs['Sheen Weight'].default_value=.065
    # A shared PBR material is kept intact in Blender and the portable GLBs.
    armor=mats['Forged lacquer'];nt=armor.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Coat Weight'].default_value=.26;bs.inputs['Coat Roughness'].default_value=.24
    for kind in ('color','orm','normal'):
        im=bpy.data.images.load(str(HERE/('cuirass_'+kind+'.png')));im.pack()
        if kind!='color':im.colorspace_settings.name='Non-Color'
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;tex.extension='EXTEND'
        tex.location=(-730,340-290*('color','orm','normal').index(kind))
        if kind=='color':nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        elif kind=='orm':
            sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(tex.outputs['Color'],sep.inputs[0])
            nt.links.new(sep.outputs[1],bs.inputs['Roughness']);nt.links.new(sep.outputs[2],bs.inputs['Metallic'])
        else:
            normal=nt.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.46
            nt.links.new(tex.outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs[0],bs.inputs['Normal'])
    # Fine slub and broad tension folds distinguish loose hemp from padding.
    for key,scale,distance in [('Light hemp',620,.00035),('Sword same',2200,.00017),('Sword silk',1900,.00011)]:
        m=mats[key];nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale
        tex.inputs['Detail'].default_value=2.;bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value=distance;bump.inputs['Strength'].default_value=.28
        nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
        bs.inputs['Sheen Weight'].default_value=.19 if key=='Light hemp' else .1
    surf=mats['Sumi on hemp']; nt=surf.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    image=bpy.data.images.load(str(HERE/'flag_texture.png')); image.pack()
    tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=image;tex.location=(-634,372)
    nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    nt.nodes.active=tex
    # Use a little back light through the woven ground to make valleys legible.
    tr=nt.nodes.new('ShaderNodeBsdfTranslucent');tr.location=(20,-460)
    nt.links.new(tex.outputs['Color'],tr.inputs['Color'])
    mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(343,280);mix.inputs[0].default_value=.089
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');out.location=(580,316)
    nt.links.new(bs.outputs[0],mix.inputs[1]);nt.links.new(tr.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])


def group(name,parent):
    col=bpy.data.collections.new(name);parent.children.link(col);kit.collection=col
    return col


def ring(radius, height, n=64, center=V((0,0,0))):
    return [center+V((radius*sin(j*tau/n),-radius*cos(j*tau/n),height)) for j in range(n)]


def turned(label,sections,mat,n=64,cap=True):
    ob=surface(label,[ring(r,z,n) for r,z in sections],mat,caps=cap)
    if cap:
        for f in ob.data.polygons[-2:]:f.use_smooth=False
    return ob


def pegged(name,p,direction,r,h,mat='Brass',n=9):
    d=V(direction).normalized();u,v=basis(d)
    return surface(name,[[V(p)+d*h*z+r*k*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)]
                         for k,z in ((.97,-.37),(1,.21),(.78,.77),(.36,1))],mat,caps=True)


def ribbon(label,rows,mat,t=.003,lip=.0009):
    return band(label,rows,mat,t,lip)


def mon_data():
    data=json.loads((HERE/'sparrows.json').read_text())
    verts=[]; fs=[]
    for holes in data:
        paths=[[V((x,y,0)) for x,y in p] for p in holes]
        base=len(verts)
        verts.extend(p for path in paths for p in path)
        for a,b,c in tessellate_polygon(paths):
            i,j,k=base+a,base+b,base+c
            if (verts[j]-verts[i]).cross(verts[k]-verts[i]).z<0:j,k=k,j
            fs.append((i,j,k))
    return verts,fs

SHAPE=mon_data()

def crest(name,project,material):
    vs,fs=SHAPE
    return mesh(name+' | Uesugi bamboo and sparrows',[project(p.x,p.y) for p in vs],fs,material)


def body_point(z,x=0,y=0):
    # Pose space is set by the current figure, in metres before miniature scaling.
    k=min(1,max(0,(z-.75)/.53))
    a=radians(pose_twist)*k
    return V((x*cos(a)-y*sin(a)+sway*k,y*cos(a)+x*sin(a)-lean*k,z-settle))


pose_twist=-11
sway=.019*STEP
lean=.096
settle=.019*abs(STEP)

