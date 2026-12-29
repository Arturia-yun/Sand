"""Rebuild from the repository in a new background Blender process."""
import sys
from pathlib import Path
import bpy
if not bpy.app.background:raise RuntimeError('Use a fresh --background process.')
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
bpy.ops.wm.read_factory_settings(use_empty=True)
import scene
sc=bpy.context.scene
sc.name='Sand · Yumi Ashigaru'
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
quick='draft' in opts
scratch=ROOT/'build/yumi-ashigaru'
out=scratch if quick else HERE/'renders'
out.mkdir(parents=True,exist_ok=True)
parts=scene.setup(sc,quick,out)
try:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX';pref.refresh_devices()
    if any(d.type=='OPTIX' for d in pref.devices):
        for d in pref.devices:d.use=d.type=='OPTIX'
        sc.cycles.device='GPU'
except (TypeError,KeyError):pass
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.overlay.show_overlays=False
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
            sp.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion();sp.region_3d.view_location=(.035,-.13,1.30)
            sp.region_3d.view_perspective='ORTHO';sp.region_3d.view_distance=3.73
if not quick:
    bpy.context.preferences.filepaths.save_version=0
    sc.render.filepath='//renders/hero.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'yumi-ashigaru.blend'),compress=True)
if 'export' in opts:
    from pack_yumi import export
    dest=ROOT/'public/assets/models/markers'
    export(parts,dest/'yumi-ashigaru.glb')
for key in opts:
    if key in scene.views:
        scene.set_view(key); bpy.ops.render.render(write_still=True)
if 'export' in opts:
    export(parts,dest/'yumi-ashigaru-map.glb',lite=True)
