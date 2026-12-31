"""Rebuild, render and package Toyotomi Hideyoshi's golden gourd field standard."""
import bpy
import sys
from pathlib import Path
if not bpy.app.background:raise RuntimeError('Use a separate background instance of Blender.')
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import HERE,ROOT,WORK,TEX,DEST,group,palette
import stand,standard,studio

ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
DRAFT='draft' in ARGS

def fresh(far):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.name='丰臣秀吉 · 金瓢箪马印';sc.unit_settings.system='METRIC'
    sc['reference']='御馬印 巻四 | 豊臣秀吉公 | 金の逆さ瓢箪に金の切裂'
    sc['design']='Model dimensions and ribbon count are artistic choices. XY ground, front -Y.'
    palette()
    group('01 | Plinth');stand.base(far)
    group('02 | Staff');stand.staff(far)
    group('03 | Gourd');standard.hyotan(far)
    group('04 | Ribbons');standard.suspension(far);standard.streamers(far)
    bpy.context.view_layer.update()
    print('Map' if far else 'Master',len(sc.objects),'parts',flush=True)
    return sc

if __name__=='__main__':
    folder=WORK if DRAFT else HERE;folder.mkdir(parents=True,exist_ok=True)
    dest=WORK if DRAFT else DEST;dest.mkdir(parents=True,exist_ok=True)
    blend=folder/(HERE.name+'.blend')
    if 'reuse' in ARGS:
        bpy.ops.wm.open_mainfile(filepath=str(blend));scene=bpy.context.scene
    else:
        scene=fresh(False);studio.build(scene,group('05 | Studio'))
        studio.configure(scene,DRAFT);bpy.context.view_layer.update()
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=not DRAFT)
    studio.configure(scene,DRAFT)
    studio.render(scene,ARGS,WORK if DRAFT else HERE/'renders',DRAFT)
    if 'export' in ARGS:
        import pack
        pack.export(scene,dest,False)
        pack.export(fresh(True),dest,True)
