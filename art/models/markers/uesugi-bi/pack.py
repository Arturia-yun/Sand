"""Pack editable geometry as two self-contained GLB 2.0 assets. Run after saving the master."""
import bpy
import struct,json
from collections import defaultdict
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
MATERIALS=(('Black cotton and braid',.8,0),('Skin and hide',.57,.0),('Black urushi',.34,.33),
           ('Forged iron and brass',.344,.63),('Bamboo',.411,.08),('Sumi on white hemp',.815,.0),
           ('Hand-finished black lacquer',1.,1.),('Lightweight black hemp',.93,0.))
FLAG=5;ARMOR=6

def finish(m,far):
    if m.name=='Sumi on hemp':return FLAG
    if m.name=='Forged lacquer':return ARMOR
    if m.name=='Light hemp':return 7
    if m.name in ('Mast','Stem joint'):return 2 if far else 4
    if m.metallic>.45:return 2 if far else 3
    if m.metallic>.16:return 2
    return 0 if far or m.roughness>=.64 else 1


def parts(scene):
    base,flag,bearer=[next(c for c in scene.collection.children if c.name.startswith(prefix)) for prefix in ('01 |','02 |','03 |')]
    p=lambda col:[o for o in col.all_objects if o.type=='MESH']
    fabric=('Flag |','Tape |')
    return [('Plinth',p(base)),('Standard',[o for o in p(flag) if not o.name.startswith(fabric)]),
            ('Banner',[o for o in p(flag) if o.name.startswith(fabric)]),('Bearer',p(bearer))]


def ratio(o):
    n=o.name.lower()
    if 'bamboo and sparrows' in n:return 1.
    if o.get('omit_lod') or any(term in n for term in (
        'selvedge','saddle stitch','joint shadow','eyelet','beading','hairline','pin light',
        'folded lids','lash margin','lid crease','inner taper','side locks','concha','tragus','nostril',
        'nail','ear loop','shinobi-no-o | edge','end bead','tehen | lip','hachi | suji','fastening',
        'shikoro | hoshi','sugake braid','cross knot','shikoro | hem','shikoro | return','shikoro | lower wire',
        'gusset','eyelet','sleeve piping','stitch','stud','hoko','rivet','tack','ridge','silk tassel',
        'braided edge','tabi seam','split toe','rolled selvage','binding edge','side knot','side tie',
        'trouser seam','watagami | rim','small fold','mune-ita | side welt','mune-ita | wire',
        'returned hem','rolled return','leather hanger','brass hem','end knot','sode lining',
        'lacing tab','kote bed','inner ties','suspension','pin','folded edge','finger tie','hinge',
        'iron turn','leather welt','cord twist','sode cord','hem cord','sode rim','sode crown',
        'wire return','turned end','kote fold','kop | lip','saya | silk','tsuka | crossed','tsuba | inlay',
        'tsuba | rim','hachi | tied','fine brass','shikoro | hem','lower wire','cheek strap','braided edge')):return None
    if n.startswith('flag | 毘'):return .111
    if n.startswith('flag | rolled'):return None
    if n.startswith('tape |'):return .24
    if n.startswith('mast | bamboo joint'):return None
    if n.startswith(('mast |','yard |')):return .156
    if n.startswith('plinth'):return .162
    if n.startswith(('kusazuri |','dō | horizontal')):return .224
    if n.startswith('hotoke dō | continuous') or n.startswith('hotoke dō | back plate'):return .27
    if n.startswith(('saya | curved','tsuka | ray','tsuba | iron','sode lame')):return .3
    if 'light hemp trousers' in n:return .055
    if n.startswith('odoshi |'):return .135
    if n.startswith(('hachi | black','mabisashi | peaked')):return .216
    if n.startswith(('shikoro | course','mune-ita','oshitsuke')):return .176
    if 'kosode sleeve' in n:return .052
    if any(s in n for s in ('portrait','hair •','palm | sculpted','folded linen','kyahan','trousers','tabi','eye','brows','mouth')):return .037
    if any(s in n for s in ('forearm shino','upper shino','suneate iron','obi | turn')):return .147
    return .105


def detail(parts):
    # Preserve the close-up surface in the master. Discard sub-pixel wires and
    # reduce dense control grids only in the portable exhibit.
    skipped=set()
    for title,objs in parts:
        for ob in objs:
            n=ob.name.lower()
            if any(x in n for x in ('panel stitch','gusset stitch','binding seam','cord twist','shoulder stitch','side tack')):
                skipped.add(ob);continue
            if not any(x in n for x in ('hand plate','thumb plate','sode lame','kusazuri | ','mune-ita','watagami','hotoke dō','shikoro | course','mabisashi')):
                for m in list(ob.modifiers):
                    if m.type in ('SUBSURF','BEVEL'):ob.modifiers.remove(m)
            f=1
            if 'sumi brushed' in n:f=.53
            elif 'cranium' in n:f=.42
            elif 'sleeve' in n or 'kyahan' in n or 'kote bed' in n:f=.48
            elif 'bamboo and sparrows' in n or 'kusari mesh' in n or 'cheek' in n:f=1
            elif any(k in n for k in ('gathered work','sculpted grip','lid crease','nail','tabi','suneate iron','folded linen','rolled selvage','swept back')):f=.58
            elif 'kusazuri' in n and 'tack' not in n:f=.82
            elif len(ob.data.loop_triangles)>180:f=.68
            if f<1:
                m=ob.modifiers.new('Exhibit only','DECIMATE');m.ratio=f
    bpy.context.view_layer.update()
    return skipped


def lod(parts):
    skipped=set()
    for title,objs in parts:
        for ob in objs:
            f=ratio(ob)
            if not f:
                skipped.add(ob);continue
            for m in list(ob.modifiers):
                if m.type in ('BEVEL','SUBSURF','SOLIDIFY','DECIMATE'):ob.modifiers.remove(m)
            tri=len(ob.data.loop_triangles)
            if tri>16 and f<1:
                m=ob.modifiers.new('Map only','DECIMATE')
                m.ratio=max(f,8/tri)
    bpy.context.view_layer.update()
    return skipped


def read(props,field,n,kind='f'):
    arr=np.empty((len(props),n),dtype=kind)
    props.foreach_get(field,arr.ravel())
    return arr


def rotate(a):
    q=np.ascontiguousarray(a[:,[0,2,1]],dtype='<f4');q[:,2]*=-1;q[q==0]=0
    return q


def stream(o,graph,far):
    obj=o.evaluated_get(graph);me=obj.data
    if len(me.materials)!=1:raise ValueError(o.name+' requires one material')
    me.calc_loop_triangles();mat=me.materials[0];mid=finish(mat,far)
    tri=read(me.loop_triangles,'loops',3,'i').ravel();lv=read(me.loops,'vertex_index',1,'i').ravel()
    xyz=read(me.vertices,'co',3);normal=read(me.corner_normals,'vector',3)
    transform=np.asarray(obj.matrix_world,dtype='f8');rot=transform[:3,:3]
    xyz=rotate(xyz@rot.T+transform[:3,3])
    nv=normal@np.linalg.inv(rot);lens=np.linalg.norm(nv,axis=1);nv[lens<1e-9]=(0,0,1)
    nv=rotate(nv/np.linalg.norm(nv,axis=1)[:,None])
    data=np.empty((len(lv),32),dtype='u1')
    data[:,:12]=xyz[lv].view('u1')
    data[:,12:24]=nv.view('u1')
    if mid in (FLAG,ARMOR):
        uv=read(me.uv_layers.active.uv,'vector',2);uv[:,1]=1-uv[:,1]
        # Decimation may extrapolate edge coordinates a fraction beyond the hem.
        np.clip(uv,0,1,out=uv)
        data[:,24:]=uv.view('u1')
    else:
        attr=me.color_attributes.get('Complexion')
        col=read(attr.data,'color',4)[lv] if attr else np.array(mat.diffuse_color)
        data[:,24:]=np.clip(np.rint(col*65535),0,65535).astype('<u2').view('u1')
    # Signed normalized 16-bit normals keep the broad black speculars smooth.
    data[:,12:18]=np.clip(np.rint(nv*32767),-32767,32767).astype('<i2').view('u1')
    data[:,18:20]=0
    return mid,np.ascontiguousarray(data[tri][:,[*range(20),*range(24,32)]])


def export(scene,out):
    out.mkdir(exist_ok=True,parents=True)
    groups=parts(scene)
    for far in (False,True):
        skip=lod(groups) if far else detail(groups)
        graph=bpy.context.evaluated_depsgraph_get()
        buf=bytearray();total=0;calls=0
        meta={'asset':{'version':'2.0','generator':'Sand / Uesugi Bi'},'scene':0,
              'scenes':[{'name':'上杉家 • 毘沙门天旗','nodes':list(range(len(groups)))}],
              'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization'],
              'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'materials':[],'buffers':[]}
        def view(data,target=None,**fields):
            buf.extend(bytes((-len(buf))%4));idx=len(meta['bufferViews'])
            b=data if isinstance(data,bytes) else data.tobytes()
            ref=dict(buffer=0,byteOffset=len(buf),byteLength=len(b),**fields)
            if target is not None:ref['target']=target
            meta['bufferViews'].append(ref);buf.extend(b)
            return idx
        def attr(v,off,kind,count,layout,**fields):
            idx=len(meta['accessors']);meta['accessors'].append(dict(bufferView=v,byteOffset=off,componentType=kind,count=int(count),type=layout,**fields));return idx
        image=(HERE/'flag_proxy.png').read_bytes() if far else bytes(bpy.data.images['flag_texture.png'].packed_file.data)
        meta['images']=[{'name':'毘','mimeType':'image/png','bufferView':view(image)}]
        for key in ('color','orm','normal_glb'):
            name='cuirass_'+key+('_proxy' if far else '')+'.png'
            meta['images'].append({'name':'Cuirass '+key,'mimeType':'image/png','bufferView':view((HERE/name).read_bytes())})
        meta['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]
        meta['textures']=[{'sampler':0,'source':i} for i in range(len(meta['images']))]
        finishes={}
        for name,objs in groups:
            slabs=defaultdict(list)
            for ob in objs:
                if ob not in skip:
                    k,data=stream(ob,graph,far);slabs[k].append(data)
            prims=[]
            for m,rows in sorted(slabs.items()):
                chunks=np.ascontiguousarray(np.concatenate(rows)).view('V28').ravel()
                packed,ids=np.unique(chunks,return_inverse=True);ids=ids.reshape(-1,3)
                points=packed.view('u1').reshape(-1,28)[:,:12].copy().view('<f4')
                a,b,c=points[ids].transpose((1,0,2))
                ids=ids[np.sum(np.cross(b-a,c-a)**2,axis=1)>1.e-24].reshape(-1)
                if not len(ids):continue
                used,ids=np.unique(ids,return_inverse=True)
                packed=packed[used];points=points[used];count=len(used)
                ids=ids.ravel().astype('<u2' if count<65536 else '<u4')
                vb=view(packed,34962,byteStride=28)
                attrs={'POSITION':attr(vb,0,5126,count,'VEC3',min=points.min(axis=0).tolist(),max=points.max(axis=0).tolist()),
                       'NORMAL':attr(vb,12,5122,count,'VEC3',normalized=True)}
                if m in (FLAG,ARMOR):attrs['TEXCOORD_0']=attr(vb,20,5126,count,'VEC2')
                else:attrs['COLOR_0']=attr(vb,20,5123,count,'VEC4',normalized=True)
                if m not in finishes:
                    finishes[m]=len(meta['materials']);label,r,k=MATERIALS[m]
                    pbr={'metallicFactor':k,'roughnessFactor':r}
                    if m==FLAG:pbr['baseColorTexture']={'index':0}
                    material={'name':label,'doubleSided':True,'pbrMetallicRoughness':pbr}
                    if m==ARMOR:
                        pbr['baseColorTexture']={'index':1}
                        pbr['metallicRoughnessTexture']={'index':2}
                        material['normalTexture']={'index':3,'scale':.46}
                    meta['materials'].append(material)
                prims.append({'attributes':attrs,'indices':attr(view(ids,34963),0,5123 if ids.itemsize==2 else 5125,len(ids),'SCALAR'),'material':finishes[m]})
                total+=len(ids)//3;calls+=1
            meta['nodes'].append(dict(name=name,mesh=len(meta['meshes'])))
            meta['meshes'].append(dict(name=name,primitives=prims))
        buf.extend(bytes((-len(buf))%4));meta['buffers']=[{'byteLength':len(buf)}]
        js=json.dumps(meta,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode();js+=b' '*((-len(js))%4)
        path=out/('uesugi-bi-map.glb' if far else 'uesugi-bi.glb')
        tmp=path.with_suffix('.new')
        with tmp.open('wb') as fp:
            fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON'));fp.write(js)
            fp.write(struct.pack('<I4s',len(buf),b'BIN'+bytes(1)));fp.write(buf)
        tmp.replace(path)
        print(path,total,'triangles',calls,'primitives',path.stat().st_size,'bytes',flush=True)

