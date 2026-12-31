"""Shared model assembly, lighting, and cameras for the editable study."""
from kit import *
import sys
from pathlib import Path
import kit, upper, archery, stance, portrait_yumi, cuirass, quiver, fittings, trousers, kabuto

def surface_finish():
    weave={'Gaiter | ash linen','Gaiter | facing','Gaiter | braid','Trousers | hemp','Braided hemp','Shoulder binding','Kote silk','Kote backing','Suneate backing','Suneate hemp','Suneate stitch','tabi','linen','twill','cord','wrap','cloth','silk'}
    fibre=weave | {'Rush fibre','rush','straw','clothDark','white','hem','Wrist cloth','Indigo tape','Kote piping','Kote seam','Draw leather','Deerskin','Rattan','Quill','Hawk','Flight'}
    urushi={'lacquer','Suneate iron','Burnished ridge','edge','mail','Kusari wire'}
    bamboo={'wood','grain','Shunkei','Ya','Bamboo','Reed'}
    for key,m in mats.items():
        if key=='Trousers | hemp':scale,depth,strength,low,high=204,.00046,.26,.76,1.20
        elif key in weave:scale,depth,strength,low,high=204,.00074,.37,.53,1.31
        elif key in fibre:scale,depth,strength,low,high=230,.00072,.36,.60,1.18
        elif key in urushi:scale,depth,strength,low,high=148,.00032,.21,.59,1.51
        elif key in bamboo:scale,depth,strength,low,high=104,.00028,.23,.47,1.46
        elif key in ['skin','skinLit','skinShade','lowerLip','upperLip']:scale,depth,strength,low,high=115,.00027,.20,.81,1.08
        elif key in ['iron','pewter','steel','blade','leather','Horn','Suneate welt']:scale,depth,strength,low,high=138,.00026,.17,.67,1.33
        else:continue
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        def node(what,x,y):
            ob=m.node_tree.nodes.new('ShaderNode'+what)
            ob.location=(x,y)
            return ob
        link=m.node_tree.links.new
        coord=node('TexCoord',-1020,20)
        grain=node('TexNoise',-800,0); grain.inputs['Scale'].default_value=scale
        grain.inputs['Detail'].default_value=2.4
        link(coord.outputs['Object'],grain.inputs['Vector'])
        mix=node('MixRGB',-357,300);mix.blend_type='MIX'
        for index,weight in [(1,low),(2,high)]:mix.inputs[index].default_value=[c*weight for c in m.diffuse_color[:3]]+[1.0]
        link(grain.outputs['Fac'],mix.inputs[0]);link(mix.outputs[0],bs.inputs['Base Color'])
        bump=node('Bump',-290,-170);bump.inputs['Distance'].default_value=depth;bump.inputs['Strength'].default_value=strength
        link(grain.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        if key in {'skin','skinLit','skinShade','lowerLip','upperLip'}:
            bs.inputs['Subsurface Weight'].default_value=.089
            bs.inputs['Subsurface Scale'].default_value=.011
        if key in fibre:bs.inputs['Sheen Weight'].default_value=.11
        if key in urushi or key in weave or key in bamboo:
            # Low-frequency mottling breaks up the reflection independently of
            # the microrelief. The roughness range is centred on the original finish.
            cloud=node('TexNoise',-1060,600);cloud.inputs['Scale'].default_value=31 if key in urushi else 43
            cloud.inputs['Detail'].default_value=4.7;cloud.inputs['Roughness'].default_value=.645
            link(coord.outputs['Object'],cloud.inputs['Vector'])
            satin=node('MapRange',-530,700);span=.129 if key in urushi else .068
            for name,value in [('From Min',.27),('From Max',.73),('To Min',m.roughness-span),('To Max',m.roughness+span)]:
                satin.inputs[name].default_value=value
            link(cloud.outputs['Fac'],satin.inputs['Value']);link(satin.outputs[0],bs.inputs['Roughness'])
        if key in bamboo:
            orientation=node('VectorMath',-1050,-370);orientation.operation='MULTIPLY'
            orientation.inputs[1].default_value=(.38,5.8,4.1) if key=='Ya' else (3.9,5.3,.31)
            link(coord.outputs['Object'],orientation.inputs[0]);link(orientation.outputs[0],grain.inputs['Vector'])
        if key in weave:
            # Cross-grain and a slightly wandering weft, at real cloth scale.
            cross=node('Math',-520,-675);cross.operation='MULTIPLY'
            for i,axis in enumerate(('X','Z')):
                wave=node('TexWave',-1050+225*i,-760);wave.bands_direction=axis
                wave.inputs['Scale'].default_value=386+i*37
                wave.inputs['Distortion'].default_value=2.5
                wave.inputs['Detail Scale'].default_value=2.8
                link(coord.outputs['Object'],wave.inputs['Vector']);link(wave.outputs[0],cross.inputs[i])
            thread=node('Bump',-31,-476);thread.inputs['Distance'].default_value=.000147
            thread.inputs['Strength'].default_value=.32
            link(cross.outputs[0],thread.inputs['Height']);link(bump.outputs[0],thread.inputs['Normal'])
            link(thread.outputs[0],bs.inputs['Normal'])
        if key in {'lacquer','Suneate iron'}:
            bs.inputs['Coat Weight'].default_value=.17;bs.inputs['Coat Roughness'].default_value=.31
            # Thin areas of the top coat show the warmer ground in islands.
            wear=node('MapRange',-788,855)
            for name,value in [('From Min',.595),('From Max',.79),('To Min',0),('To Max',.37)]:wear.inputs[name].default_value=value
            link(cloud.outputs['Fac'],wear.inputs['Value'])
            faded=node('MixRGB',-90,488);faded.inputs[2].default_value=(.089,.066,.05,1)
            link(wear.outputs[0],faded.inputs[0]);link(mix.outputs[0],faded.inputs[1]);link(faded.outputs[0],bs.inputs['Base Color'])
        if key in {'tabi','Gaiter | ash linen','Gaiter | facing','Suneate hemp','rush','straw'}:
            level=node('SeparateXYZ',-1315,620);link(coord.outputs['Object'],level.inputs[0])
            dust=node('MapRange',-760,745)
            for name,value in [('From Min',.065),('From Max',.32),('To Min',.43),('To Max',0)]:dust.inputs[name].default_value=value
            link(level.outputs['Z'],dust.inputs['Value'])
            stained=node('MixRGB',-70,310);stained.blend_type='MULTIPLY'
            stained.inputs[2].default_value=(.52,.39,.27,1)
            link(dust.outputs[0],stained.inputs[0]);link(mix.outputs[0],stained.inputs[1]);link(stained.outputs[0],bs.inputs['Base Color'])
        bs.location=(260,150)
        next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL').location=(660,150)

def group(title,parent=None):
    c=bpy.data.collections.new(title)
    (parent or scene.collection).children.link(c)
    kit.collection=c
    return c

def build_figure():
    archery.colours()
    person=group('Ashigaru')
    group('01 · Suneate, kyahan and waraji',person); stance.build()
    group('02 · Dō, obi and kusazuri',person); cuirass.build()
    trousers.fit_under_armour()
    if 'settle' not in sys.argv:
        sys.path.insert(1, str(Path(__file__).resolve().parent.parent))
        from fitted_hakama import tailor
        trousers.settle_from_cache()
        tailor('yumi')
    group('03 · Kosode and kote',person); upper.arms()
    group('04 · Tenouchi and yugake',person); upper.push_hand(); upper.draw_hand()
    group('05 · Archer',person)
    j=len(objects); portrait_yumi.build()
    for ob in objects[j:]:ob.data.transform(upper.HEAD)
    group('06 · Kabuto',person); kabuto.build()
    bow=group('Yumi'); archery.yumi(); archery.arrow(archery.NOCK,archery.F,.937)
    arrows=group('Ebira'); quiver.build(archery.arrow)
    blade=group('Uchigatana'); j=len(objects); fittings.sword()
    mat=Matrix.Translation((-.013,.012,.064)) @ Matrix.Diagonal((1.0,.95,.995,1.0))
    for ob in objects[j:]:ob.data.transform(mat)
    base=group('Plinth');fittings.plinth()
    surface_finish()
    return [person,bow,arrows,blade,base]

def setup(sc,draft,folder):
    global scene,quick,out,parts,studio,cam,camdata
    scene=sc;quick=draft;out=folder
    scene.unit_settings.system='METRIC'
    try:scene.render.engine='CYCLES'
    except TypeError as why:print(why)
    scene.cycles.samples=5 if quick else 26
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2
    scene.cycles.adaptive_threshold=.06 if quick else .028
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.image_settings.file_format='PNG'
    scene.render.resolution_percentage=100
    scene.render.film_transparent=False
    scene.world=bpy.data.worlds.new('Gallery ambient')
    scene.world.color=(.155,.182,.213)
    parts=build_figure()
    studio=group('Studio | render only')
    paint('Sweep','52575b',.84)
    mesh('Sweep',[(-500,-500,-.0006),(500,-500,-.0006),(500,500,-.0006),(-500,500,-.0006)],[(0,1,2,3)],'Sweep',False)

    def light(title,pos,target,energy,radius,tint,aspect):
        data=bpy.data.lights.new(title,'AREA'); ob=bpy.data.objects.new(title,data); studio.objects.link(ob)
        ob.location=pos; ob.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
        data.energy=energy; data.shape='RECTANGLE'; data.size=radius; data.size_y=radius*aspect; data.color=tint
    light('Key | silk',(-2.5,-3.0,4.3),(0,0,1),383,2.15,(1,.884,.756),1.3)
    light('Fill | portrait',(2.4,-3.0,2.2),(0,0,1.2),123,2.1,(.85,.93,1),1.5)
    light('Rim | strip',(1.8,2.1,3.3),(0,0,1),304,1.6,(.81,.89,1),1.9)
    light('Catch | low',(1.75,-1.55,1.49),(0,0,1.45),15,1.1,(1,.906,.78),.55)
    light('Legs | strip',(-1.02,-1.09,.56),(0,0,.32),12.7,.335,(.93,.957,1),3.5)
    light('Rim | silver',(-2.3,1,2.1),(0,0,1),135,.72,(1,.935,.828),3)
    camdata=bpy.data.cameras.new('Gallery'); cam=bpy.data.objects.new('Gallery',camdata); studio.objects.link(cam); scene.camera=cam
    camdata.type='ORTHO';camdata.clip_start=.05;camdata.clip_end=200
    bpy.context.view_layer.update()


    set_view('hero')
    for ob in studio.objects: ob.hide_set(True)
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type=='VIEW_3D':
            sp=area.spaces.active; sp.overlay.show_overlays=False
            sp.shading.type='SOLID'; sp.shading.color_type='MATERIAL'; sp.shading.light='STUDIO'
            sp.shading.show_cavity=True; sp.shading.cavity_type='BOTH'; sp.shading.curvature_ridge_factor=1.15
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_location=(.035,-.13,1.30)
            sp.region_3d.view_perspective='ORTHO';sp.region_3d.view_distance=3.73
    return parts

views={
 'hero':(14,8,1400,1880,None,None),
 'front':(-9,3,1310,1890,None,None),
 'profile':(78,6,1320,1720,None,None),
 'back':(153,12,1430,1790,None,None),
 'table':(23,49,1550,1610,None,None),
 'detail':(24,6,1920,1280,(.165,-.122,1.314),1.44),
 'face':(43,1,1370,1230,(-.025,-.091,1.496),.596),
 'grip':(11,5,1440,930,(.691,-.26,1.454),.388),
 'top':(-28,72,1400,1200,(0,0,1.2),2.1),
 'side':(-66,4,1410,1410,(-.024,-.03,1.248),1.425),
 'figure':(27,7,1560,1790,(.04,-.073,.919),2.036),
 'greaves':(8,9,1820,1250,(.007,-.005,.325),.963),
 'shin':(38,8,1080,1390,(.292,-.022,.298),.532),
 'bindings':(135,10,1330,1140,(.028,.012,.304),.893),
 'trousers':(8,7,1600,1290,(.005,-.006,.563),1.028),
 'trousers-side':(78,6,1300,1290,(.005,-.006,.563),.89),
 'trousers-back':(153,9,1600,1290,(.005,-.006,.563),1.028),
 'head-front':(73,2,1350,1440,(-.015,-.055,1.493),.465),
 'head-side':(-17,3,1350,1440,(-.015,-.055,1.493),.465),
 'head-back':(-107,6,1350,1440,(-.015,-.055,1.493),.465),
 'neck-side':(139,4,1536,1215,(-.006,-.066,1.44),.424),
 'neck-back':(-122,16,1536,1215,(-.006,-.066,1.44),.39),
}
def set_view(key):
    az,alt,w,h,target,scale=views[key]; az,alt=map(radians,(az,alt))
    forward=V((sin(az)*cos(alt),-cos(az)*cos(alt),sin(alt)))
    right=V((cos(az),sin(az),0)); up=forward.cross(right)
    if target is None:
        real=[obj.data.vertices for c in parts for obj in c.all_objects]
        xx=[right.dot(p.co) for vs in real for p in vs]; yy=[up.dot(p.co) for vs in real for p in vs]
        target=right*((max(xx)+min(xx))*.5)+up*((max(yy)+min(yy))*.5)
        scale=1.129*max((max(xx)-min(xx))/w,(max(yy)-min(yy))/h)*max(w,h)
    cam.location=V(target)+forward*7
    cam.rotation_euler=(-forward).to_track_quat('-Z','Y').to_euler()
    camdata.ortho_scale=scale
    scene.render.resolution_x=int(w*(.48 if quick else 1));scene.render.resolution_y=int(h*(.48 if quick else 1))
    scene.render.filepath=str(out)+'/'+key+'.png'
    bpy.context.view_layer.update()
