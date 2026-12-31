"""Pack the four logical assemblies, in metres, with no external image or material dependencies."""
from collections import defaultdict
import struct
import json
import bpy
import numpy as np
from atelier import TEX,HERE

SURFACE={
    'Foil':(1,1), 'Kirisaki':(.445,.57), 'Silk edging':(.47,.44),
    'Lacquer':(.281,.14), 'Gold':(.30,.837), 'Aged bronze':(.378,.720),
    'Soft black':(.701,.119), 'Map lacquer':(.385,.142), 'Map gold':(.335,.774),
}
TEXTURES={'Foil':('gilt.jpg','gilt-normal.png','gilt-orm.jpg'),
          'Kirisaki':('silk.jpg','silk-normal.png',None)}

def finish(surface,far):
    if surface.name=='Gilded gourd':return 'Foil'
    if surface.name=='Gold silk':return 'Kirisaki'
    if surface.name in ('Stone ground','Braided silk'):return 'Soft black'
    if far:return 'Map gold' if surface.metallic>.45 else 'Map lacquer'
    if surface.name in ('Selvedge','Ochre thread','Silk fold'):return 'Silk edging'
    if surface.metallic>.79:return 'Gold'
    return 'Lacquer' if surface.metallic<.45 else 'Aged bronze'

def get(seq,field,n,dtype='f'):
    a=np.empty((len(seq),n),dtype=dtype);seq.foreach_get(field,a.ravel());return a

def y_up(a):
    v=a[:,[0,2,1]].copy();v[:,2]*=-1;v[v==0]=0
    return v

def norm(a):
    lens=np.linalg.norm(a,axis=1,keepdims=True)
    if np.any(lens<.001):raise ArithmeticError('Zero normal')
    return a/lens

def geometry(ob,far):
    m=ob.data;s=m.materials[0];mode=finish(s,far);m.calc_loop_triangles()
    if mode in TEXTURES:m.calc_tangents(uvmap=m.uv_layers.active.name)
    verts=get(m.vertices,'co',3);M=np.asarray(ob.matrix_world);R=M[:3,:3]
    position=y_up(verts@R.T+M[:3,3])[get(m.loops,'vertex_index',1,'i').ravel()]
    normal=norm(y_up(get(m.corner_normals,'vector',3)@np.linalg.inv(R)))
    if mode in TEXTURES:
        uv=get(m.uv_layers.active.uv,'vector',2);uv[:,1]=1.-uv[:,1]
        tangent=norm(y_up(get(m.loops,'tangent',3)@R.T))
        basis=-get(m.loops,'bitangent_sign',1)
        extra=np.hstack((uv,tangent,basis));m.free_tangents()
    else:
        extra=np.broadcast_to(np.asarray(s.diffuse_color)[:3],normal.shape)
    triangles=get(m.loop_triangles,'loops',3,'i').ravel()
    return mode,np.ascontiguousarray(np.hstack((position,normal,extra))[triangles],dtype='<f4')

def indexed(values):
    if not np.isfinite(values).all():raise ArithmeticError('Invalid vertex attribute')
    stride=values.shape[1]*4
    data,ids=np.unique(values.view('V%d'%stride).ravel(),return_inverse=True)
    ids=ids.reshape(-1,3);xyz=data.view('<f4').reshape(len(data),-1)[:,:3]
    a,b,c=xyz[ids].transpose((1,0,2))
    keep=np.sum(np.cross(b-a,c-a)**2,axis=1)>1.e-24
    used,mapping=np.unique(ids[keep].ravel(),return_inverse=True)
    if not len(used):raise ArithmeticError('Empty primitive')
    # Keep vertex data ordered by first use, even after attribute deduplication.
    _,first=np.unique(mapping,return_index=True)
    order=np.argsort(first);new_ids=np.empty_like(order);new_ids[order]=np.arange(len(order))
    vertices=data[used[order]].view('<f4').reshape(len(used),-1)
    index=new_ids[mapping].astype('<u2' if len(used)<65536 else '<u4').ravel()
    return vertices,index

def export(sc,dest,far):
    path=dest/(HERE.name+('-map' if far else '')+'.glb')
    doc=dict(asset=dict(version='2.0',generator='Sand | Toyotomi Hideyoshi – Kin hyotan'),
             scene=0,scenes=[dict(name='丰臣秀吉 · 金瓢箪马印',nodes=[])],nodes=[],meshes=[],
             buffers=[],bufferViews=[],accessors=[],materials=[],images=[],textures=[],
             samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)])
    buf=bytearray();materials={};report={}
    def push(lst,val):
        idx=len(doc[lst]);doc[lst].append(val);return idx
    def view(raw,**props):
        buf.extend(bytes(-len(buf)%4));offset=len(buf);buf.extend(raw)
        return push('bufferViews',dict(buffer=0,byteOffset=offset,byteLength=len(raw),**props))
    def attr(v,offset,kind,count,typ=5126,**props):
        return push('accessors',dict(bufferView=v,byteOffset=offset,componentType=typ,type=kind,count=int(count),**props))
    def texture(name):
        key,ext=name.rsplit('.',1)
        data=(TEX/(key+'-map.'+ext)).read_bytes() if far else bytes(bpy.data.images[name].packed_file.data)
        idx=push('images',dict(name=key,mimeType='image/png' if ext=='png' else 'image/jpeg',bufferView=view(data)))
        return dict(index=push('textures',dict(sampler=0,source=idx)))
    def material(mode):
        if mode in materials:return materials[mode]
        rough,metal=SURFACE[mode];pbr={'metallicFactor':metal,'roughnessFactor':rough}
        mat=dict(name=mode,pbrMetallicRoughness=pbr)
        if mode=='Kirisaki':mat['doubleSided']=True
        if mode in TEXTURES:
            base,normal,orm=TEXTURES[mode]
            pbr['baseColorTexture']=texture(base)
            mat['normalTexture']={**texture(normal),'scale':.85 if mode=='Foil' else .78}
            if orm:pbr['metallicRoughnessTexture']=texture(orm)
        materials[mode]=push('materials',mat);return materials[mode]
    for i,part in enumerate(('Plinth','Staff','Gourd','Ribbons'),1):
        col=sc.collection.children['%02d | %s'%(i,part)];geo=defaultdict(list)
        for obj in col.all_objects:
            if obj.type!='MESH':continue
            mode,rows=geometry(obj,far);geo[mode].append(rows)
        prims=[];triangles=0
        for mode,ls in geo.items():
            points,idx=indexed(np.concatenate(ls));cnt=len(points)
            xyz=points[:,:3];stride=points.shape[1]*4
            vi=view(points.tobytes(),target=34962,byteStride=stride)
            fields=dict(POSITION=attr(vi,0,'VEC3',cnt,min=xyz.min(0).tolist(),max=xyz.max(0).tolist()),
                        NORMAL=attr(vi,12,'VEC3',cnt))
            if mode in TEXTURES:
                fields['TEXCOORD_0']=attr(vi,24,'VEC2',cnt)
                fields['TANGENT']=attr(vi,32,'VEC4',cnt)
            else:fields['COLOR_0']=attr(vi,24,'VEC3',cnt)
            inds=attr(view(idx.tobytes(),target=34963),0,'SCALAR',len(idx),5123 if idx.itemsize==2 else 5125)
            prims.append(dict(attributes=fields,indices=inds,material=material(mode)));triangles+=len(idx)//3
        mesh_id=push('meshes',dict(name=part,primitives=prims))
        doc['scenes'][0]['nodes'].append(push('nodes',dict(name=part,mesh=mesh_id)))
        report[part]=dict(triangles=triangles,primitives=len(prims))
    buf.extend(bytes(-len(buf)%4));doc['buffers']=[{'byteLength':len(buf)}]
    body=json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf8')
    body+=b' '*(-len(body)%4)
    tmp=path.with_suffix('.glb.tmp')
    with tmp.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(body)+len(buf),len(body),b'JSON'))
        f.write(body);f.write(struct.pack('<I4s',len(buf),b'BIN'+bytes(1)));f.write(buf)
    tmp.replace(path)
    print(path.name,report,sum(x['triangles'] for x in report.values()),'tris',path.stat().st_size,'bytes',flush=True)
