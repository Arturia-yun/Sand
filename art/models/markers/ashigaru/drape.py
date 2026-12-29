"""Recompute the static cloth bake in an isolated Blender background process."""
from pathlib import Path
import runpy,sys,hashlib
import bpy,numpy as np
from mathutils import Vector
source=Path(__file__).resolve().parent
sys.argv=[str(source/'build.py'),'--','draft','settle']
context=runpy.run_path(str(source/'build.py'))
import kit,pose,legs
from kit import V,cos,sin,tau,basis
scene=bpy.context.scene
scene.render.fps=30
kit.collection=bpy.data.collections.new('Drape collision | temporary')
scene.collection.children.link(kit.collection)
garments=[];saved={}
for tag,hip,knee,ankle in [('L',(.104,-.045,.802),(.182,-.308,.513),(.170,-.238,.155)),
                           ('R',(-.104,.045,.802),(-.255,.045,.460),(-.222,.253,.155))]:
    hip,knee,ankle=map(V,(hip,knee,ankle));axis=hip-knee
    u,v=basis(axis,(1,0,0))
    sections=[]
    for t,r in [(-.27,.047),(-.1,.058),(0,.061),(.2,.071),(.5,.079),(.8,.083),(1.05,.078),(1.2,.057)]:
        center=knee+axis*t
        sections.append([center+r*(u*cos(tau*i/32)+v*sin(tau*i/32)) for i in range(32)])
    collider=legs.loft(tag+' | body collision',sections,'cloth')
    pose.legs_fit([collider]);collider.modifiers.new('Body','COLLISION')
    collider.collision.thickness_outer=.0015;collider.collision.thickness_inner=.0015
    collider.collision.cloth_friction=5
    collider.hide_render=True
    ob=bpy.data.objects[tag+' | gathered work trousers']
    xyz=np.array([p.co[:] for p in ob.data.vertices],dtype=np.float32)
    saved[tag+'_initial']=hashlib.sha256(xyz.tobytes()).hexdigest()
    pin=ob.vertex_groups.new(name='Seams and tucked hem')
    cuff=.055+(knee.z-.055-.062)*1.052
    for i,p in enumerate(ob.data.vertices):
        top=max(0,min(1,(p.co.z-.710)/.075))
        low=max(0,min(1,(cuff+.014-p.co.z)/.019))
        w=max(top,low)
        if w:pin.add([i],w,'REPLACE')
    for mod in ob.modifiers:mod.show_viewport=False;mod.show_render=False
    cloth=ob.modifiers.new('Gravity drape','CLOTH')
    settings=cloth.settings
    settings.quality=8;settings.mass=.14;settings.air_damping=1.5
    settings.tension_stiffness=22;settings.compression_stiffness=15
    settings.shear_stiffness=8;settings.bending_stiffness=.14
    settings.tension_damping=10;settings.compression_damping=10
    settings.shear_damping=10;settings.bending_damping=1
    settings.vertex_group_mass=pin.name
    settings.pin_stiffness=1
    collision=cloth.collision_settings
    collision.use_collision=True;collision.distance_min=.0012
    collision.collision_quality=4;collision.use_self_collision=True
    collision.self_distance_min=.0015;collision.self_friction=4
    cloth.point_cache.frame_start=1;cloth.point_cache.frame_end=46
    garments.append((tag,ob,cloth))
for frame in range(1,47):
    scene.frame_set(frame);graph=bpy.context.evaluated_depsgraph_get()
    for tag,ob,cloth in garments:_=len(ob.evaluated_get(graph).data.vertices)
    if frame%5==0:print('Settled frame',frame,flush=True)
for tag,ob,cloth in garments:
    data=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    saved[tag]=np.array([p.co[:] for p in data.vertices],dtype=np.float32)
    print(tag,'displacement',np.linalg.norm(saved[tag]-np.array([p.co[:] for p in ob.data.vertices]),axis=1).max(),flush=True)
np.savez_compressed(source/'trouser-drape.npz',**saved)
print('Saved trouser-drape.npz',flush=True)
