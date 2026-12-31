"""Portable light tent for the lacquer and gilding. No scenery in the exported GLB."""
from math import radians, sin, cos
from mathutils import Vector as V
import bpy
from shots import SHOTS

def setup(sc,quick):
    sc.render.engine='CYCLES';sc.cycles.samples=7 if quick else 48
    sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=3
    sc.cycles.adaptive_threshold=.053 if quick else .015
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.color_depth='8'
    sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.look='None'
    sc.view_settings.exposure=-1.00
    sc.render.use_persistent_data=True
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        if any(d.type=='OPTIX' for d in prefs.devices):
            for d in prefs.devices:d.use=d.type=='OPTIX'
            sc.cycles.device='GPU'
    except (TypeError,KeyError):pass

def build(sc,col):
    sc.world=bpy.data.worlds.new('Reflected skylight');sc.world.color=(.12,.128,.145)
    def light(name,where,aim,watts,w,h,tint):
        data=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,data);col.objects.link(ob)
        ob.location=where;ob.rotation_euler=(V(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
        data.energy=watts;data.shape='RECTANGLE';data.size=w;data.size_y=h;data.color=tint
        return ob
    light('01 | Key',(-1.865,-3.6,5.98),(.94,0,3.44),615,2.53,3.32,(1,.983,.93))
    light('02 | Cool edge',(3.12,1.33,4.76),(.9,0,3.11),405,1.24,3.1,(.825,.912,1))
    light('03 | Silk bounce',(3.31,-3.53,3.43),(1.45,0,3.7),86,1.16,3.8,(1,.95,.84))
    light('04 | Long strip',(-2.36,1.01,2.23),(.065,0,2.37),295,.91,4.6,(.93,.962,1))
    light('05 | Soft box',(-.844,-4.923,2.56),(1.3,0,3.1),41,3.22,1.64,(1,.99,.949))
    light('06 | Lower strip',(1.38,-1.4,.73),(0,0,.93),56,.58,2.7,(1,.84,.64))
    light('07 | Top',(1.4,-.12,6.75),(.86,0,3.44),172,2.18,1.2,(1,.96,.875))
    # Restrict the strip lights to the base to preserve the existing fan lighting.
    for lamp in (light('08 | Slate',(-1.17,1.72,1.02),(0,0,.05),33,1.08,2.08,(1,.954,.882)),
                 light('09 | Badge',(.40,-2.20,.21),(0,0,.05),7,.75,.42,(1,.946,.83))):
        lamp.light_linking.receiver_collection=bpy.data.collections['05 | Plinth']
    for name,(yaw,alt,w,h,aim,scale) in SHOTS.items():
        d=bpy.data.cameras.new(name);cam=bpy.data.objects.new('View | '+name,d);col.objects.link(cam)
        place(cam,yaw,alt,aim,scale);d.clip_start=.01;d.clip_end=100
        cam['pixels']=[w,h]
        if name=='hero':sc.camera=cam
    for ob in col.objects:ob.hide_set(True)
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type!='VIEW_3D':continue
            space=a.spaces.active;space.overlay.show_overlays=False
            space.shading.type='SOLID';space.shading.color_type='MATERIAL';space.shading.light='STUDIO'
            space.shading.studio_light='paint.sl';space.shading.show_cavity=True;space.shading.cavity_type='BOTH'
            space.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
            space.region_3d.view_location=SHOTS['hero'][4];space.region_3d.view_distance=6.5
            space.region_3d.view_perspective='ORTHO'
    sc.render.resolution_x,sc.render.resolution_y=SHOTS['hero'][2:4]
    sc.render.filepath='//renders/hero.png'

def place(cam,yaw,alt,aim,scale):
    y,a=radians(yaw),radians(alt)
    direction=V((sin(y)*cos(a),-cos(y)*cos(a),sin(a)))
    cam.location=V(aim)+direction*9;cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=scale

def render(sc,opts,out,quick):
    for key in opts:
        if key not in SHOTS:continue
        y,a,w,h,aim,scale=SHOTS[key]
        sc.camera=bpy.data.objects['View | '+key];place(sc.camera,y,a,aim,scale)
        factor=.465 if quick else 1
        sc.render.resolution_x=int(w*factor);sc.render.resolution_y=int(h*factor)
        sc.render.filepath=str(out/(key+'.png'))
        print('Rendering',key,flush=True)
        bpy.ops.render.render(write_still=True)
