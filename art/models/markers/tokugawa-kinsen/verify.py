"""Read the actual GLB buffers, UVs, normals and textures from both local exports."""
from pathlib import Path
import base64
import struct,json
from io import BytesIO
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
out=here.parents[3]/'public/assets/models/markers'
viewer=(here/'inspect.html').read_bytes()
for suffix in ('','-map'):
    path=out/(here.name+suffix+'.glb')
    raw=path.read_bytes();assert base64.b64encode(raw) in viewer
    magic,version,n,size,what=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,n,what)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+size]);b=memoryview(raw)[28+size:]
    assert len(b)==doc['buffers'][0]['byteLength']
    assert {node['name'] for node in doc['nodes']}=={'Standard','Frame','Silk','Mounts','Plinth'}
    assert len(doc['images'])==3
    for im in doc['images']:
        view=doc['bufferViews'][im['bufferView']];start=view['byteOffset']
        img=Image.open(BytesIO(b[start:start+view['byteLength']]))
        assert img.size==((256,256) if suffix else (1536,1536));img.verify()
    def acc(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]);width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        data=np.ndarray((a['count'],width),dt,b,v['byteOffset']+a.get('byteOffset',0),(v.get('byteStride',dt.itemsize*width),dt.itemsize))
        assert np.isfinite(data).all()
        return data
    points=[];ntri=0;groups=0
    by_part={}
    for mesh in doc['meshes']:
        by_part[mesh['name']]=[]
        for p in mesh['primitives']:
            data={k:acc(v) for k,v in p['attributes'].items()}
            xyz=data['POSITION'];points.append(xyz);by_part[mesh['name']].append(xyz)
            idx=acc(p['indices']).reshape(-1,3);assert idx.max()<len(xyz)
            a,b1,c=xyz[idx].transpose(1,0,2)
            assert (np.linalg.norm(np.cross(b1-a,c-a),axis=1)>1e-12).all()
            assert all(len(v)==len(xyz) for v in data.values())
            normals=data['NORMAL'];assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=1e-5)
            if 'TANGENT' in data:
                t=data['TANGENT'];assert 'TEXCOORD_0' in data
                assert (abs(t[:,3])==1).all() and np.allclose(np.linalg.norm(t[:,:3],axis=1),1,atol=1e-5)
                assert np.max(np.abs(np.sum(normals*t[:,:3],axis=1)))<.0001
            else:assert 'COLOR_0' in data
            ntri+=len(idx);groups+=1
    vs=np.concatenate(points);foot=vs[vs[:,1]<.00001]
    assert abs(vs[:,1].min())<1e-6 and abs(vs[:,1].max()-4.791)<1e-5
    assert np.linalg.norm((foot.min(0)+foot.max(0))*.5)<.0001
    plinth=np.concatenate(by_part['Plinth'])
    staff=np.concatenate(by_part['Standard'])
    assert abs(np.ptp(plinth[:,0])-2*1.106*.076/.117)<1e-5
    assert np.allclose(staff[:,1].min(),.076) and np.allclose(plinth[:,1].max(),.182)
    assert np.allclose(np.ptp(foot,axis=0)[[0,2]],2*1.057*.076/.117,atol=1e-5)
    assert np.max(abs(staff[staff[:,1]<.07601][:,[0,2]]))<.021
    assert np.count_nonzero((plinth[:,2]>.720) & (abs(plinth[:,0])<.032))>280
    assert np.count_nonzero((plinth[:,1]>.0765) & (plinth[:,1]<.077))>500
    print(path.name,len(raw),'bytes',ntri,'triangles',groups,'draws','metres',np.ptp(vs,axis=0))
