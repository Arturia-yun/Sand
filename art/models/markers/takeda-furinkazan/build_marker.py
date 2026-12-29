"""Takeda standard geometry helpers and calibrated-master refit entry point.

The delivered .blend retains the calibrated cloth, hitches, plinth and studio.
Run this file with Blender --background --python build_marker.py -- --help.
"""
import bpy
from math import cos, sin, tau, pi, radians
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ART_DIR = 'F:/Project/sand/art/models/markers/takeda-furinkazan'
BUILD_DIR = 'F:/Project/sand/build/takeda-furinkazan'
SCENE_NAME = 'Sand • 武田家 | 風林火山'
Z = Vector((0, 0, 1))


def paint(name, color, roughness=.55, metal=0.0, coat=0.0):
    m = bpy.data.materials.new('Takeda | ' + name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = roughness
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    return m


def mesh(col, name, vs, fs, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update(calc_edges=True)
    for face in me.polygons:
        face.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def rings(col, name, rows, mat, caps=True, smooth=True):
    r = len(rows[0]); n = len(rows)
    fs = [(i*r+j, i*r+(j+1)%r, (i+1)*r+(j+1)%r, (i+1)*r+j) for i in range(n-1) for j in range(r)]
    if caps:
        fs.extend((tuple(reversed(range(r))), tuple(range((n-1)*r, n*r))))
    ob = mesh(col, name, [p for row in rows for p in row], fs, mat, smooth)
    if caps:
        ob.data.polygons[-1].use_smooth = False
        ob.data.polygons[-2].use_smooth = False
    return ob


def frame(points, i, prefer=(0, 1, 0)):
    axis = (points[min(len(points)-1,i+1)]-points[max(0,i-1)]).normalized()
    u = Vector(prefer)
    if abs(axis.dot(u))>.95:
        u=Vector((1,0,0))
    u = (u-axis*u.dot(axis)).normalized()
    return u, axis.cross(u)


def tube(col, name, points, radii, sides, mat, prefer=(0, 1, 0), closed=False):
    pts = [Vector(p) for p in points]
    if isinstance(radii, (int, float)):
        radii = [radii]*len(pts)
    rows = []
    for i, p in enumerate(pts):
        u, v = frame(pts, i, prefer)
        rows.append([p+radii[i]*(u*cos(tau*j/sides)+v*sin(tau*j/sides)) for j in range(sides)])
    if closed:
        rows[-1]=rows[0]
    return rings(col, name, rows, mat, not closed)


def lathe(col, name, rz, mat, n=96, caps=True):
    return rings(col, name, [[Vector((r*cos(tau*j/n),r*sin(tau*j/n),z)) for j in range(n)] for r,z in rz],mat,caps)


def bishi(col, center, normal, width, mat):
    """Four equal lozenges, with narrow diagonal gaps inside one broad diamond.

    The front inlay follows the lacquer wall. Its full height stays between
    the two gold rims instead of projecting above or below the plinth.
    """
    from math import sqrt
    d=Vector(normal).normalized();u=Vector((0,0,1)).cross(d).normalized();v=d.cross(u)
    c=Vector(center);factor=width/.96
    profile=[(.021,1.093),(.037,1.099),(.090,1.099),(.102,1.093),(.113,1.080)]
    def radius(z):
        for (a,r),(b,s) in zip(profile,profile[1:]):
            if a<=z<=b:return r+(s-r)*(z-a)/(b-a)
        return profile[0][1] if z<profile[0][0] else profile[-1][1]
    def on_wall(x,z,depth):
        point=c+u*x+v*z
        distance=sqrt((1.1025 if depth>0 else radius(point.z)+depth)**2-x*x)
        return point+d*(distance-point.dot(d))
    for i,(x,z) in enumerate(((0,.175),(-.25,0),(.25,0),(0,-.175)),1):
        outline=[(factor*(x+.92*a),factor*(z+.92*b)) for a,b in ((0,.175),(-.25,0),(0,-.175),(.25,0))]
        vs=[on_wall(a,b,-.0008) for a,b in outline]
        vs += [on_wall(factor*x+(a-factor*x)*.94,factor*z+(b-factor*z)*.94,.0017) for a,b in outline]
        fs=[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
        ob=mesh(col,f'Plinth | inlaid Takeda lozenge {i}',vs,fs,mat,False)
        ob['heraldry']='Takeda-bishi / four equal lozenges'
        ob['map ratio']=1.0


def plinth(col):
    ink=paint('Black lacquer',(.027,.034,.041),.34,.20,.17)
    deck=paint('Mineral charcoal deck',(.066,.074,.078),.76,.12)
    gold=paint('Satin gold edge',(.62,.355,.085),.27,.82,.12)
    etched=paint('Gold recessed groove',(.22,.104,.025),.40,.74)
    crest=paint('Gold Takeda inlay',(.69,.424,.125),.30,.78)
    lathe(col,'Plinth | black lacquer body',[(1.057,.006),(1.079,.009),(1.093,.021),(1.099,.037),(1.099,.090),(1.093,.102),(1.080,.113),(1.062,.115)],ink,128)
    lathe(col,'Plinth | raised charcoal deck',[(1.057,.110),(1.064,.113),(1.061,.116),(1.046,.117)],deck,128)
    lathe(col,'Plinth | foot ring',[(1.085,.013),(1.098,.016),(1.105,.021),(1.106,.025),(1.103,.028),(1.096,.029)],gold,128,False)
    lathe(col,'Plinth | rolled upper rim',[(1.097,.0985),(1.104,.1005),(1.105,.104),(1.099,.108),(1.087,.114),(1.067,.118),(1.057,.118)],gold,128,False)
    lathe(col,'Plinth | recessed bead',[(1.099,.053),(1.100,.055),(1.100,.060),(1.099,.062)],ink,128,False)
    lathe(col,'Plinth | inner scribed ring',[(1.031,.1168),(1.034,.11715),(1.038,.11714),(1.040,.1168)],etched,128,False)
    bishi(col,(0,-1.101,.0645),(0,-1,0),.092,crest)


H = Vector((cos(radians(11)),sin(radians(11)),0))
N = H.cross(Z)
TOP = 3.598
WIDTH = .690
LENGTH = 2.641


def mast(z):
    return Vector((-.101-.038*(z-.30),-.155+.039*(z-.30),z))


def yard(u):
    return mast(TOP)+H*(.043+u*WIDTH)+Z*(.012*sin(pi*u)-.026*u)


def cloth(u, v):
    t=1-v
    z=TOP-.063-t*LENGTH-.026*u
    z+=.025*u*sin(1.9*pi*t+.44)+.024*u*u*sin(7.6*u-5.5*t)*t+.045*t**6*u**1.4
    # At the hoist the leather tabs hold the silk close. The upper yard limits the wave amplitude.
    roll=(u**.71)*(.13+.87*sin(t*pi*.57))
    gust=roll*(.106*sin(7.9*u-5.8*t+.35)+.047*sin(15.2*u+7.6*t-.62)+.031*cos(5.4*t-4.0*u))
    extra=u*(.019*sin(10.0*t+.60)+.025*sin(4.2*t))*sin(pi*t*.60)
    return mast(z)+H*(.043+u*WIDTH+extra)+N*gust


def strap(col, name, pts, axis, width, mat):
    A = Vector(axis).normalized()*width/2
    rows=[]
    for i,p in enumerate(pts):
        d=pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]
        B=A.cross(d).normalized()*.00165
        rows.append([p-A-B,p+A-B,p+A+B,p-A+B])
    ob=rings(col,name,rows,mat,True,False)
    return ob


def build_standard(col):
    cane=paint('Smoked bamboo',(.249,.113,.042),.38,.05,.15)
    bamboo_edge=paint('Bamboo nodes',(.329,.166,.073),.47,.03)
    dark=paint('Iron cap',(.050,.054,.053),.33,.67)
    hemp=paint('Unbleached head lashing',(.345,.228,.111),.82)
    leather=paint('Worn hide tabs',(.265,.196,.129),.65)
    seam=paint('Dyed silk hem',(.022,.032,.055),.73)
    silk=paint('Indigo silk',(.016,.028,.049),.61)
    nodes=silk.node_tree.nodes
    shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Sheen Weight'].default_value=.13
    img=bpy.data.images.get('flag_texture.png')
    if not img:
        img=bpy.data.images.load(ART_DIR+'/flag_texture.png',check_existing=True)
    if not img.packed_file:
        img.pack()
    tex=nodes.new('ShaderNodeTexImage'); tex.image=img; tex.location=(-380,230)
    silk.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
    coord=nodes.new('ShaderNodeTexCoord'); coord.location=(-710,-20)
    wave=nodes.new('ShaderNodeTexNoise'); wave.location=(-470,-100)
    wave.inputs['Scale'].default_value=405
    wave.inputs['Detail'].default_value=2
    bump=nodes.new('ShaderNodeBump'); bump.location=(-185,-100)
    bump.inputs['Strength'].default_value=.17
    bump.inputs['Distance'].default_value=.0035
    silk.node_tree.links.new(coord.outputs['Object'],wave.inputs['Vector'])
    silk.node_tree.links.new(wave.outputs['Fac'],bump.inputs['Height'])
    silk.node_tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    levels=[.292,.307,.494,.731,.991,1.25,1.51,1.77,2.03,2.29,2.55,2.81,3.07,3.33,3.56,3.736,3.747]
    prices=[.020,.0248,.0246,.0242,.0234,.0226,.022,.0215,.0205,.020,.019,.0184,.0177,.0173,.0167,.016,.012]
    tube(col,'Sashimono | tapered main shaft', [mast(z) for z in levels],prices,22,cane)
    tube(col,'Sashimono | mast butt shoe',[mast(z) for z in (.289,.299,.31,.346,.353)],[.018,.025,.026,.026,.024],20,dark)
    for i, z in enumerate(levels[3:-2],1):
        radius=prices[i+2]
        ps=[mast(z-.007),mast(z-.003),mast(z+.002),mast(z+.008)]
        tube(col,f'Sashimono | bamboo node {i:02d}',ps,[radius*.99,radius*1.072,radius*1.09,radius*.984],16,bamboo_edge)
    tube(col,'Sashimono | bent metal elbow', [mast(TOP-.066),mast(TOP-.010),mast(TOP+.006)+H*.013,yard(-.003)],.015,16,dark)
    tube(col,'Sashimono | tapered crosspiece',[yard(u) for u in (-.105,0,.28,.63,.94,1.015,1.031)], [.017,.016,.0146,.0138,.012,.0102,.007],18,cane,prefer=(0,0,1))
    for k, u in enumerate((.32,.69,1.013),1):
        r=.0152-(.0035*u)
        tube(col,f'Sashimono | crosspiece binding {k}', [yard(u-.009),yard(u-.006),yard(u+.007),yard(u+.013)], [r,r*1.12,r*1.12,r],14,bamboo_edge,prefer=(0,0,1))
    ps=[]
    for j in range(118):
        t=j/117; a=tau*9.7*t
        ps.append(mast(TOP-.038+t*.091)+(H*cos(a)+N*sin(a))*.0205)
    tube(col,'Sashimono | hemp elbow binding',ps,.0038,7,hemp,prefer=(0,0,1))

    nu,nv=30,106
    vs=[cloth(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    ob=mesh(col,'Sashimono | gold text on woven silk',vs,fs,silk)
    uv=ob.data.uv_layers.new(name='Silk weave and brush layout')
    for loop in ob.data.loops:
        i=loop.vertex_index
        uv.data[loop.index].uv=((i%(nu+1))/nu,(i//(nu+1))/nv)
    ob['right column']='疾如風徐如林侵'
    ob['left column']='掠如火不動如山'
    ob['cloth aspect ratio']=round(LENGTH/WIDTH,3)
    ob['source']='Unpōji banner, Nagano Prefectural Museum of History exhibition catalogue item 22'
    for k,u in enumerate((0,1)):
        tube(col,['Sashimono | hoist folded hem','Sashimono | fly folded hem'][k],[cloth(u,j/80)-N*.0015 for j in range(81)],.0038,7,seam)
    for k,v in enumerate((0,1)):
        tube(col,['Sashimono | trailing folded hem','Sashimono | upper folded hem'][k],[cloth(j/38,v)-N*.0011 for j in range(39)],.0038,7,seam,prefer=(0,0,1))

    for i in range(30):
        v=.018+.963*i/29
        a=cloth(0,v); b=mast(a.z+.0009*cos(i*1.77))
        ps=[a-N*.004,a.lerp(b,.52)-N*.009,b-N*.025,b-H*.021-N*.010,b-H*.025+N*.008,b+N*.023,a.lerp(b,.53)+N*.009,a+N*.004]
        strap(col,f'Sashimono | hide hoist tab {i+1:02d}',ps,Z,.0185+.002*cos(i*1.31),leather)
    for i in range(8):
        u=.042+.924*i/7; a=cloth(u,1); b=yard(u)
        ps=[a-N*.004,a.lerp(b,.55)-N*.009,b-N*.017,b+Z*.018-N*.010,b+Z*.018+N*.011,b+N*.016,a.lerp(b,.55)+N*.008,a+N*.004]
        strap(col,f'Sashimono | hide yard tab {i+1:02d}',ps,H,.026+.003*sin(i),leather)
    return vs, fs


MARKS = [
    dict(name='01 | Forward guide', side='R', xy=(.392,-.757), angle=.095, height=.769, stride=.95, target=(.263,-.967,.648), sag=.071, phase=.9),
    dict(name='02 | Left flank guide', side='R', xy=(.785,.362), angle=-.287, height=.734, stride=-.77, target=(.625,.326,.653), sag=.082, phase=2.1),
    dict(name='03 | Rear guide', side='L', xy=(-.438,.687), angle=.209, height=.747, stride=1.14, target=(-.322,.562,.640), sag=.088, phase=3.2),
    dict(name='04 | Right flank guide', side='L', xy=(-.813,-.244), angle=.198, height=.755, stride=-.95, target=(-.696,-.440,.606), sag=.063, phase=4.6),
]


def guy_paths(col, cloth_tree):
    core=paint('Twisted flax rope',(.417,.285,.141),.77)
    dark=paint('Rope fibres in shadow',(.270,.168,.074),.82)
    light=paint('Raised flax fibres',(.514,.361,.189),.83)
    metal=paint('Pole head collars',(.137,.107,.067),.39,.61)
    head=3.686
    tube(col,'Sashimono | rope collar',[mast(head+i) for i in (-.040,-.037,-.032,.027,.032,.037)],[.018,.024,.023,.023,.0245,.017],22,metal)
    tube(col,'Sashimono | rounded finial',[mast(z) for z in (3.724,3.730,3.743,3.754,3.761)],[.0165,.021,.019,.012,.0035],20,metal)

    records=[]
    for i,d in enumerate(MARKS,1):
        end=Vector(d['target'])
        run=end-mast(head); run.z=0; run.normalize()
        start=mast(head+(.012,.013,-.010,-.022)[i-1])+run*.027
        across=run.cross(Z)
        # Tension is high. Small downward and crosswind bows show the four separate cords.
        def suspended(t):
            b=sin(pi*t)
            return start.lerp(end,t)-Z*(d['sag']*b)+across*(.028*b*sin(pi*.71*t+d['phase']))+run*(.046*sin(pi*t))
        pts=[suspended(j/116) for j in range(117)]
        up=(pts[-2]-end).normalized()
        # The first post-grip segment passes entirely through the closed fingers.
        if i in (1,4):
            # Outside the fist the loose tail drops under its own weight.
            tail = .160 if i == 1 else .149
            pts.extend([end-up*.015,end-up*.029])
            for j in range(1,9):
                t=j/8
                dist=tail-.029
                pts.append(end-up*.029-dist*(up*(t-t*t+t**3/3)+Z*(t*t-t**3/3)) + across*.008*t*t)
        else:
            pts.extend([end-up*.015,end-up*.029,end-up*.053,end-up*.065+Z*(-.018),end-up*.063+run*.009-Z*.065,end-up*.050+run*.018-Z*.104,end-up*.043+run*.028-Z*.141])
        prefix=f'Guy {i} | '
        rope=tube(col,prefix+'main flax rope',pts,.00845,10,core,prefer=tuple(across))
        rope['anchored at']=tuple(start)
        rope['grip center']=tuple(end)
        rope['held by']=d['name']
        # The low-profile twisted strands create an irregular fiber highlight at product scale.
        dense=[suspended(j/348) for j in range(349)]
        r1=[];r2=[]
        for j,p in enumerate(dense):
            u,v=frame(dense,j,across)
            a=j*.76+d['phase']
            delta=(u*cos(a)+v*sin(a))*.0071
            r1.append(p+delta);r2.append(p-delta)
        tube(col,prefix+'raised fibre',r1,.00156,5,light,prefer=tuple(across))
        tube(col,prefix+'shadow fibre',r2,.00137,5,dark,prefer=tuple(across))
        knots=[]
        for j in range(38):
            s=j/37; a=tau*2.5*s+d['phase']
            knots.append(mast(start.z-.016*s)+(H*cos(a)+N*sin(a))*(.025+.002*sin(pi*s)))
        tube(col,prefix+'pole hitch',knots,.0075,8,core,prefer=(0,0,1))
        tube(col,prefix+'pole hitch exit',[knots[-1],knots[-1].lerp(start,.55)+Z*.012,start,suspended(.014)],.0077,8,core,prefer=tuple(across))
        hits=0
        for a,b in zip(pts,pts[1:]):
            delta=b-a
            if cloth_tree.ray_cast(a,delta.normalized(),delta.length)[0] is not None:
                hits+=1
        records.append((d,up,hits))
    return records


def camera(col, name, place, target, scale):
    data=bpy.data.cameras.new(name); obj=bpy.data.objects.new(name,data); col.objects.link(obj)
    obj.location=place
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    data.type='ORTHO'; data.ortho_scale=scale; data.lens=62
    data.clip_end=300
    return obj


def lighting(col, name, loc, aim, power, size, color):
    data=bpy.data.lights.new(name,'AREA'); ob=bpy.data.objects.new(name,data); col.objects.link(ob)
    ob.location=loc; ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
    data.energy=power; data.shape='DISK'; data.size=size; data.color=color
    return ob


def studio(scene,col):
    floor=paint('Studio backdrop',(.185,.215,.222),.85)
    mesh(col,'Studio | seamless floor',[(-120,-120,0),(120,-120,0),(120,120,0),(-120,120,0)],[(0,1,2,3)],floor,False)
    lighting(col,'Studio | broad warm key',(-3.7,-4.2,6.7),(0,0,1.35),650,4.7,(1,.89,.73))
    lighting(col,'Studio | cool white fill',(4.3,-3.1,3.55),(0,0,1.5),385,4.4,(.72,.84,1))
    lighting(col,'Studio | high rim',(1.1,3.35,5.8),(0,0,1.52),740,3.65,(.85,.92,1))
    lighting(col,'Studio | reflected ground bounce',(-1.55,-2.6,1.45),(0,0,.52),42,2.5,(1,.94,.83))
    world=bpy.data.worlds.new('Takeda | Overcast studio'); world.use_nodes=True
    bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs['Color'].default_value=(.430,.475,.53,1)
    bg.inputs['Strength'].default_value=.36
    scene.world=world
    hero=camera(col,'Camera | Hero',(4.1,-9.6,4.87),(0,0,1.88),4.26)
    detail=camera(col,'Camera | Four rope overview',(-4.8,-4.6,8.25),(-.05,0,1.57),4.05)
    camera(col,'Camera | Flag inscription',(.75,-9.5,3.75),(.09,0,2.33),3.55)
    camera(col,'Camera | Marching figures',(1.75,-5.1,2.2),(-.02,0,.50),2.58)
    scene.camera=hero
    scene.render.engine='BLENDER_EEVEE_NEXT'
    scene.render.resolution_x=1420; scene.render.resolution_y=1680
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.film_transparent=False
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.27
    return hero,detail


def build_takeda(source=None):
    """Load the calibrated master, or return its already-open scene."""
    from pathlib import Path
    if source is None and bpy.data.scenes.get(SCENE_NAME):
        return bpy.data.scenes[SCENE_NAME]
    source=Path(source) if source else Path(__file__).with_name('takeda-furinkazan.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source.resolve()))
    scene=bpy.data.scenes.get(SCENE_NAME)
    if scene is None or not scene.get('flag clearance refined'):
        raise ValueError('The source must contain the calibrated Takeda master scene.')
    return scene


def set_takeda_view(sc):
    win=bpy.context.window
    if not win:
        return
    win.scene=sc
    for area in win.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
            space.region_3d.view_location=(0,0,1.88)
            space.region_3d.view_distance=5.62
            space.region_3d.view_perspective='ORTHO'
            space.shading.type='SOLID'
            space.shading.color_type='MATERIAL'
            space.shading.light='STUDIO'
            space.overlay.show_overlays=False


def main():
    import argparse
    import hashlib
    import json
    import sys
    from pathlib import Path
    here=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description='Refit and export the calibrated Takeda marker.')
    parser.add_argument('--input',type=Path,default=here/'takeda-furinkazan.blend')
    parser.add_argument('--output',type=Path,required=True,help='Destination .blend copy.')
    parser.add_argument('--references',type=Path,help='Root containing ashigaru/ with the complete blend and source Python modules. Replace the four guides when supplied.')
    parser.add_argument('--export-dir',type=Path,help='GLB destination. Defaults to the output blend directory.')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not bpy.app.background:
        raise RuntimeError('Run this entry point in an isolated Blender background process.')
    source=args.input.resolve();dest=args.output.resolve()
    if source==dest:
        raise ValueError('Choose a separate output file to preserve the calibrated master.')
    refs={}
    if args.references:
        for key in ('ashigaru',):
            path=args.references.resolve()/key/(key+'.blend')
            refs[key]={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    scene=build_takeda(source)
    sys.path.insert(0,str(here))
    if args.references:
        from direct_yari import replace_guides
        replace_guides(scene,args.references.resolve()/'ashigaru/ashigaru.blend')
    dest.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    from export_takeda import export_pair
    out=args.export_dir.resolve() if args.export_dir else dest.parent
    sizes=export_pair(scene,out,here)
    report={'base':str(source),'blend':str(dest),'references':refs,'exports':sizes}
    (out/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('Saved calibrated marker and both GLBs.',flush=True)


if __name__=='__main__':
    main()
