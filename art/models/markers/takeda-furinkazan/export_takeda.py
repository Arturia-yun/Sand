"""Package the evaluated Takeda model and a simplified map version as GLBs.

Run from a background Blender with the Takeda master loaded:
    blender --background takeda-furinkazan.blend --python export_takeda.py

Temporary map modifiers are removed and the master is never saved here.
"""
from collections import defaultdict
from pathlib import Path
import json
import re
import struct

import bpy
import numpy as np


COLLECTIONS = ('01 | Plinth', '02 | Sashimono', '03 | Guy ropes', '04 | Marchers')
FINISHES = (
    ('Hemp, leather, skin and earth', .76, .00),
    ('Painted wood and lacquer', .43, .19),
    ('Weathered metal', .36, .63),
    ('Indigo silk and gold pigment', .59, .05),
)
SILK = len(FINISHES) - 1
MESH_TYPES = {'MESH','CURVE','FONT','SURFACE'}


def _parts(scene):
    wanted = {}
    by_prefix = {c.name.split(' | ', 1)[0]: c for c in scene.collection.children}
    for name in COLLECTIONS:
        collection = scene.collection.children.get(name) or by_prefix.get(name.split(' | ', 1)[0])
        if collection is None:
            raise ValueError(f'Missing collection {name!r} in scene {scene.name!r}')
        wanted[name] = tuple(sorted(collection.all_objects, key=lambda ob: ob.name))
    plinth, banner = ([o for o in wanted[k] if o.type in MESH_TYPES] for k in COLLECTIONS[:2])
    ropes, marchers = defaultdict(list), defaultdict(list)
    for ob in wanted[COLLECTIONS[2]]:
        if ob.type in MESH_TYPES:
            match = re.match(r'^Guy[ _-]+([1-4])(?:\b|_)', ob.name, re.I)
            ropes[f'Guy {match[1]}' if match else 'Shared lashings'].append(ob)
    marcher_objects = set(wanted[COLLECTIONS[3]])
    for ob in wanted[COLLECTIONS[3]]:
        if ob.type in MESH_TYPES:
            root = ob
            while root.parent in marcher_objects:
                root = root.parent
            marchers[root.name].append(ob)
    if not plinth or not banner or not all(ropes.get(f'Guy {i}') for i in range(1,5)) or len(marchers) != 5:
        raise ValueError(f'Expected plinth, banner, four ropes and five marchers. Found {len(plinth)}, {len(banner)}, {sorted(ropes)}, {sorted(marchers)}')
    return [('Plinth',plinth,[]), ('Sashimono',banner,[]),
            ('Guy ropes',[],[(k,v,[]) for k,v in sorted(ropes.items())]),
            ('Marchers',[],[(k,v,[]) for k,v in sorted(marchers.items())])]


def _flat(parts):
    for name, objs, sub in parts:
        yield from ((name,obj) for obj in objs)
        yield from _flat(sub)


def _finish(mat, simple):
    if mat is None:
        return 0, (.35,.35,.35,1.)
    if 'indigo silk' in mat.name.casefold():
        return SILK, None
    color, metallic, roughness = tuple(mat.diffuse_color), mat.metallic, mat.roughness
    if mat.use_nodes:
        shader = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'),None)
        if shader is not None:
            base = shader.inputs['Base Color']
            if not base.is_linked:
                color = tuple(base.default_value)
            metallic = shader.inputs['Metallic'].default_value
            roughness = shader.inputs['Roughness'].default_value
    if metallic >= .43:
        category = 1 if simple else 2
    elif metallic >= .10 or roughness <= .51:
        category = 1
    else:
        category = 0
    return category, color


def _map_ratio(group, obj):
    if 'map ratio' in obj:
        return float(obj['map ratio']) or None
    n = obj.name.casefold()
    if group.startswith('Guy '):
        if any(s in n for s in ('dressing strand','fiber','fibre','whipping','tassel','tail end','helix','ply')) and 'core' not in n:
            return None
        return .17 if 'main flax rope' in n else .21
    if group == 'Shared lashings':
        return .42
    if group == 'Sashimono':
        if any(m and 'indigo silk' in m.name.casefold() for m in obj.data.materials):
            return .40
        if any(s in n for s in ('stitch','grain line','grain mark','fiber','fibre')):
            return None
        return .31
    if group == 'Plinth':
        if any(s in n for s in ('chipping','scratch','engraved tick','dust mote','moss pepper')):
            return None
        if 'inner scribed' in n or 'recessed bead' in n:
            return None
        return .48
    # Omit fittings whose width falls below one map pixel while keeping silhouettes.
    needles = ('tack','rivet','burnished edge','lower rim','sole bind','shadow of ear',
               'nostril','eyelid','eyebrow','temple','cheekbone','lower lip','beard trim',
               'kote tie','tabi split','pouch tie','hilt ferrule','hand | joint',
               'jingasa | ridge','relaxed finger','back sandal cord','suspension cord')
    if any(s in n for s in needles):
        return None
    if 'hemp wrap' in n:
        return .24 if any(i in n for i in ('wrap 01','wrap 03','wrap 05')) else None
    if 'hand | gripping finger' in n:
        return None if 'finger 2' in n or 'finger 4' in n else .18
    if 'jingasa | beaten' in n:
        return .30
    if any(s in n for s in ('iron lame','face','jaw',' nose')):
        return .36
    return .23 if any(s in n for s in ('foot','gaiter','pleated','sleeve','fist')) else .21


def _lod(parts):
    skipped, temporary = set(), []
    for group,ob in _flat(parts):
        if 'map mesh' in ob:
            temporary.append((ob,ob.data))
            ob.data=ob['map mesh']
            continue
        ratio = _map_ratio(group,ob)
        if ratio is None:
            skipped.add(ob)
        elif ob.type == 'MESH':
            tris = sum(max(0,p.loop_total-2) for p in ob.data.polygons)
            if tris >= 28:
                mod = ob.modifiers.new('Temporary map simplification','DECIMATE')
                mod.ratio = max(ratio,12/tris)
                temporary.append((ob,mod))
    return skipped, temporary


def _axis_glb(arr):
    """Apply Blender Z-up to glTF Y-up right-handed basis rotation."""
    arr = np.ascontiguousarray(arr[:,[0,2,1]],dtype='<f4')
    arr[:,2] *= -1
    arr[arr == 0] = 0
    return arr


def _read_attr(element, name, count, dim, dtype):
    out = np.empty((count,dim),dtype=dtype)
    if out.size:
        element.foreach_get(name,out.ravel())
    return out


def _stream(obj,graph,simple):
    o = obj.evaluated_get(graph)
    mesh = o.to_mesh(preserve_all_data_layers=True,depsgraph=graph)
    if mesh is None:
        return
    try:
        mesh.calc_loop_triangles()
        nt = len(mesh.loop_triangles)
        if not nt:
            return
        lv = len(mesh.loops)
        tris = _read_attr(mesh.loop_triangles,'loops',nt,3,'i')
        mt = _read_attr(mesh.loop_triangles,'material_index',nt,1,'i').ravel()
        loop = _read_attr(mesh.loops,'vertex_index',lv,1,'i').ravel()
        coords = _read_attr(mesh.vertices,'co',len(mesh.vertices),3,'f')
        normals = _read_attr(mesh.corner_normals,'vector',lv,3,'f')
        mat = np.asarray(o.matrix_world,dtype='f8')
        rot = mat[:3,:3]
        xyz = _axis_glb(coords@rot.T+mat[:3,3])[loop]
        nvec = normals@np.linalg.inv(rot)
        nlen = np.linalg.norm(nvec,axis=1)
        good = nlen>1e-12
        nvec[good] /= nlen[good,None]
        nvec[~good] = (0.,0.,1.)
        # Discard imperceptible differences in adjacent corner normals before deduplication.
        nvec = np.rint(nvec*16384)/16384
        nvec /= np.linalg.norm(nvec,axis=1)[:,None]
        nvec = _axis_glb(nvec)
        if np.linalg.det(rot) < 0:
            tris = tris[:,[0,2,1]]
        uv = None
        tint = mesh.color_attributes.get('Complexion')
        complexion = (_read_attr(tint.data,'color',len(mesh.vertices),4,'f')
                      if tint and tint.domain=='POINT' else None)
        for i in np.unique(mt):
            material = mesh.materials[i] if i<len(mesh.materials) else None
            k,rgba = _finish(material,simple)
            select = tris[mt==i].ravel()
            packed = np.empty((len(select),32),dtype='u1')
            packed[:,:12] = np.ascontiguousarray(xyz[select],dtype='<f4').view('u1')
            packed[:,12:24] = np.ascontiguousarray(nvec[select],dtype='<f4').view('u1')
            if k == SILK:
                if uv is None:
                    if mesh.uv_layers.active is None:
                        raise ValueError(f'Flag surface {obj.name!r} has no UV layer')
                    uv = _read_attr(mesh.uv_layers.active.uv,'vector',lv,2,'f')
                    uv[:,1] = 1-uv[:,1]
                packed[:,24:] = np.ascontiguousarray(uv[select],dtype='<f4').view('u1')
            else:
                # glTF vertex color is linear. Sixteen bits retain dark lacquer variation.
                if complexion is not None:
                    rgba = complexion[loop[select]]
                rgba = np.clip(np.rint(np.asarray(rgba)*65535),0,65535).astype('<u2')
                packed[:,24:] = np.ascontiguousarray(rgba).view('u1')
            yield k, packed
    finally:
        o.to_mesh_clear()


def _read_image(objects, art, simple):
    magic = b'\x89PNG\r\n\x1a\n'
    if not simple:
        for ob in objects:
            for mat in ob.data.materials:
                if not mat or 'indigo silk' not in mat.name.casefold() or not mat.use_nodes:
                    continue
                for node in mat.node_tree.nodes:
                    image = node.image if node.type=='TEX_IMAGE' else None
                    if image and image.packed_file:
                        content = bytes(image.packed_file.data)
                        if content.startswith(magic):
                            return content
    file = art/('flag_proxy.png' if simple else 'flag_texture.png')
    data = file.read_bytes()
    if not data.startswith(magic):
        raise ValueError(f'Flag texture must be PNG: {file}')
    return data


class _Packer:
    def __init__(self,simple,image):
        self.simple = simple
        self.data = bytearray()
        self.total = self.draw_calls = 0
        self.materials = {}
        self.manifest = {
            'asset':{'version':'2.0','generator':'Sand / Takeda Fūrinkazan'},
            'scenes':[{'name':'武田家 孫子の旗','nodes':[]}], 'scene':0,
            'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'buffers':[],
        }
        image_view = self.view(image)
        self.manifest['images'] = [{'name':'Indigo silk and gold','mimeType':'image/png','bufferView':image_view}]
        self.manifest['samplers'] = [{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]
        self.manifest['textures'] = [{'sampler':0,'source':0}]

    def view(self,data,target=None,**extra):
        self.data.extend(b'\0'*(-len(self.data)%4))
        value = data if isinstance(data,bytes) else data.tobytes()
        result = dict(buffer=0,byteOffset=len(self.data),byteLength=len(value),**extra)
        if target is not None:
            result['target'] = target
        self.data.extend(value)
        out = len(self.manifest['bufferViews'])
        self.manifest['bufferViews'].append(result)
        return out

    def accessor(self,view,offset,kind,count,layout,**extra):
        j = len(self.manifest['accessors'])
        self.manifest['accessors'].append(dict(bufferView=view,byteOffset=offset,
            componentType=kind,count=int(count),type=layout,**extra))
        return j

    def material(self,j):
        if j not in self.materials:
            name,rough,metal = FINISHES[j]
            idx = len(self.manifest['materials'])
            pbr = {'metallicFactor':metal,'roughnessFactor':rough,'baseColorFactor':[1,1,1,1]}
            if j == SILK:
                pbr['baseColorTexture'] = {'index':0}
            self.manifest['materials'].append({'name':name,'doubleSided':True,'pbrMetallicRoughness':pbr})
            self.materials[j] = idx
        return self.materials[j]

    def primitive(self,fin,segments):
        data = np.ascontiguousarray(np.concatenate(segments))
        dedup,inds = np.unique(data.view('V32').ravel(),return_inverse=True)
        packed = np.ascontiguousarray(dedup).view('u1').reshape((-1,32))
        xyz = packed[:,:12].copy().view('<f4').reshape((-1,3))
        inds = inds.reshape((-1,3))
        a,b,c = xyz[inds].transpose((1,0,2))
        good = np.sum(np.cross(b-a,c-a)**2,axis=1)>1e-24
        inds = np.ascontiguousarray(inds[good].ravel(),dtype='<u2' if len(packed)<=65535 else '<u4')
        if not len(inds):
            return None
        vb = self.view(packed,34962,byteStride=32)
        ib = self.view(inds,34963)
        attr = {'POSITION':self.accessor(vb,0,5126,len(packed),'VEC3',min=xyz.min(axis=0).tolist(),max=xyz.max(axis=0).tolist()),
                'NORMAL':self.accessor(vb,12,5126,len(packed),'VEC3')}
        if fin == SILK:
            attr['TEXCOORD_0'] = self.accessor(vb,24,5126,len(packed),'VEC2')
        else:
            attr['COLOR_0'] = self.accessor(vb,24,5123,len(packed),'VEC4',normalized=True)
        self.total += len(inds)//3
        self.draw_calls += 1
        return {'attributes':attr,'indices':self.accessor(ib,0,5123 if inds.itemsize==2 else 5125,len(inds),'SCALAR'),
                'material':self.material(fin)}

    def node(self,part,graph,skipped):
        title,objs,sub = part
        node = {'name':title}
        if title in ('Guy 1','Guy 2','Guy 3','Guy 4'):
            core = next(ob for ob in objs if 'main flax rope' in ob.name)
            if 'lower grip center' in core:
                def point(k):
                    x,y,z = core[k]
                    return [x,z,-y]
                node['extras'] = {'heldBy':core['held by'], 'upperHand':core['upper hand'],
                                  'lowerHand':core['lower hand'], 'upperGrip':point('grip center'),
                                  'lowerGrip':point('lower grip center')}
        idx = len(self.manifest['nodes'])
        self.manifest['nodes'].append(node)
        if objs:
            surfaces = defaultdict(list)
            for ob in objs:
                if ob not in skipped:
                    for fin,stream in _stream(ob,graph,self.simple):
                        surfaces[fin].append(stream)
            prims = [p for fin,streams in sorted(surfaces.items()) if (p:=self.primitive(fin,streams)) is not None]
            if not prims:
                raise ValueError(f'Export group {title!r} has no triangles')
            node['mesh'] = len(self.manifest['meshes'])
            self.manifest['meshes'].append({'name':title,'primitives':prims})
        if sub:
            node['children'] = [self.node(child,graph,skipped) for child in sub]
        return idx

    def write(self,path):
        if SILK not in self.materials:
            raise ValueError('No textured banner exported')
        self.data.extend(b'\0'*(-len(self.data)%4))
        self.manifest['buffers'] = [{'byteLength':len(self.data)}]
        info = json.dumps(self.manifest,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
        info += b' '*(-len(info)%4)
        temp = path.with_suffix('.glb.new')
        with temp.open('wb') as fd:
            fd.write(struct.pack('<4sIII4s',b'glTF',2,28+len(info)+len(self.data),len(info),b'JSON'))
            fd.write(info)
            fd.write(struct.pack('<I4s',len(self.data),b'BIN\0'))
            fd.write(self.data)
        temp.replace(path)
        print(f'Exported {path}: {self.total:,} triangles, {self.draw_calls} primitives, {path.stat().st_size:,} bytes',flush=True)
        return {'path':str(path),'triangles':self.total,'draw_calls':self.draw_calls,'bytes':path.stat().st_size}


def export_pair(scene,out_dir,art_dir):
    """Export both GLBs and return mesh counts. Intended for background Blender."""
    parts = _parts(scene)
    out,art = Path(out_dir),Path(art_dir)
    out.mkdir(parents=True,exist_ok=True)
    results = []
    with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0]):
        for simple in (False,True):
            skipped,mods = _lod(parts) if simple else (set(),[])
            try:
                bpy.context.view_layer.update()
                graph = bpy.context.evaluated_depsgraph_get()
                pack = _Packer(simple,_read_image(parts[1][1],art,simple))
                pack.manifest['scenes'][0]['nodes'] = [pack.node(part,graph,skipped) for part in parts]
                results.append(pack.write(out/('takeda-furinkazan-map.glb' if simple else 'takeda-furinkazan.glb')))
            finally:
                for ob,mod in mods:
                    if isinstance(mod,bpy.types.Mesh):
                        ob.data=mod
                    else:
                        ob.modifiers.remove(mod)
                bpy.context.view_layer.update()
    return results


if __name__ == '__main__':
    art = Path(__file__).resolve().parent
    project = art.parents[3]
    scene = bpy.context.scene
    if not scene.collection.children.get(COLLECTIONS[0]):
        scene = next(sc for sc in bpy.data.scenes if sc.collection.children.get(COLLECTIONS[0]))
    export_pair(scene,project/'public/assets/models/markers',art)
