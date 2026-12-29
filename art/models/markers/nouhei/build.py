"""Run in an isolated Blender background process. See README.md for commands."""
import sys, os
from pathlib import Path
import bpy
if not bpy.app.background: raise RuntimeError('Use a fresh --background process for this build.')
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.dont_write_bytecode=True
sys.path[:0]=[str(HERE),str(HERE.parent/'ashigaru')]
bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
import kit, equipment, legwear, uniform, head, haraate, takeyari
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
quick='draft' in opts
proof='proof' in opts
scratch=ROOT/'build/nouhei'
scratch.mkdir(parents=True,exist_ok=True)
out=scratch if quick or proof else HERE/'renders'
out.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.name='Sand • 農兵 | Nouhei'
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.cycles.samples=6 if quick else 16 if proof else 44
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=2
scene.cycles.adaptive_threshold=.065 if quick else .035 if proof else .023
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

uniform.palette()
person=group('Nouhei')
group('01 · Kyahan & waraji',person);legwear.build()
group('02 · Kosode & obi',person);uniform.coat();uniform.sash()
group('03 · Haraate & kusazuri',person);haraate.cuirass()
group('04 · Rolled sleeves',person);uniform.arms()
group('05 · Grip',person);uniform.grasp()
group('06 · Portrait & hachigane',person)
j=len(objects);head.build()
shift=Matrix.Translation((.007,-.151,1.348)) @ Matrix.Rotation(radians(21),4,'Z') @ Matrix.Rotation(radians(-4),4,'X')
for ob in objects[j:]:ob.data.transform(shift)
for key,col in [('upperLip','894835'),('lowerLip','a45f49'),('earWell','8a4735')]: uniform.dye(key,col)
pike=group('Takeyari');takeyari.bamboo()
base=group('Plinth');equipment.plinth()
parts=[person,pike,base]
from patina import surface_finish
surface_finish()

studio=group('Studio | render only')
paint('Sweep','585b5c',.84)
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
 'hero':(-8,8,1820,1960,None,None),
 'front':(14,5,1520,1940,None,None),
 'profile':(-73,8,1800,1450,None,None),
 'back':(155,13,1800,1690,None,None),
 'table':(-14,41.5,1730,1510,None,None),
 'figure':(-12,8,1320,1650,(0,-.075,.85),1.91),
 'detail':(-3,9,1690,1540,(0,-.16,1.22),1.06),
 'face':(12,2,1000,1000,(.015,-.151,1.47),.46),
 'point':(17,9,1350,1030,(.473,-.84,1.595),1.42),
 'high':(63,42,1200,1030,(0,-.13,1.15),1.085),
 'side':(83,5,970,1110,(0,-.115,.877),1.96),
 'hands':(-28,22,1200,810,(-.115,-.31,1.083),.965),
 'folds':(-18,7,1720,1210,(-.01,-.120,.549),.815),
 'seat':(157,6,1560,1040,(-.012,-.108,.571),.84),
 'iron':(21,4,1440,830,(.036,-.230,1.533),.275),
 'weave':(-50,11,1472,1156,(-.264,-.045,1.153),.412),
 'plates':(-27,11,1620,1240,(-.048,-.148,1.073),.496),
 'stride':(58,6,1320,1240,(.165,-.234,.543),.53),
 'drape':(127,-12,1560,1240,(.018,-.070,.695),.66),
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
    cam.location=V(target)+forward*(2 if alt<0 else 7)
    cam.rotation_euler=(-forward).to_track_quat('-Z','Y').to_euler()
    camdata.ortho_scale=scale
    scene.render.resolution_x=int(w*(.52 if quick else 1));scene.render.resolution_y=int(h*(.52 if quick else 1))
    scene.render.filepath=str(out/(key+'.png'))
    bpy.context.view_layer.update()

set_view('hero')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active; sp.overlay.show_overlays=False
            sp.shading.type='SOLID'; sp.shading.color_type='MATERIAL'; sp.shading.light='STUDIO'
            sp.shading.show_cavity=True; sp.shading.cavity_type='BOTH';sp.shading.curvature_ridge_factor=1.25
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_location=(.104,-.1,1.015)
            sp.region_3d.view_perspective='ORTHO';sp.region_3d.view_distance=3.65
for ob in studio.objects: ob.hide_set(True)
if not quick and not proof and 'renderonly' not in opts:
    bpy.context.preferences.filepaths.save_version=0
    scene.render.filepath='//renders/hero.png'
    scene['series']='Sand | 戦国 · 约 1575'
    scene['model']='农兵 · 迎敌 | Nouhei'
    scene['sand_nouhei']=True
    scene['revision']='03 · lightweight kosode and work trousers with shallow tension folds'
    scene['source_note']='Interpretive miniature. See README.md for haraate, forehead plate and clothing references.'
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'nouhei.blend'),compress=True)
destination=scratch/'revision' if proof or quick else ROOT/'public/assets/models/markers'
if 'export' in opts:
    from packing import export
    export(parts,destination/'nouhei.glb')
for key in opts:
    if key in views:
        set_view(key); bpy.ops.render.render(write_still=True)
if 'export' in opts:
    export(parts,destination/'nouhei-map.glb',lite=True)
