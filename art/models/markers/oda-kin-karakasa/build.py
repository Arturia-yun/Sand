"""Build or photograph Oda's mounted gold parasol. Use isolated Blender 4.5."""
import sys
from pathlib import Path
import bpy

if not bpy.app.background:
    raise RuntimeError('This generator only runs in an isolated Blender background process.')
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from craft import HERE, WORK, DEST, M, collection, palette
import canopy, pole, plinth, studio

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft = 'draft' in args
out = WORK if draft else HERE
out.mkdir(exist_ok=True,parents=True)
master = out/(HERE.name+'.blend')


def assemble(far):
    base = collection('01 | 棋座 · Plinth')
    staff = collection('02 | 馬印 · Standard')
    plinth.create_plinth(base,M,far)
    canopy.build(staff,far)
    pole.build(staff,far)
    bpy.context.view_layer.update()
    groups = {'Plinth':list(base.all_objects),'Standard':list(staff.all_objects)}
    for key, objs in groups.items():
        print(key,len(objs),'objects',sum(len(o.data.loop_triangles) for o in objs),'triangles',flush=True)
    return groups


def create(far=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'Sand · 织田信长 · 金唐伞马印'
    scene.unit_settings.system = 'METRIC'
    scene['subject'] = '織田信長 · 金の唐傘'
    scene['reference'] = '御馬印 巻四 · 信長公 一 / 国立国会図書館 1288217 / 6'
    scene['front'] = '−Y'
    scene['height'] = '4.33 m including plinth, project scale'
    palette()
    groups = assemble(far)
    studio.setup(scene,draft)
    return scene,groups


if 'reuse' in args:
    bpy.ops.wm.open_mainfile(filepath=str(master))
    s = bpy.context.scene
    studio.settings(s,draft)
    groups = {name:list(next(c for c in s.collection.children if c.name.endswith(name)).all_objects)
              for name in ('Plinth','Standard')}
else:
    s,groups = create()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=not draft)
if 'export' in args:
    from glb import export
    export(groups,False,WORK if draft else DEST)
if any(key in studio.SHOTS for key in args):
    studio.render(s,args,WORK if draft else HERE/'renders',draft)
if 'export' in args or 'proxy' in args:
    s,groups = create(True)
    if 'export' in args:
        export(groups,True,WORK if draft else DEST)
    if 'proxy' in args:
        studio.render(s,['hero','rim','inside','base'],WORK/'proxy',True)
