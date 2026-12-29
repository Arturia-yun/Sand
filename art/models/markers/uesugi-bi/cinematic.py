"""Original, still Cycles scene for the '毘' marker. The map asset is never changed."""
import sys
from pathlib import Path
import bpy
import random
import numpy as np
from mathutils import noise
if not bpy.app.background:
    raise RuntimeError('Please use a second Blender instance in background mode')
sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent/'ashigaru')]
opts = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft = 'draft' in opts
bpy.ops.wm.open_mainfile(filepath=str(here/'uesugi-bi.blend'), load_ui=False)
from workshop import *
import studio
scratch = ROOT/'build'/'uesugi-bi'
out = scratch if draft else HERE/'renders'
scene = bpy.context.scene
scene.name = '越後 • Mountains at daybreak'
for col in scene.collection.children:
    if col.name.startswith(('01 |', '04 |')):
        col.hide_render = True
        col.hide_viewport = True
studio.configure(scene, draft)
scene.cycles.use_persistent_data = False
scene.cycles.samples = 10 if draft else 80
scene.cycles.adaptive_threshold = .08 if draft else .016
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.sample_clamp_indirect = 6.
scene.render.resolution_x,scene.render.resolution_y = (1504,640) if draft else (3760,1600)
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -.28
scene.render.image_settings.color_depth = '16' if not draft else '8'
scene.render.image_settings.compression = 25
scene.world = bpy.data.worlds.new('Pearl grey')
scene.world.color = (.46,.565,.73)
rng = random.Random(1561)
rr, uni = rng.random, rng.uniform
Z = V((0.,0.,1.))
Y = V((0.,1.,0.))
X = V((1.,0.,0.))
ang = radians(52.)
right = X*cos(ang) + Y*sin(ang)
back = -X*sin(ang) + Y*cos(ang)
portrait = 'close' in opts
D = 13.25 if not portrait else 8.85

def node(tree, kind, **attrs):
    n = tree.nodes.new('ShaderNode'+kind)
    for k,v in attrs.items():setattr(n,k,v)
    return n


def mat(name, color, rough=.69, metal=0, glow=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if glow:
        p.inputs['Emission Color'].default_value=(*color,1)
        p.inputs['Emission Strength'].default_value=glow
    m.diffuse_color = (*color,1)
    return m


def light(name, kind, pos, power, rgb, area, target=(0,0,1.32)):
    data = bpy.data.lights.new(name,kind)
    ob = bpy.data.objects.new(name,data); env.objects.link(ob)
    ob.location=pos; ob.rotation_euler=(V(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    data.energy=power; data.color=rgb
    if kind=='SUN':data.angle=radians(area)
    else:
        data.shape='RECTANGLE'; data.size=area[0]; data.size_y=area[1]


def daybreak():
    cam = bpy.data.cameras.new('Pass | long shot')
    ob = bpy.data.objects.new(cam.name,cam);env.objects.link(ob);scene.camera=ob
    ob.location=-back*D+Z*(.97 if not portrait else 1.23)
    aim = Z*(2.09 if not portrait else 1.20)
    d = (aim - ob.location).normalized()
    ob.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    cam.lens = 40. if not portrait else 77.
    cam.shift_x=.088 if not portrait else .051
    cam.clip_end = 180.
    cam.dof.use_dof = 'pinhole' not in opts
    cam.dof.focus_distance = (aim-ob.location).length-.04
    cam.dof.aperture_fstop = .78 if not portrait else 1.46
    cam.dof.aperture_blades = 8
    cam.dof.aperture_ratio=1.29
    bpy.context.view_layer.update()
    # An unlit camera-only sky, photographed through the lens like a distant backing.
    data = bpy.data.images.load(str(scratch/'valley.png'))
    sky = bpy.data.materials.new('Valley | painted cyclorama');sky.use_nodes = True
    tree=sky.node_tree;tree.nodes.clear();link=tree.links.new
    tex=node(tree,'TexImage',image=data,extension='EXTEND')
    emit=node(tree,'Emission');emit.inputs[1].default_value=1.455
    output=node(tree,'OutputMaterial');link(tex.outputs['Color'],emit.inputs['Color']);link(emit.outputs[0],output.inputs[0])
    sky.cycles.emission_sampling='NONE'
    h,w=scene.render.resolution_y,scene.render.resolution_x
    depth=84.; extent = depth * cam.sensor_width / cam.lens
    uv=[(0.,0.),(1.,0.),(1.,1.),(0.,1.)]
    card=[ob.matrix_world@V(((u-.5+cam.shift_x)*extent,(v-.5)*extent*h/w,-depth)) for u,v in uv]
    bg = mesh('Valley | backdrop',card,[(0,1,2,3)],sky,False)
    layer = bg.data.uv_layers.new()
    for i,p in enumerate(uv):
        layer.data[i].uv = (.17+p[0]*.566,.03+p[1]*.594) if portrait else p
    for v in bg.data.vertices:
        v.co=ob.location+(v.co-ob.location)*1.012+right*(v.co-ob.location).dot(right)*.013+Z*(v.co-ob.location).z*.015
    for vis in ['shadow','diffuse','glossy','transmission','volume_scatter']:
        setattr(bg,'visible_'+vis,False)
    light('Above the pass','SUN',back*10-right*2.06+Z*2.62,7.65,(1.,.681,.379),3.35)
    light('Break in the clouds','SUN',-back*4-right*8+Z*7.57,1.65,(1.,.883,.731),11)
    light('The blue ridge','AREA',back*2+right*4.78+Z*4.75,260,(.765,.841,1.),(1.9,4.5))
    light('Sun on the road','AREA',-back*3.1-right*2.34+Z*2.94,157,(1.,.833,.635),(2.8,3.1))
    light('Morning reflected','AREA',-back*3.37+right*1.04+Z*1.21,41,(.729,.839,1.),(1.3,2.3))
    cloth=bpy.data.materials['Sumi on hemp']
    next(n for n in cloth.node_tree.nodes if n.type=='MIX_SHADER').inputs[0].default_value=.171


def haze(m):
    """Aerial perspective increases behind the bearer's plane. Use view depth for wide angles."""
    t=m.node_tree;link=t.links.new
    o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    p=o.inputs[0].links[0].from_socket
    camera=node(t,'CameraData'); depth = camera.outputs['View Z Depth']
    geometry=node(t,'NewGeometry')
    pos=geometry.outputs['Position']
    xyz=node(t,'SeparateXYZ');link(pos,xyz.inputs[0])
    def math_node(op,a,b):
        n=node(t,'Math',operation=op)
        for j,v in enumerate((a,b)):
            if isinstance(v,(int,float)):n.inputs[j].default_value=v
            else:link(v,n.inputs[j])
        return n.outputs[0]
    clamp=node(t,'MapRange',interpolation_type='SMOOTHERSTEP')
    link(xyz.outputs['Z'],clamp.inputs[0]);clamp.inputs[1].default_value=.0;clamp.inputs[2].default_value=1.49
    clamp.inputs[3].default_value=1.;clamp.inputs[4].default_value=.31
    # Windblown dust below knee height. Screen depth supplies a soft falloff.
    tex=node(t,'TexNoise');link(pos,tex.inputs['Vector']);tex.inputs['Scale'].default_value=.635
    tex.inputs['Detail'].default_value=4.6
    patch=math_node('MULTIPLY',clamp.outputs[0],tex.outputs['Fac'])
    fall=math_node('MULTIPLY',math_node('SUBTRACT',depth,D-.12),.049)
    fall=math_node('MULTIPLY',fall,math_node('ADD',1.,math_node('MULTIPLY',patch,1.7)))
    fade=math_node('SUBTRACT',1.,math_node('POWER',.345,fall))
    shift=math_node('ADD',math_node('MULTIPLY',xyz.outputs['X'],right.x),math_node('MULTIPLY',xyz.outputs['Y'],right.y))
    blend=math_node('ADD',.364,math_node('MULTIPLY',shift,-.121))
    colour=node(t,'MixRGB');link(blend,colour.inputs[0]);colour.inputs[1].default_value=(.435,.486,.51,1);colour.inputs[2].default_value=(.883,.64,.398,1)
    e=node(t,'Emission');link(colour.outputs[0],e.inputs[0]);e.inputs[1].default_value=.88
    m.cycles.emission_sampling='NONE'
    mix=node(t,'MixShader');link(fade,mix.inputs[0]);link(p,mix.inputs[1]);link(e.outputs[0],mix.inputs[2]);link(mix.outputs[0],o.inputs[0])


def ground(x,y):
    # A gently rolling dirt track crossing the ridge, flat under the principal's feet.
    q = x*back.x + y*back.y
    radius = x*x + y*y
    tt = .063*sin(1.11*x+.46*y)*sin(.43*y-.05*x) + .044*cos(x*.8+y*.52)
    tt += .041*sin(x*.248-y*.19) + .015*cos(x*1.76-.84*y)
    return DECK + .00085 + (tt-.0021*q*q)*(1-exp(-radius*1.04)) - .014*max(0,q-8)**1.86


def infantry():
    # Keep the established procession as a local geometry library. This
    # isolates the shot from changes to other markers' figure builders.
    source=HERE/'column.blend'
    with bpy.data.libraries.load(str(source),link=False) as (data,loaded):
        assert '06 | Column' in data.collections
        loaded.collections=['06 | Column']
    column=loaded.collections[0]
    assert column and len(column.objects)==64
    scene.collection.children.link(column)
    materials={m for ob in column.objects for m in ob.data.materials}
    for m in materials:
        tree=m.node_tree
        out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        old=out.inputs[0].links[0].from_node
        assert old.type=='MIX_SHADER' and old.inputs[1].is_linked
        original=old.inputs[1].links[0].from_socket
        tree.links.new(original,out.inputs[0])
        haze(m)
    print(len(column.objects),'supporting figures from local library',flush=True)


env=group('05 | Mists',scene.collection)
daybreak()

infantry()


def path():
    dirt=mat('Path | river gravel',(.122,.071,.041))
    t=dirt.node_tree;link=t.links.new
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    xyz=node(t,'TexCoord');base=xyz.outputs['Object']
    def fractal(scale,detail,rough=.67):
        tex=node(t,'TexNoise');link(base,tex.inputs['Vector']);tex.inputs['Scale'].default_value=scale
        tex.inputs['Roughness'].default_value=rough;tex.inputs['Detail'].default_value=detail
        return tex.outputs['Fac']
    def combine(a,b,k):
        n=node(t,'MixRGB');n.inputs[0].default_value=k;link(a,n.inputs[1]);link(b,n.inputs[2])
        return n.outputs[0]
    mass=fractal(.92,5.6); crumbs=fractal(42,4.5); sand=fractal(194,2.1)
    ramp=node(t,'ValToRGB');link(combine(mass,crumbs,.35),ramp.inputs[0])
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    for j,(v,c) in enumerate([(.245,(.019,.017,.013)),(.414,(.049,.039,.029)),(.49,(.091,.072,.048)),(.553,(.158,.117,.069)),(.679,(.196,.171,.129))]):
        e=ramp.color_ramp.elements.new(v) if j else ramp.color_ramp.elements[0]
        e.position=v;e.color=(*c,1.)
    link(ramp.outputs[0],bs.inputs['Base Color'])
    bump=node(t,'Bump');bump.inputs['Strength'].default_value=.76;bump.inputs['Distance'].default_value=.046
    link(combine(crumbs,sand,.32),bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value=.782;haze(dirt)
    vs=[];fs=[];w=310;h=285
    for j in range(h):
        for i in range(w):
            s=i/w;u=j/h
            r=(s-.42)*34;q=u*31-5.8
            point=right*r+back*q
            x,y=point.xy
            uneven=noise.noise_vector((x*5.2,y*5.2,2.71),noise_basis='PERLIN_ORIGINAL')[0]*.029
            point.z=ground(x,y)+uneven*min(1,max(0,(x*x+y*y-.18)*1.32))
            vs.append(point);k=j*w+i
            if j and i:fs.append((k-w-1,k-w,k,k-1))
    mesh('Wind-blown gravel',vs,fs,dirt)


road=group('07 | Causeway',scene.collection)
path()


def verge():
    """Build stones, seedheads, straw and curving grass blades in batches."""
    vegetation=group('08 | Autumn grasses',scene.collection)
    small=random.Random(45)
    rand,choose=small.uniform,small.choice
    glints=[mat('Grit | %d'%i,c,.8) for i,c in enumerate([
        (.056,.044,.039),(.102,.081,.064),(.162,.136,.103),(.083,.073,.069),(.191,.166,.13),(.19,.146,.084)])]
    stems=[mat('Autumn | %d'%i,c,.79) for i,c in enumerate([
        (.053,.046,.017),(.115,.095,.028),(.181,.105,.027),(.274,.207,.082),
        (.328,.212,.069),(.42,.298,.129),(.141,.117,.066),(.345,.304,.169),(.482,.366,.165)])]
    for m in [*glints,*stems]:haze(m)
    allm=[*glints,*stems]
    vs=[];fs=[];ids=[]
    def face(poly,mid):fs.append(poly);ids.append(mid)
    def emit(name):
        ob=mesh(name,vs,fs,allm[0],False)
        for m in allm[1:]:ob.data.materials.append(m)
        ob.data.polygons.foreach_set('material_index',ids)
        vs.clear();fs.clear();ids.clear()
    def at(r,q,adjust):
        p=right*r+back*q;p.z=ground(p.x,p.y)+adjust
        if (p.x*p.x+p.y*p.y)>.18:
            p.z+=noise.noise_vector((p.x*5.2,p.y*5.2,2.71),noise_basis='PERLIN_ORIGINAL')[0]*.011
        return p
    # Each stone has a rounded, chipped-off top above a shallow sunken base.
    for i in range(6050):
        r,q=rand(-7.2,9.),rand(-4.2,4.8)
        if abs(r)<.59 and abs(q)<.62:continue
        h=.018+.047*min(1,abs(r*.34-q*.57))
        s=rand(.004,.012)+rand(0,1)**6*h
        p=at(r,q,rand(-.013,.0008)-s*.071)
        a=rand(0,tau);u=V((cos(a),sin(a),0))*s;v=Z.cross(u)*rand(.53,1.1)
        top=Z*s*rand(.43,.933);ns=choose([5,6,7]);color=choose([0,0,1,1,1,2,3,3,4,5]);k=len(vs)
        for t,shrink in ((-.81,.71),(.19,1.),(.76,.68)):
            for j in range(ns):
                a=j*tau/ns+rand(-.25,.25)
                vs.append(p+top*(t+rand(-.19,.13))+(u*cos(a)+v*sin(a))*rand(.68,1.17)*shrink)
        for j in range(ns):
            for z in (0,ns):
                b=k+z+j;c=k+z+(j+1)%ns
                face((b,c,c+ns,b+ns),color)
        face(tuple(range(k+2*ns,k+3*ns)),color)
    emit('Ground | slate and river stones')

    def blade(p,lean,height,width,fall,mid,plume=False):
        w=Z.cross(lean).normalized()*width
        k=len(vs)
        curve=Z*height
        for t in (0.,.39,.766,1.):
            pt=p+curve*(t-fall*t*t)+lean*(t*.31+.69*t*t)
            a=w*(.981-.96*t**1.6)
            vs.extend((pt-a,pt+a))
            if t:
                face((k,k+1,k+3,k+2),mid);k+=2
        if plume:
            tip=pt;d=(curve*(1-2*fall)+lean*1.66).normalized();sz=rand(.085,.179)
            w=right*sz*.076
            base=tip-d*sz*.05
            for j in range(10):
                v=rand(.0,.85);h=rand(-1.,1.)
                a=base+d*sz*v;b=a+d*sz*rand(.19,.33)+w*h
                k=len(vs);vs.extend((a-w*.23,a+w*.23,b+Z*.008));face((k,k+1,k+2),choose([11,13,14]))
    for j in range(1030):
        # Dry grass along the far shoulder of the track, rising into lens foreground.
        r,q=rand(-8.2,10.),rand(3.1,7.8)
        if j<435:
            r=rand(-5.4,6.6);q=rand(-4.67,-1.12)
            if -.76<r<1.32 and q> -3.:continue
        if j<135:
            r=rand(-5.9,7.4);q=rand(-1.5,2.77)
            if -2.6<r<3.9:continue
        h=rand(.091,.34)*(.69+rand(0,.99))
        if q<.32:
            h*=max(.24,min(1.35,abs(r-.16)*.31))
        if j<135:h*=.34
        leaf=choose([6,7,7,8,8,9,10,12])
        for _ in range(small.randrange(16,43)):
            a=rand(0,tau);rad=rand(.0,.115);dz=rand(.4,1.12)*h
            p=at(r+rad*cos(a),q+rad*sin(a),-.027)
            lean=(right*cos(a)+back*sin(a))*rand(.084,.69)*dz+right*dz*.25
            blade(p,lean,dz,rand(.0012,.0063),rand(.053,.673),choose([leaf,leaf,leaf,6,7,9,10,11]))
        if h>.21 and small.random()<.62:
            for _ in range(small.randrange(1,5)):
                p=at(r+rand(-.105,.092),q+rand(-.08,.08),-.016)
                blade(p,right*h*rand(-.44,.81)+back*rand(-.095,.106),rand(1.23,1.86)*h,.0034,.11,10,True)
    emit('Ground | swaying heads of grass')
    # Small bundles of flattened stems and scattered leaves on the path.
    for _ in range(3200):
        r=rand(-6.,7.9);q=rand(-3.1,4.6);p=at(r,q,rand(.0,.008))
        if abs(r)<.38 and abs(q)<.45:continue
        a=rand(0,tau);h=rand(.012,.097)
        blade(p,(right*cos(a)+back*sin(a))*h,.018,rand(.001,.004),rand(.39,.985),choose([7,10,8,12,13]))
    emit('Ground | broken straw')

verge()

def expose():
    filename='vanguard' if portrait else 'march'
    if 'save' in opts:
        bpy.context.preferences.filepaths.save_version=0
        bpy.data.images['valley.png'].pack()
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active
                    sp.overlay.show_overlays=False
                    sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
                    sp.region_3d.view_perspective='CAMERA'
                    sp.region_3d.view_camera_zoom=6.8
        scene.render.filepath='//renders/march.png'
        bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'march.blend'),compress=True)
    scene.render.filepath=str(out/(filename+'.png'))
    print('Exposure',scene.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)

expose()
