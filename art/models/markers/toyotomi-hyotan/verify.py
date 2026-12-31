"""Verify the exported geometry, embedded assets, and the editable model in Blender."""
import bpy,bmesh
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import sys,json,struct,hashlib,base64
if not bpy.app.background:raise RuntimeError('Use Blender in background mode.')
HERE=Path(__file__).resolve().parent
PUBLIC=HERE.parents[3]/'public/assets/models/markers'

def info(file):
    return {'size_bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}

def bbox(points):return [[round(min(row),6),round(max(row),6)] for row in zip(*points)]

def master():
    path=HERE/'toyotomi-hyotan.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path));sc=bpy.context.scene
    trees={};boxes={};adj=defaultdict(set);inlays=[]
    assert len(sc.collection.children)==5
    packed=[im for im in bpy.data.images if im.type=='IMAGE' and im.packed_file]
    assert len(packed)==5
    for col in sc.collection.children:
        if col.name=='05 | Studio':continue
        for o in col.all_objects:
            assert o.type=='MESH';m=o.data;key=o.name
            bm=bmesh.new();bm.from_mesh(m)
            assert not any(e.is_manifold and not e.is_contiguous for e in bm.edges),key
            if not key.endswith('gilded silk'):
                assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,key
            bm.free()
            boxes[key]=bbox([o.matrix_world@V(p) for p in o.bound_box])
            trees[key]=BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
            if key.startswith('Kiri |'):
                assert not trees[key].overlap(trees[key]);inlays.append(key)
    assert len(inlays)==2
    for a,b in combinations(trees,2):
        if not all(w>=y and z>=x for (x,w),(y,z) in zip(boxes[a],boxes[b])):continue
        if trees[a].overlap(trees[b]):adj[a].add(b);adj[b].add(a)
    silk={k for k in trees if k.endswith('gilded silk')}
    assert len(silk)==24 and silk<=adj['Wheel | gilt band']
    assert all(not adj[k].intersection(silk) for k in silk)
    unseen=set(trees);queue=[unseen.pop()]
    while queue:
        more=adj[queue.pop()].intersection(unseen);queue.extend(more);unseen-=more
    assert not unseen,sorted(unseen)
    return dict(**info(path),objects=len(trees),packed_images=len(packed),ribbons=len(silk),
                intersecting_ribbon_pairs=0,connected_components=1,closed_inlays=inlays)

def exported(tag,html):
    path=PUBLIC/('toyotomi-hyotan'+('-map' if tag=='map' else '')+'.glb')
    raw=path.read_bytes();assert base64.b64decode(html.split('id="'+tag+'" type="application/octet-stream">',1)[1].split('</script>',1)[0],validate=True)==raw
    mag,v,n,length,chunk=struct.unpack_from('<4sIII4s',raw)
    assert (mag,v,n,chunk)==(b'glTF',2,len(raw),b'JSON')
    d=json.loads(raw[20:20+length]);nodes=[o['name'] for o in d['nodes']]
    assert nodes==['Plinth','Staff','Gourd','Ribbons']
    assert len(d['images'])==5 and all('bufferView' in x for x in d['images'])
    assert not any(key in d for key in ('cameras','animations','skins','lights'))
    tri=draw=0
    for m in d['meshes']:
        for p in m['primitives']:
            t=d['accessors'][p['indices']]['count'];assert t%3==0
            tri+=t//3;draw+=1
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(path))
    sc=bpy.context.scene;bpy.context.view_layer.update()
    assert sorted(o.name for o in sc.objects if o.parent is None)==sorted(nodes)
    meshes=[o for o in sc.objects if o.type=='MESH']
    assert sum(len(o.data.polygons) for o in meshes)==tri
    bounds=bbox(o.matrix_world@v.co for o in meshes for v in o.data.vertices)
    assert all(abs(a-b)<.002 for dim,target in zip(bounds,[(-.72,.72),(-.72,.72),(0,4.33)]) for a,b in zip(dim,target)),bounds
    for o in meshes:assert not o.data.validate(verbose=False),o.name
    return dict(**info(path),nodes=nodes,triangles=tri,primitives=draw,images=len(d['images']),
                roundtrip_blender_xyz_metres=bounds,viewer_payload_matches=True)

if __name__=='__main__':
    src=HERE/'inspect.html';html=src.read_text('utf8')
    report=dict(blender=bpy.app.version_string,master=master(),viewer=info(src))
    for k in ['full','map']:report[k]=exported(k,html)
    out=json.dumps(report,indent=2,ensure_ascii=False)
    (HERE/'validation.json').write_text(out+chr(10),'utf8');print(out)
