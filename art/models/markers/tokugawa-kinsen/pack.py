"""Batch the separately editable parts into five glTF nodes, with no lights or cameras."""
from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
import json
import struct

NAME='tokugawa-kinsen'

def array(data,prop,size,kind='f'):
    a=np.empty((len(data),size),dtype=kind)
    data.foreach_get(prop,a.ravel());return a

def y_up(xyz):
    result=xyz[:,[0,2,1]].copy();result[:,2]*=-1
    result[result==0]=0
    return result

def rows(ob,far):
    me=ob.data
    me.calc_loop_triangles()
    surface=me.materials[0]
    label=surface.name
    if label=='Gold on silk':
        mode='Gilded silk'
        me.calc_tangents(uvmap=me.uv_layers.active.name)
    elif label in ('Honed slate','Inlaid aoi'):
        mode='Slate and inlay' if far else label
    elif label in ('Antique gilt','Satin gold','Gold crest','Brushed gunmetal'):
        mode='Plinth metal'
    elif far:mode='Black lacquer and fittings'
    elif label in ('Black urushi','Lacquered shaft','Plinth lacquer'):mode='Urushi'
    elif label in ('Leather','Braid','Edge','Waxed stitch'):mode='Leather and bindings'
    else:mode='Metal and gilt thread'
    vi=array(me.loops,'vertex_index',1,'i').ravel()
    xyz=array(me.vertices,'co',3)
    matrix=np.asarray(ob.matrix_world)
    rot=matrix[:3,:3]
    pos=y_up(xyz@rot.T+matrix[:3,3])[vi]
    normal=y_up(array(me.corner_normals,'vector',3)@np.linalg.inv(rot))
    norms=np.linalg.norm(normal,axis=1)
    if np.any(norms<.001):raise ValueError('Missing normal on '+ob.name)
    normal/=norms[:,None]
    order=array(me.loop_triangles,'loops',3,'i').ravel()
    if mode=='Gilded silk':
        uv=array(me.uv_layers.active.uv,'vector',2);uv[:,1]=1-uv[:,1]
        tangent=y_up(array(me.loops,'tangent',3)@rot.T)
        tangent/=np.linalg.norm(tangent,axis=1)[:,None]
        sign=-array(me.loops,'bitangent_sign',1)
        extra=np.concatenate([uv,tangent,sign],axis=1)
        me.free_tangents()
    else:
        extra=np.broadcast_to(np.asarray(surface.diffuse_color)[:3],normal.shape)
    return mode,np.ascontiguousarray(np.concatenate([pos,normal,extra],axis=1)[order],dtype='<f4')

def export(scene,out,tex,far):
    path=out/(NAME+('-map' if far else '')+'.glb')
    doc={'asset':{'version':'2.0','generator':'Sand / Tokugawa Kinsen'},'scene':0,
        'scenes':[{'name':'德川家康 · 金扇马印','nodes':[]}],
        'nodes':[],'meshes':[],'buffers':[],'bufferViews':[],'accessors':[],'materials':[],
        'images':[],'samplers':[{'wrapS':10497,'wrapT':10497,'magFilter':9729,'minFilter':9987}], 'textures':[]}
    bin=bytearray()
    def view(raw,**params):
        bin.extend(bytes(-len(bin)%4));index=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(bin),byteLength=len(raw),**params))
        bin.extend(raw);return index
    def acc(v,offset,fmt,num,kind=5126,**kw):
        i=len(doc['accessors']);doc['accessors'].append(dict(bufferView=v,byteOffset=offset,
            type=fmt,componentType=kind,count=int(num),**kw));return i
    for name,ext,mime in [('leaf','.jpg','image/jpeg'),('finish','.jpg','image/jpeg'),('normal','.png','image/png')]:
        data=(tex/(name+'-map'+ext)).read_bytes() if far else bytes(bpy.data.images[name+ext].packed_file.data)
        doc['textures'].append(dict(source=len(doc['images']),sampler=0))
        doc['images'].append(dict(name=name,mimeType=mime,bufferView=view(data)))
    mats={}
    def material(label):
        if label not in mats:
            mats[label]=len(doc['materials'])
            m={'name':label,'doubleSided':True}
            if label=='Gilded silk':
                pbr={'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':1}}
                m['normalTexture']={'index':2,'scale':.82}
            else:
                rough,metal={'Urushi':(.299,.11),'Leather and bindings':(.55,.035),
                    'Metal and gilt thread':(.398,.685),'Black lacquer and fittings':(.35,.13),
                    'Honed slate':(.72,.08),'Inlaid aoi':(.447,.625),'Slate and inlay':(.67,.25),
                    'Plinth metal':(.337,.715)}[label]
                pbr={'metallicFactor':metal,'roughnessFactor':rough}
            m['pbrMetallicRoughness']=pbr
            doc['materials'].append(m)
        return mats[label]
    tris=draws=0
    for i,name in enumerate(('Standard','Frame','Silk','Mounts','Plinth'),1):
        col=next(c for c in scene.collection.children if c.name.startswith('%02d |'%i))
        geo=defaultdict(list)
        for ob in col.all_objects:
            if ob.type!='MESH':continue
            mode,a=rows(ob,far);geo[mode].append(a)
        prims=[]
        for label,ls in geo.items():
            values=np.concatenate(ls);assert np.isfinite(values).all()
            stride=values.shape[1]*4
            data,idx=np.unique(values.view('V%d'%stride).ravel(),return_inverse=True)
            idx=idx.reshape(-1,3)
            xyz=data.view('<f4').reshape(len(data),-1)[:,:3]
            a,b,c=xyz[idx].transpose((1,0,2))
            valid=(np.sum(np.cross(b-a,c-a)**2,axis=1)>1e-23)
            idx=idx[valid].ravel()
            if not len(idx):raise ValueError('Empty '+label)
            used,idx=np.unique(idx,return_inverse=True);idx=idx.ravel()
            count=len(used);xyz=xyz[used];data=data[used]
            vi=view(data.tobytes(),target=34962,byteStride=stride)
            attr={'POSITION':acc(vi,0,'VEC3',count,min=xyz.min(0).tolist(),max=xyz.max(0).tolist()),
                'NORMAL':acc(vi,12,'VEC3',count)}
            if label=='Gilded silk':
                attr['TEXCOORD_0']=acc(vi,24,'VEC2',count)
                attr['TANGENT']=acc(vi,32,'VEC4',count)
            else:attr['COLOR_0']=acc(vi,24,'VEC3',count)
            idx=idx.astype('<u2' if count<65536 else '<u4')
            ik=acc(view(idx.tobytes(),target=34963),0,'SCALAR',len(idx),5123 if count<65536 else 5125)
            prims.append(dict(attributes=attr,indices=ik,material=material(label)))
            tris+=len(idx)//3;draws+=1
        doc['scenes'][0]['nodes'].append(len(doc['nodes']))
        doc['nodes'].append(dict(name=name,mesh=len(doc['meshes'])))
        doc['meshes'].append(dict(name=name,primitives=prims))
    bin.extend(bytes(-len(bin)%4));doc['buffers']=[{'byteLength':len(bin)}]
    js=json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf8')
    js+=b' '*(-len(js)%4)
    tmp=path.with_suffix('.new')
    with tmp.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(bin),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(bin),b'BIN'+bytes(1)));f.write(bin)
    tmp.replace(path)
    print(path.name,tris,'triangles',draws,'draws',path.stat().st_size,'bytes',flush=True)
