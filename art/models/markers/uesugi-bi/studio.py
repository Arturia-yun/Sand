"""Local Cycles light tent and orthographic model studies."""
from workshop import *

SHOTS={
    # azimuth, elevation, output, optical centre and orthographic extent
    'hero':(24,8,1440,2180,(.035,.032,2.18),4.94),
    'figure':(17,6,1600,1880,(-.016,0,.916),2.002),
    'detail':(25,5,1850,1570,(-.062,-.144,1.315),1.083),
    'rear':(148,11,1620,1860,(0,.031,.9),2.09),
    'flag':(39,2,1340,1950,(.028,.321,3.136),2.84),
    'profile':(-61,7,1536,1950,(-.042,0,.895),2.06),
    'face':(16,3,1560,1390,(-.086,-.137,1.518),.524),
    'glove':(-22,0,1630,1380,(-.188,-.296,1.45),.384),
    'waist':(28,10,1610,1200,(.027,-.09,.883),.898),
    'table':(-2,49,1650,1730,(.035,.13,2.148),4.48),
    'front':(0,2,1300,2060,(.04,0,2.15),4.824),
    'left':(85,9,1470,1810,(-.06,0,.90),2.1),
    'feet':(-19,4,1510,960,(-.02,0,.432),1.26),
    'top':(26,68,1280,1280,(.048,.08,1.94),3.37),
    'mon':(0,0,1190,870,(0,-.70,.041),.144),
    'sword':(86,18,1900,970,(.272,.20,.89),1.07),
    'cuirass':(25,4,1650,1450,(-.028,-.14,1.17),.74),
}


def configure(scene,quick):
    scene.render.engine='CYCLES'
    scene.cycles.samples=7 if quick else 44
    scene.cycles.use_denoising=True; scene.cycles.max_bounces=6;scene.cycles.diffuse_bounces=3
    scene.cycles.adaptive_threshold=.055 if quick else .019
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.135
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.resolution_percentage=100
    scene.render.film_transparent=False
    scene.render.use_persistent_data=True
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        if any(d.type=='OPTIX' for d in prefs.devices):
            for dev in prefs.devices:dev.use=dev.type=='OPTIX'
            scene.cycles.device='GPU'
    except (TypeError,KeyError):pass


def look(scene,studio):
    scene.world=bpy.data.worlds.new('Snow light'); scene.world.color=(.168,.19,.219)
    mesh('Studio | sweep',[(-200,-200,-.00025),(200,-200,-.00025),(200,200,-.00025),(-200,200,-.00025)],[(0,1,2,3)],'Backdrop',False)
    def light(name,pos,aim,power,width,depth,rgb):
        data=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,data);studio.objects.link(ob)
        ob.location=pos;ob.rotation_euler=(V(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
        data.energy=power; data.shape='RECTANGLE';data.size=width;data.size_y=depth;data.color=rgb
    light('Key | silk',(-3.18,-3.9,4.7),(0,0,1.78),493,2.55,3.8,(1,.908,.783))
    light('Fill | cold', (3.13,-2.78,2.74),(0,0,1.41),216,1.94,3.45,(.792,.868,1))
    light('Right | edge strip',(1.95,1.48,3.71),(0,0,1.32),450,1.018,3.45,(.834,.917,1))
    light('Left | reflection',(-2.21,1.0,2.22),(0,0,1.17),182,.79,2.81,(1,.926,.798))
    light('Portrait | bounce',(.36,-2.33,1.07),(0,-.1,1.43),32,1.72,.98,(1,.85,.678))
    for key,(yaw,alt,w,h,target,scale) in SHOTS.items():
        yaw=radians(yaw);alt=radians(alt)
        d=V((sin(yaw)*cos(alt),-cos(yaw)*cos(alt),sin(alt)))
        data=bpy.data.cameras.new(key);ob=bpy.data.objects.new('View | '+key,data);studio.objects.link(ob)
        data.type='ORTHO';data.ortho_scale=scale;data.clip_start=.013;data.clip_end=220
        ob.location=V(target)+d*8;ob.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        ob['frame px']=(w,h)
        if key=='hero':scene.camera=ob
    for ob in studio.objects:ob.hide_set(True)


def save_view(scene):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.overlay.show_overlays=False
                sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.light='STUDIO'
                sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.shading.curvature_ridge_factor=1.16
                sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
                sp.region_3d.view_location=SHOTS['hero'][4];sp.region_3d.view_distance=5.8
                sp.region_3d.view_perspective='ORTHO'
    scene.render.resolution_x,scene.render.resolution_y=SHOTS['hero'][2:4]
    scene.render.filepath='//renders/hero.png'


def render(scene,opts,scratch):
    quick='draft' in opts
    out=scratch if quick else HERE/'renders';out.mkdir(parents=True,exist_ok=True)
    for key in opts:
        if key not in SHOTS:continue
        yaw,alt,w,h,p,scale=SHOTS[key]
        scene.camera=bpy.data.objects['View | '+key]
        scene.camera.data.ortho_scale=scale
        d=V((sin(radians(yaw))*cos(radians(alt)),-cos(radians(yaw))*cos(radians(alt)),sin(radians(alt))))
        scene.camera.location=V(p)+d*8;scene.camera.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        factor=.57 if quick else 1.
        if not quick:scene.cycles.samples=64 if scale<1.1 else 46
        scene.render.resolution_x=int(w*factor);scene.render.resolution_y=int(h*factor)
        scene.render.filepath=str(out/(key+'.png'))
        bpy.ops.render.render(write_still=True)

