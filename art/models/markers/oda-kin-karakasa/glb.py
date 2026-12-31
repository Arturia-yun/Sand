"""Write two core glTF 2.0 nodes, in metres with +Y up and +Z front.
All static details sharing a finish are batched. No decoder or external URI.
"""
import struct
import json
from collections import defaultdict
import bpy
import numpy as np
from craft import HERE, WORK, MAPS

GROUPS = {
    'foil': ('Gold leaf on paper',1,1),
    'metal': ('Gilt fittings',.305,.827),
    'black': ('Black urushi',.249,.139),
    'ground': ('Charcoal deck',.52,.15),
    'cane': ('Split bamboo and silk',.403,.165),
}


def category(mat):
    key = mat['finish']
    if key == 'foil':
        return 'foil'
    if key == 'stone':
        return 'ground'
    if key in ('ink','lacquer'):
        return 'black'
    if key in ('bamboo','silk'):
        return 'cane'
    return 'metal'


def read(seq,key,size,kind='f'):
    arr = np.empty((len(seq),size),dtype=kind)
    seq.foreach_get(key,arr.ravel())
    return arr


def rotate(a):
    q = np.ascontiguousarray(a[:,[0,2,1]],dtype='<f4')
    q[:,2] *= -1
    q[q==0] = 0
    return q


def unit(a):
    l = np.linalg.norm(a,axis=1)
    assert (l>1e-8).all()
    return a / l[:,None]


def collect(ob,far):
    me = ob.data
    assert len(me.materials)==1
    mat = me.materials[0]
    key = category(mat)
    me.calc_loop_triangles()
    order = read(me.loop_triangles,'loops',3,'i').reshape(-1)
    vids = read(me.loops,'vertex_index',1,'i').reshape(-1)
    transform = np.asarray(ob.matrix_world,dtype='f8')
    rot = transform[:3,:3]
    assert np.linalg.det(rot)>0
    points = rotate(read(me.vertices,'co',3)@rot.T+transform[:3,3])
    ns = unit(read(me.corner_normals,'vector',3)@np.linalg.inv(rot))
    data = np.empty((len(vids),48 if key=='foil' else 32),dtype='u1')
    data[:,:12] = points[vids].view('u1')
    data[:,12:24] = rotate(ns).view('u1')
    if key == 'foil':
        uv = read(me.uv_layers.active.uv,'vector',2)
        uv[:,1] = 1-uv[:,1]
        data[:,24:32] = uv.view('u1')
        # MikkTSpace only accepts triangles and quads. Calculate on an isolated
        # triangulated copy for the low crown's two planar cap polygons.
        if any(len(f.vertices)>4 for f in me.polygons):
            import bmesh
            temp = me.copy()
            bm = bmesh.new()
            bm.from_mesh(temp)
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
            bm.to_mesh(temp)
            bm.free()
            temp.update()
            proxy = ob.copy()
            proxy.data = temp
            proxy.matrix_world = ob.matrix_world
            result = collect(proxy,far)
            bpy.data.objects.remove(proxy,do_unlink=True)
            bpy.data.meshes.remove(temp)
            return result
        me.calc_tangents(uvmap=me.uv_layers.active.name)
        t = read(me.loops,'tangent',3)@rot.T
        t -= (ns*t).sum(axis=1)[:,None]*ns
        bitangent = -read(me.loops,'bitangent_sign',1)
        assert (np.abs(bitangent)==1).all()
        data[:,32:44] = rotate(unit(t)).view('u1')
        data[:,44:48] = bitangent.view('u1')
        me.free_tangents()
    else:
        data[:,24:32] = np.rint(np.asarray(mat.diffuse_color)*65535).clip(0,65535).astype('<u2').view('u1')
    return key,np.ascontiguousarray(data[order])


def indexed(rows):
    stride = rows[0].shape[1]
    raw = np.concatenate(rows).view('V%d'%stride).ravel()
    unique,first,idx = np.unique(raw,return_index=True,return_inverse=True)
    # Preserve vertex locality within each fitting.
    reorder = np.argsort(first)
    inverse = np.argsort(reorder)
    vertices = unique[reorder]
    tri = inverse[idx].reshape(-1,3)
    xyz = vertices.view('u1').reshape(-1,stride)[:,:12].copy().view('<f4')
    a,b,c = xyz[tri].astype('f8').transpose((1,0,2))
    keep = (np.cross(b-a,c-a)**2).sum(axis=1) > 1e-26
    assert keep.all(), ('Zero-area triangles',len(keep)-keep.sum())
    assert np.isfinite(xyz).all()
    idx = tri.ravel().astype('<u2' if len(vertices)<65536 else '<u4')
    return vertices,xyz,idx


def export(groups,far,dest):
    meta = dict(asset={'version':'2.0','generator':'Sand / Oda kin-karakasa'},scene=0,
                scenes=[dict(name='织田信长 · 金唐伞马印',nodes=[0,1])],
                nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],images=[],textures=[])
    binary = bytearray()
    def align():
        binary.extend(bytes((-len(binary))%4))
    def view(data,**params):
        align()
        raw = data if isinstance(data,bytes) else data.tobytes()
        meta['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(raw),**params))
        binary.extend(raw)
        return len(meta['bufferViews'])-1
    def attr(v,offset,ct,n,layout,**params):
        meta['accessors'].append(dict(bufferView=v,byteOffset=offset,componentType=ct,count=int(n),type=layout,**params))
        return len(meta['accessors'])-1
    meta['samplers'] = [dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=33071)]
    for i,(key,ext) in enumerate(MAPS):
        if far:
            raw = (WORK/'foil'/(key+'-map'+ext)).read_bytes()
        else:
            raw = bytes(bpy.data.images[key+ext].packed_file.data)
        meta['images'].append(dict(name=key,mimeType='image/png' if ext=='.png' else 'image/jpeg',bufferView=view(raw)))
        meta['textures'].append(dict(sampler=0,source=i))
    mats = {}
    def material(key):
        if key not in mats:
            name,rough,metal = GROUPS[key]
            props = dict(roughnessFactor=rough,metallicFactor=metal)
            m = dict(name=name,pbrMetallicRoughness=props)
            if key=='foil':
                props.update(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=1))
                m['normalTexture'] = dict(index=2,scale=.78)
            mats[key] = len(meta['materials'])
            meta['materials'].append(m)
        return mats[key]
    triangles = 0
    calls = 0
    for name, objects in groups.items():
        rows = defaultdict(list)
        for ob in objects:
            key,data = collect(ob,far)
            rows[key].append(data)
        prims = []
        for key, sections in sorted(rows.items()):
            vertices, xyz, indices = indexed(sections)
            n = len(vertices)
            vb = view(vertices,target=34962,byteStride=vertices.itemsize)
            attrs = {'POSITION':attr(vb,0,5126,n,'VEC3',min=xyz.min(axis=0).tolist(),max=xyz.max(axis=0).tolist()),
                     'NORMAL':attr(vb,12,5126,n,'VEC3')}
            if key == 'foil':
                attrs['TEXCOORD_0'] = attr(vb,24,5126,n,'VEC2')
                attrs['TANGENT'] = attr(vb,32,5126,n,'VEC4')
            else:
                attrs['COLOR_0'] = attr(vb,24,5123,n,'VEC4',normalized=True)
            ind = attr(view(indices,target=34963),0,5123 if indices.itemsize==2 else 5125,len(indices),'SCALAR')
            prims.append(dict(attributes=attrs,indices=ind,material=material(key)))
            triangles += len(indices)//3
            calls += 1
        meta['nodes'].append(dict(name=name,mesh=len(meta['meshes'])))
        meta['meshes'].append(dict(name=name,primitives=prims))
    align()
    meta['buffers'] = [dict(byteLength=len(binary))]
    js = json.dumps(meta,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    js += b' '*((-len(js))%4)
    dest.mkdir(parents=True,exist_ok=True)
    path = dest / (HERE.name+('-map' if far else '')+'.glb')
    tmp = path.with_suffix('.tmp')
    with tmp.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binary),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(binary),b'BIN'+bytes(1)))
        f.write(binary)
    tmp.replace(path)
    print(path,triangles,'triangles',calls,'batches',path.stat().st_size,'bytes',flush=True)
