"""Run in an isolated Blender background process. See README.md for commands."""
import sys, os
from pathlib import Path
import bpy
if not bpy.app.background: raise RuntimeError('Use a fresh --background process for this build.')
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
sys.path.insert(1,str(HERE.parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
import kit, body, portrait, legs, hands, equipment, weapons, pose, kote
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
quick='draft' in opts
scratch=ROOT/'build/ashigaru'
scratch.mkdir(parents=True,exist_ok=True)
out=scratch if quick else HERE/'renders'
out.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.name='Sand • Yari Ashigaru'
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.cycles.samples=5 if quick else 24
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=2
scene.cycles.adaptive_threshold=.065 if quick else .032
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.image_settings.file_format='PNG'
scene.render.resolution_percentage=100
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('Softbox ambient')
scene.world.color=(.188,.207,.228)
try:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'; prefs.refresh_devices()
    if any(d.type=='OPTIX' for d in prefs.devices):
        for dev in prefs.devices: dev.use=dev.type=='OPTIX'
        scene.cycles.device='GPU'
except (TypeError,KeyError):pass

def group(title,parent=scene.collection):
    c=bpy.data.collections.new(title)
    parent.children.link(c)
    kit.collection=c
    return c

person=group('Ashigaru')
group('01 · Hakama & waraji',person); legs.build(); pose.legs_fit(objects)
start=len(objects)
group('02 · Dō & obi',person); body.body(); equipment.socket()
pose.transform(objects[start:],(.938,.942,.952),(0,-.007,.085))
start=len(objects)
group('03 · Kusazuri',person); body.skirt()
pose.transform(objects[start:],(.95,.955,.956),(0,-.004,.081))
import trousers
trousers.fit_under_armour()
if 'settle' not in opts:
    trousers.settle_from_cache()
    from fitted_hakama import tailor
    tailor('yari')
group('04 · Kosode & kote',person); kote.build()
group('05 · Grip',person); hands.build()
group('06 · Portrait',person)
j=len(objects); portrait.build()
group('07 · Jingasa',person); equipment.jingasa()
head=Matrix.Translation((.012,-.158,1.378)) @ Matrix.Rotation(radians(23),4,'Z') @ Matrix.Rotation(radians(1),4,'X') @ Matrix.Diagonal((.86,.891,.905,1))
for ob in objects[j:]: ob.data.transform(head)
start=len(objects)
group('08 · Uchigatana',person); weapons.sword()
pose.transform(objects[start:],(.952,.948,.973),(0,-.006,.068))
yari=group('Yari'); weapons.yari()
start=len(objects)
flag=group('Sashimono'); equipment.banner()
pose.transform(objects[start:],(.86,.85,.895),(.007,.006,.139))
start=len(objects)
base=group('Plinth'); equipment.plinth()
pose.transform(objects[start:],(1.047,1.047,1),(0,0,0))
parts=[person,yari,flag,base]
import finish
finish.lacquering()
finish.surface_finish()

studio=group('Studio | render only')
paint('Sweep','666a6c',.84)
mesh('Sweep',[(-500,-500,-.0006),(500,-500,-.0006),(500,500,-.0006),(-500,500,-.0006)],[(0,1,2,3)],'Sweep',False)

def light(title,pos,target,energy,radius,tint,aspect):
    data=bpy.data.lights.new(title,'AREA'); ob=bpy.data.objects.new(title,data); studio.objects.link(ob)
    ob.location=pos; ob.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    data.energy=energy; data.shape='RECTANGLE'; data.size=radius; data.size_y=radius*aspect; data.color=tint
light('Key | silk',(-2.5,-3.0,4.3),(0,0,1),420,2.4,(1,.884,.756),1.3)
light('Fill | portrait',(2.4,-3.0,2.2),(0,0,1.2),117,2.1,(.85,.93,1),1.5)
light('Rim | strip',(1.8,2.1,3.3),(0,0,1),345,1.6,(.81,.89,1),1.9)
light('Catch | low',(.35,-2,.95),(0,0,1.45),15,1.1,(1,.906,.78),.55)
light('Rim | silver',(-2.3,1,2.1),(0,0,1),135,.72,(1,.935,.828),3)
camdata=bpy.data.cameras.new('Gallery'); cam=bpy.data.objects.new('Gallery',camdata); studio.objects.link(cam); scene.camera=cam
camdata.type='ORTHO';camdata.clip_start=.05;camdata.clip_end=200
bpy.context.view_layer.update()

views={
 'hero':(-13,9,1700,1600,None,None),
 'front':(14,6,1320,1650,None,None),
 'profile':(-61,7,2000,1240,None,None),
 'back':(136,14,1720,1490,None,None),
 'table':(-12,49.64,1610,1540,None,None),
 'figure':(-12,8,1320,1650,(0,-.075,.85),1.91),
 'detail':(-1,5,1600,1440,(0,-.134,1.247),1.033),
 'flank':(-101,6,1190,1380,(0,0,.84),1.91),
 'arm':(-57,14,1640,1080,(-.074,-.19,1.147),1.02),
 'face':(9,2,1000,1000,(.015,-.151,1.45),.52),
 'side':(83,5,970,1110,(0,-.115,.877),1.96),
 'hands':(-28,22,1200,810,(-.115,-.31,1.083),.965),
 'left':(-46,43,1560,1180,pose.FRONT.lerp(pose.WL,.285),.222),
 'right':(-48,16,1560,1180,pose.REAR.lerp(pose.WR,.34),.232),
 'thumb':(69,37,1560,1180,pose.FRONT.lerp(pose.WL,.32),.222),
 'knuckles':(-33,-19,1560,1180,pose.REAR.lerp(pose.WR,.23),.209),
 'elbow':(-105,16,1600,1180,pose.ER.lerp(pose.SR,.214),.389),
 'sleeve':(82,0,1720,1250,pose.SL.lerp(pose.FRONT,.526)+V((.019,0,-.021)),.681),
 'trailing':(-70,12,1720,1330,pose.SR.lerp(pose.REAR,.512)+V((-.009,.023,.005)),.654),
 'trousers':(9,7,1600,1440,(0,-.045,.614),.918),
 'trouser-side':(-75,7,1440,1440,(-.040,-.045,.603),.844),
 'trouser-back':(165,8,1600,1440,(-.02,-.04,.614),.918),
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
    cam.location=V(target)+forward*(1.22 if scale<.77 else 7)
    cam.rotation_euler=(-forward).to_track_quat('-Z','Y').to_euler()
    camdata.ortho_scale=scale
    if not quick:
        scene.cycles.samples=44 if scale<.8 else 24
        scene.cycles.adaptive_threshold=.021 if scale<.8 else .032
    scene.render.resolution_x=int(w*(.57 if quick else 1));scene.render.resolution_y=int(h*(.57 if quick else 1))
    scene.render.filepath=str(out/(key+'.png'))
    bpy.context.view_layer.update()

if not quick:
    # Store two snap-to-grip cameras for editing the hands in the same view.
    for key,name in [('left','Grip | Left • lead'),('right','Grip | Right • rear'),
                     ('trousers','Hakama | front'),('trouser-side','Hakama | side'),
                     ('trouser-back','Hakama | back')]:
        set_view(key);data=camdata.copy();data.name=name
        ob=bpy.data.objects.new(name,data);studio.objects.link(ob)
        ob.matrix_world=cam.matrix_world.copy()
set_view('hero')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active; sp.overlay.show_overlays=False
            sp.shading.type='SOLID'; sp.shading.color_type='MATERIAL'; sp.shading.light='STUDIO'
            sp.shading.show_cavity=True; sp.shading.cavity_type='BOTH';sp.shading.curvature_ridge_factor=1.25
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_location=(0,-.08,1.08)
            sp.region_3d.view_perspective='ORTHO';sp.region_3d.view_distance=3.35
for ob in studio.objects: ob.hide_set(True)
if not quick:
    bpy.context.preferences.filepaths.save_version=0
    scene.render.filepath='//renders/hero.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'ashigaru.blend'),compress=True)
if 'export' in opts:
    from package import export
    deploy=scratch if quick else ROOT/'public/assets/models/markers'
    export(parts,deploy/'ashigaru.glb')
for key in opts:
    if key in views:
        set_view(key); bpy.ops.render.render(write_still=True)
if 'export' in opts:
    export(parts,deploy/'ashigaru-map.glb',lite=True)
