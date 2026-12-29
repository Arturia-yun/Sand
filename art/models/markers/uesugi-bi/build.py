"""Build in a dedicated background Blender process. See README.md."""
import sys
from pathlib import Path
import bpy
if not bpy.app.background:raise RuntimeError('Use an isolated --background process')
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'ashigaru')]
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
quick='draft' in opts
scratch=here.parents[3]/'build'/'uesugi-bi';scratch.mkdir(parents=True,exist_ok=True)
if 'reuse' in opts:
    bpy.ops.wm.open_mainfile(filepath=str((scratch if quick else here)/'uesugi-bi.blend'))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
from workshop import *
import studio, harness, standard, grip, kabuto
scene=bpy.context.scene
studio.configure(scene,quick)
if 'reuse' not in opts:
    scene.name='Sand • 上杉家「毘」'
    scene.unit_settings.system='METRIC';scene['march axis']='-Y'
    scene['subject']='An interpretation of a single Uesugi banner bearer, on foot'
    scene['flag reference']='National Museum of Japanese History 10647084'
    palette()
    base=group('01 | Plinth',scene.collection);standard.base()
    flag=group('02 | Standard',scene.collection);standard.build_panel()
    print('Flag complete',flush=True)
    ret=group('03 | Bearer',scene.collection)
    parent=bpy.data.objects.new('Bearer | step',None);ret.objects.link(parent)
    parent.matrix_world=PLACE;parent.empty_display_size=.1
    start=len(objects)
    group('A | Stride and greaves',ret);harness.stride()
    group('B | Cuirass',ret);harness.torso()
    group('C | Tassets',ret);harness.tassets()
    group('D | Katana',ret);harness.sidearm()
    group('E | Portrait',ret);frame=kabuto.head()
    group('F | Kabuto',ret);kabuto.helmet(frame)
    group('G | Kote and grip',ret);grip.build_arms()
    for ob in objects[start:]:ob.parent=parent
    print('Built',len(objects),'objects',flush=True)
    bg=group('04 | Studio',scene.collection)
    studio.look(scene,bg);studio.save_view(scene)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str((scratch if quick else HERE)/'uesugi-bi.blend'),compress=not quick)
studio.render(scene,opts,scratch)
if 'export' in opts:
    from pack import export
    export(scene,scratch if quick else ROOT/'public/assets/models/markers')

