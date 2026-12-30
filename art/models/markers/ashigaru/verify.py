"""Reopen the delivered master and both GLBs, and audit the sculpted grips.

Run in an isolated Blender background process from the project root.
The overlap checks apply within each component and between the hand and pole.
Overlapping hems and the ends of sewn attachments are intentional.
"""
import json
import math
import struct
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from pose import D, FRONT, LEAD, REAR, TRAIL

if not bpy.app.background:
    raise RuntimeError('Run this audit in a fresh Blender --background process.')

report = {'revision': 4, 'grips': {}, 'trousers': {}, 'models': {}}
bpy.ops.wm.open_mainfile(filepath=str(HERE / 'ashigaru.blend'))
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
arm_collections = [bpy.data.collections[key] for key in ('04 · Kosode & kote', '05 · Grip')]

for grip in (LEAD, TRAIL):
    meshes = [obj for col in arm_collections for obj in col.all_objects
              if obj.type == 'MESH' and obj.name.startswith(grip.name)]
    trees = {}
    nonmanifold = []
    intersections = []
    negative_volume = []
    for obj in meshes:
        data = obj.evaluated_get(graph).data
        assert all(math.isfinite(component) for vertex in data.vertices for component in vertex.co)
        bm = bmesh.new()
        bm.from_mesh(data)
        bm.faces.ensure_lookup_table()
        if any(not edge.is_manifold for edge in bm.edges):
            nonmanifold.append(obj.name)
        if bm.calc_volume(signed=True) <= 0:
            negative_volume.append(obj.name)
        tree = BVHTree.FromBMesh(bm)
        pairs = [(a, b) for a, b in tree.overlap(tree) if a < b
                 and not set(bm.faces[a].verts).intersection(bm.faces[b].verts)]
        if pairs:
            intersections.append((obj.name, len(pairs)))
        trees[obj.name] = tree
        bm.free()
    assert not nonmanifold, nonmanifold
    assert not negative_volume, negative_volume
    assert not intersections, intersections

    palm_name = grip.name + 'Palm | sculpted grip'
    palm = trees[palm_name]
    weapon_names = ['Kashi | chestnut'] + [obj.name for obj in bpy.data.objects if obj.name.startswith('Grain')]
    for weapon in weapon_names:
        pole = BVHTree.FromObject(bpy.data.objects[weapon], graph)
        assert not pole.overlap(palm), (palm_name, weapon)
    pole = BVHTree.FromObject(bpy.data.objects['Kashi | chestnut'], graph)
    for name, tree in trees.items():
        assert not pole.overlap(tree), name

    data = bpy.data.objects[palm_name].evaluated_get(graph).data
    points = [grip.local(vertex.co - grip.origin) * 1000 for vertex in data.vertices]
    clearance = min(math.hypot(p.y, p.z) - 18.5 for p in points)
    assert 0 < clearance < 0.3, clearance
    # Every fingertip has a supported contact pad close to the cylindrical shaft.
    for lo, hi in [(-42, -23), (-22, -3), (-3, 19), (19, 39)]:
        pad = min(math.hypot(p.y, p.z) - 18.5 for p in points
                  if lo < p.x < hi and p.y > -14 and p.z < 2)
        assert 0 < pad < 0.65, (grip.name, lo, pad)
    assert len([obj for obj in meshes if '| nail' in obj.name]) == 5
    report['grips'][grip.name[0]] = {
        'components': len(meshes), 'skin_vertices': len(data.vertices),
        'self_intersections': 0, 'open_edges': 0,
        'shaft_clearance_mm': round(clearance, 4),
        'forearm_length_m': round((grip.W - grip.elbow).length, 5),
    }

assert abs((FRONT - REAR).length - .617) < 1e-6
trouser_trees={}
armour=[ob for ob in bpy.context.scene.objects if ob.name.startswith('Kusazuri | ') and 'edge' not in ob.name]
for tag in ('L','R'):
    ob=bpy.data.objects[tag+' | gathered work trousers']
    assert ob.get('drape')=='gravity settled, static bake'
    data=ob.evaluated_get(graph).data
    bm=bmesh.new();bm.from_mesh(data);bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(bm.faces[a].verts).intersection(bm.faces[b].verts)]
    assert not pairs,(tag,len(pairs))
    assert all(edge.is_manifold for edge in bm.edges),tag
    assert bm.calc_volume(signed=True)>0,tag
    for plate in armour:
        assert not tree.overlap(BVHTree.FromObject(plate,graph)),(tag,plate.name)
    report['trousers'][tag]={'vertices':len(data.vertices),'self_intersections':0,'open_edges':0,
        'armour_intersections':0,'fabric_thickness_m':ob.get('fabric_thickness_m'),'static_drape':True}
    trouser_trees[tag]=tree;bm.free()
assert not trouser_trees['L'].overlap(trouser_trees['R'])
report['trousers']['between_legs']=0
for key in ('Grip | Left • lead', 'Grip | Right • rear'):
    assert bpy.data.objects.get(key) and bpy.data.objects[key].type == 'CAMERA'
report['master'] = {
    'bytes': (HERE / 'ashigaru.blend').stat().st_size,
    'meshes': len([obj for obj in bpy.data.objects if obj.type == 'MESH']),
}

for name in ('ashigaru', 'ashigaru-map'):
    path = ROOT / 'public/assets/models/markers' / (name + '.glb')
    blob = path.read_bytes()
    magic, version, length = struct.unpack_from('<4sII', blob)
    assert magic == b'glTF' and version == 2 and length == len(blob)
    count = struct.unpack_from('<I', blob, 12)[0]
    manifest = json.loads(blob[20:20+count])
    tris = 0
    for mesh in manifest['meshes']:
        for primitive in mesh['primitives']:
            assert {'POSITION', 'NORMAL', 'COLOR_0'} <= set(primitive['attributes'])
            tris += manifest['accessors'][primitive['indices']]['count'] // 3
    assert not any('uri' in entry for entry in manifest['buffers'])
    if name.endswith('-map'):
        assert tris < 25000 and length < 500000, (tris, length)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objs = {obj.name: obj for obj in bpy.context.scene.objects}
    assert set(objs) == {'Ashigaru', 'Yari', 'Sashimono', 'Plinth'}
    assert all(math.isfinite(c) for obj in objs.values() for v in obj.data.vertices for c in v.co)
    axis = [D.dot(v.co) for v in objs['Yari'].data.vertices]
    assert abs(max(axis) - min(axis) - 3.63) < .001
    assert abs(min(v.co.z for v in objs['Plinth'].data.vertices)) < .001
    assert abs(min(v.co.z for v in objs['Ashigaru'].data.vertices) - .055) < .002
    report['models'][name] = {'triangles': tris, 'bytes': length, 'reimported': True}

report['status'] = 'passed'
output = HERE / 'validation.json'
output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + chr(10), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
