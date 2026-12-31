"""Small virtual gallery. The studio is a separate collection, never exported to glTF."""
import bpy
from mathutils import Vector as V
from math import radians,cos,sin

# yaw, elevation, width, height, aim Z, long field of view in metres
SHOTS={
 'hero': (10,9,1536,2760,2.114,4.88),
 'gourd':(20,5,1610,2260,3.495,1.975),
 'standard':(-19,6,1540,2330,3.181,2.716),
 'hem': (23,13,1980,1660,2.397,1.340),
 'mount':(-27,22,2160,1490,2.836,1.102),
 'plinth':(8,24,2140,1400,.158,1.667),
 'inlay': (0,45,1640,1230,.130,.918),
 'reverse':(197,15,1450,2480,2.099,4.89),
 'front':(0,2.7,1500,2640,2.142,4.87),
 'under':(27,-15,1760,2120,2.748,1.76),
 'high': (32,47,1420,2440,1.957,4.028),
}

def configure(s,draft):
    s.render.engine='CYCLES';s.render.resolution_percentage=100
    s.cycles.samples=10 if draft else 64
    s.cycles.adaptive_threshold=.065 if draft else .010
    s.cycles.max_bounces=6;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=4
    s.cycles.use_denoising=True;s.cycles.sample_clamp_indirect=7.5
    s.render.film_transparent=False;s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
    s.render.use_persistent_data=True
    s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None'
    s.view_settings.exposure=-.52
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        if any(d.type=='OPTIX' for d in prefs.devices):
            for d in prefs.devices:d.use=(d.type=='OPTIX')
            s.cycles.device='GPU'
    except (TypeError,KeyError):pass

def lights(s,col):
    world=bpy.data.worlds.new('Cool skylight');s.world=world
    world.color=(.134,.150,.176)
    def rectangle(title,center,aim,power,w,h,kelvin):
        lamp=bpy.data.lights.new(title,'AREA');lamp.energy=power
        lamp.color=kelvin;lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h
        o=bpy.data.objects.new(title,lamp);col.objects.link(o);o.location=center
        o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler()
    rectangle('Key | high left',(-2.82,-3.95,6.44),(0,0,3.45),536,2.42,3.16,(1,.968,.901))
    rectangle('Rim | blue right',(3.24,1.62,4.57),(0,0,3.5),512,1.28,3.95,(.83,.918,1))
    rectangle('Silk | softbox',(3.18,-2.9,3.91),(0,0,3.1),106,1.46,4.45,(1,.938,.845))
    rectangle('Knife | pearl edge',(-2.7,.9,2.9),(0,0,2.3),315,.56,4.39,(.872,.937,1))
    rectangle('Bounce | paper',(-.96,-4.39,2.08),(0,0,2.75),54,3.55,1.14,(1,.97,.906))
    rectangle('Accent | lacquer',(1.9,-1.66,.78),(0,0,.523),57,.72,2.08,(1,.826,.63))
    rectangle('Sky | overhead',(-.352,.525,6.66),(0,0,3.8),175,2.64,1.16,(1,.975,.946))
    # Camera rays see the paper sweep. Metallic surfaces see a brighter studio
    # floor, keeping the lower belly gold even against the dark background.
    me=bpy.data.meshes.new('Photographic sweep')
    me.from_pydata([(-350,-350,-.00015),(350,-350,-.00015),(350,350,-.00015),(-350,350,-.00015)],[],[(0,1,2,3)])
    ob=bpy.data.objects.new('Studio | sweep',me);col.objects.link(ob)
    mat=bpy.data.materials.new('Blue charcoal paper');mat.use_nodes=True;me.materials.append(mat)
    nt=mat.node_tree;nt.nodes.clear();link=nt.links.new
    def add(ty,x,y):
        a=nt.nodes.new('ShaderNode'+ty);a.location=(x,y);return a
    cam=add('TexCoord',-1280,210);dist=add('VectorMath',-1050,210);dist.operation='DISTANCE'
    dist.inputs[1].default_value=(.44,.62,0);link(cam.outputs['Window'],dist.inputs[0])
    fade=add('ValToRGB',-813,222);link(dist.outputs['Value'],fade.inputs[0]);ramp=fade.color_ramp
    ramp.elements[0].position=.065;ramp.elements[0].color=(.048,.064,.078,1)
    ramp.elements[1].position=.784;ramp.elements[1].color=(.004,.007,.011,1)
    ramp.interpolation='EASE'
    light=add('Emission',-530,200);link(fade.outputs['Color'],light.inputs[0]);light.inputs[1].default_value=1
    # Limit direct illumination on the photographic sweep to the contact area.
    # Far from the marker the background remains even in a low-angle view.
    surface=add('NewGeometry',-1280,-224);radius=add('VectorMath',-988,-214)
    radius.operation='LENGTH';link(surface.outputs['Position'],radius.inputs[0])
    local=add('MapRange',-783,-142);local.interpolation_type='SMOOTHERSTEP'
    local.inputs[1].default_value=1.01;local.inputs[2].default_value=2.43
    local.inputs[3].default_value=1;local.inputs[4].default_value=0
    link(radius.outputs['Value'],local.inputs[0])
    color=add('VectorMath',-583,-161);color.operation='SCALE';color.inputs[0].default_value=(.020,.024,.028)
    link(local.outputs[0],color.inputs['Scale'])
    paper=add('BsdfDiffuse',-343,16);link(color.outputs[0],paper.inputs[0])
    both=add('AddShader',-201,186);link(light.outputs[0],both.inputs[0]);link(paper.outputs[0],both.inputs[1])
    path=add('LightPath',-450,-271);bounce=add('BsdfDiffuse',-136,-110)
    bounce.inputs[0].default_value=(.263,.25,.224,1)
    mix=add('MixShader',93,64);link(path.outputs['Is Camera Ray'],mix.inputs[0])
    link(bounce.outputs[0],mix.inputs[1]);link(both.outputs[0],mix.inputs[2])
    back=add('NewGeometry',36,-247);alpha=add('MixShader',382,76)
    thru=add('BsdfTransparent',152,-55)
    link(back.outputs['Backfacing'],alpha.inputs[0]);link(mix.outputs[0],alpha.inputs[1]);link(thru.outputs[0],alpha.inputs[2])
    out=add('OutputMaterial',611,74);link(alpha.outputs[0],out.inputs[0])
    # The reverse view from below uses the same gradient on a camera-only ceiling.
    topmesh=bpy.data.meshes.new('Overhead sweep');topmesh.from_pydata([(-180,-180,14),(-180,180,14),(180,180,14),(180,-180,14)],[],[(0,1,2,3)])
    top=bpy.data.objects.new('Studio | overhead sweep',topmesh);col.objects.link(top);topmesh.materials.append(mat)
    top.visible_shadow=top.visible_glossy=top.visible_diffuse=top.visible_transmission=top.visible_volume_scatter=False

def build(s,col):
    lights(s,col)
    for title,(yaw,elev,w,h,z,field) in SHOTS.items():
        cam=bpy.data.cameras.new(title);cam.type='ORTHO';cam.ortho_scale=field;cam.clip_start=.01;cam.clip_end=260
        obj=bpy.data.objects.new('View | '+title,cam);col.objects.link(obj);obj['pixels']=[w,h]
        a=radians(yaw);b=radians(elev);d=V((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
        obj.location=V((0,-.274 if title=='inlay' else 0,z))+d*12
        obj.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        if title=='hero':s.camera=obj
    for o in col.objects:o.hide_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active;v.overlay.show_overlays=False
            v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
            v.shading.studio_light='paint.sl';v.shading.show_cavity=True;v.shading.cavity_type='BOTH'
            v.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
            v.region_3d.view_location=(0,0,2.125);v.region_3d.view_distance=6.52
            v.region_3d.view_perspective='ORTHO'
    s.render.resolution_x,s.render.resolution_y=SHOTS['hero'][2:4];s.render.filepath='//renders/hero.png'

def render(s,args,out,draft):
    out.mkdir(parents=True,exist_ok=True)
    for key in args:
        if key not in SHOTS:continue
        w,h=SHOTS[key][2:4];f=.395 if draft else 1
        s.camera=bpy.data.objects['View | '+key]
        s.render.resolution_x=int(w*f);s.render.resolution_y=int(h*f)
        s.render.filepath=str(out/(key+'.png'))
        print('Rendering',key,flush=True);bpy.ops.render.render(write_still=True)
