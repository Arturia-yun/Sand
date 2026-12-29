"""Pack evaluated geometry with split normals and a linear vertex palette. No addons needed."""
import json, struct, bpy, numpy as np
from collections import defaultdict
import finishes

FINISHES=[('Cotton and braid',.77,0),('Painted flesh',.54,0),('Urushi',.355,.26),('Brushed steel',.33,.69),('Chestnut',.395,.05),('Ink',.78,.07)]

def finish(mat):
    if mat.name=='plinth':return 5
    if mat.metallic>.4:return 3
    if mat.name in ('wood','grain','Shunkei','Bamboo','Reed','Ya'):return 4
    if mat.metallic>.15:return 2
    return 0 if mat.roughness>.63 else 1

def stream(mesh,kind):
    n=len(mesh.vertices); nl=len(mesh.loops); nt=len(mesh.loop_triangles)
    pos=np.empty((n,3),'f');mesh.vertices.foreach_get('co',pos.ravel())
    nor=np.empty((nl,3),'f');mesh.corner_normals.foreach_get('vector',nor.ravel())
    loop=np.empty(nl,'i');mesh.loops.foreach_get('vertex_index',loop)
    tri=np.empty((nt,3),'i');mesh.loop_triangles.foreach_get('loops',tri.ravel())
    pos=pos[:,[0,2,1]]; pos[:,2]*=-1
    nor=nor[:,[0,2,1]]; nor[:,2]*=-1
    mat=mesh.materials[0]
    color=np.broadcast_to(np.asarray(mat.diffuse_color[:3])*255,(n,3)).copy()
    if mat.name in {'tabi','Gaiter | ash linen','Gaiter | facing','Suneate hemp','rush','straw'}:
        dust=np.clip((.32-pos[:,1])/.255,0,1)[:,None]
        color*=1-dust*np.array([.206,.262,.314])
    if kind in finishes.PERIOD:color*=1.209
    data=np.zeros((nl,20),'u1')
    data[:,:12]=np.ascontiguousarray(pos[loop],dtype='<f4').view('u1').reshape(-1,12)
    data[:,12:15]=np.round(np.clip(nor,-1,1)*127).astype('i1').view('u1')
    data[:,16:19]=np.round(np.clip(color[loop],0,255)).astype('u1');data[:,19]=255
    corners=tri.reshape(-1)
    if kind in finishes.PERIOD:
        return finishes.detail(data[corners],pos[loop[corners]],nor[corners],kind)
    return data[corners]

def reduce_for_map(parts):
    # This pass runs only after saving the master. Small fittings disappear before
    # reduction, so a full rank can still be read at token size.
    skip=('Kote | kusari','Yumi | bamboo lamination','Ya | winding','Ya | quill','Ya | node','Ya | nock lip','Hazu | horn cap','Yugake | stitch','Ebira | iron tack','Maki | winding','Friction','Grain','Maki | winding','Shinogi','braided edge','tabi seam',
          'iron tack','binding edge','ridge','side tie','Tack','Hoshi',
          'Suneate | kusari','Suneate | welt','waraji ply',
          'collar roll','Kote | ridge','Jingasa | small stud','Jingasa | inner hem',
          'Jingasa | fine line','Jingasa | plate seam','Obi | knot turn','rolled selvage',
          'Eri | piping','Watagami | rim','Kusazuri | edge','Dō | edge','Tsuba | rim',
          'Plinth | hairline','Sashimono | hem','trouser seam','split toe',
          'pin light','folded lids','lash margin','lid crease','inner taper','side locks',
          'Ear • concha','Ear • tragus','Nose • nostril','nail','crease','Nail')
    def rings(ob,count,step):
        # Keep the rings in register. Independent decimation of concentric
        # strips makes the black base break through the silver inlay.
        old=ob.data; new=bpy.data.meshes.new(ob.name+' · map')
        n=count//step; m=len(old.vertices)//count
        verts=[old.vertices[j].co for j in range(0,count*m,step)]
        faces=[]
        for row in range(m-1):
            for i in range(n):
                a=row*n+i; b=row*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
        if 'ink' in ob.name:
            faces.extend([tuple(reversed(range(n))),tuple(range(n*(m-1),n*m))])
        new.from_pydata(verts,[],faces);new.update();new.materials.append(old.materials[0])
        new.polygons.foreach_set('use_smooth',[True]*len(new.polygons));ob.data=new

    for c in parts:
        for ob in list(c.all_objects):
            name=ob.name
            if (name.startswith('Rivet') or any(s.lower() in name.lower() for s in skip)
                    or ('calf binding' in name and ob.data.materials[0].name=='Gaiter | facing')):
                ob['omit_lod']=True
                continue
            if name.startswith('Plinth |'):
                rings(ob,128,2);continue
            if 'calf binding' in name:
                rings(ob,32,2);continue
            for mod in list(ob.modifiers):
                if mod.type in ('BEVEL','SUBSURF') or (mod.type=='SOLIDIFY' and not name.startswith('Jingasa')):
                    ob.modifiers.remove(mod)
            n=len(ob.data.loop_triangles)
            if name.startswith('Tsuru | string'):continue
            if name.startswith('Ya | barred'):
                # Keep the outline of every plume. Only collapse its interior grid.
                dec=ob.modifiers.new('Simplify vane','DECIMATE');dec.ratio=.24
                continue
            if n<25 or 'Kashi' in name:continue
            ratio=.116
            if name.startswith(('Kusazuri','Dō | plate','Mune-ita','Kote | splint')):ratio=.31
            elif name.startswith(('Portrait','Hair •','Sashimono | white','Kosode | quilted')):ratio=.046
            elif name.startswith(('Jingasa','Kabuto','Sashimono | mast')):ratio=.22
            elif 'Suneate | iron splint' in name:ratio=.128
            elif 'Suneate | hemp tape' in name:ratio=.138
            elif 'rice straw ties' in name or 'heel fastening' in name:ratio=.19
            elif 'rice straw sole' in name:ratio=.37
            elif 'gathered work' in name or 'kyahan' in name or 'Palm' in name:ratio=.085
            elif name.startswith('Odoshi'):ratio=.14
            elif name.startswith(('Yumi | urushi','Ya | shaft','Ho |','Yanone')):ratio=.325
            elif name.startswith(('Kosode | gathered','Kote | upper fabric','Eyes','Ear','Yugake |','L |','R |','Gaiter','Brow','Kote | fitted')):ratio=.06
            mod=ob.modifiers.new('Sand | distance','DECIMATE')
            mod.ratio=min(1,max(ratio,9/n))
    bpy.context.view_layer.update()

def export(parts,path,lite=False):
    asset={'asset':{'version':'2.0','generator':'Sand / Yumi Ashigaru 03'},'scene':0,'scenes':[{'nodes':list(range(len(parts)))}],
           'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'materials':[],'buffers':[]}
    for title,rough,metal in FINISHES:
        asset['materials'].append({'name':title,'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':metal,'roughnessFactor':rough}})
    buf=bytearray();total=0
    def view(data,target,**kwargs):
        while len(buf)%4:buf.append(0)
        index=len(asset['bufferViews'])
        if target:kwargs['target']=target
        asset['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=data.nbytes,**kwargs))
        buf.extend(data.tobytes());return index
    def attr(viewid,off,kind,count,typ,**kwargs):
        i=len(asset['accessors'])
        asset['accessors'].append(dict(bufferView=viewid,byteOffset=off,componentType=kind,count=int(count),type=typ,**kwargs));return i
    if lite:reduce_for_map(parts)
    else:
        asset['images']=[];asset['textures']=[]
        for kind in finishes.PERIOD:
            mat=asset['materials'][kind];pbr=mat['pbrMetallicRoughness']
            for slot,tile in zip(('baseColorTexture','metallicRoughnessTexture','normalTexture'),finishes.tiles(kind)):
                img=view(np.frombuffer(tile,dtype='u1'),None)
                index=len(asset['images'])
                asset['images'].append(dict(name=mat['name']+' / '+slot,bufferView=img,mimeType='image/png'))
                asset['textures'].append(dict(source=index))
                dest=mat if slot=='normalTexture' else pbr
                dest[slot]=dict(index=index)
            pbr['roughnessFactor']=(.88,.0,.51,.0,.545)[kind]
    graph=bpy.context.evaluated_depsgraph_get()
    for part in parts:
        surfaces=defaultdict(list)
        for ob in part.all_objects:
            if lite and ob.get('omit_lod'):continue
            m=ob.evaluated_get(graph).data
            if len(m.loop_triangles):
                idx=finish(m.materials[0])
                if lite and idx!=5:idx=2 if idx in [2,3] else 1
                surfaces[idx].append(stream(m,None if lite else idx))
        primitives=[]
        for mat,slabs in sorted(surfaces.items()):
            data=np.ascontiguousarray(np.concatenate(slabs))
            stride=data.shape[1]
            packed,indices=np.unique(data.view('V'+str(stride)).reshape(-1),return_inverse=True)
            packed=packed.view('u1').reshape(-1,stride)
            indices=indices.reshape(-1,3); n=len(packed)
            xyz=packed[:,:12].copy().view('<f4').reshape(-1,3)
            a,b,c=xyz[indices].transpose(1,0,2)
            valid=np.sum(np.cross(b-a,c-a)**2,axis=1)>1e-24
            indices=indices[valid].reshape(-1).astype('<u2' if n<65535 else '<u4')
            viewid=view(packed,34962,byteStride=stride)
            attrs={'POSITION':attr(viewid,0,5126,n,'VEC3',min=xyz.min(axis=0).tolist(),max=xyz.max(axis=0).tolist()),
                   'NORMAL':attr(viewid,12,5120,n,'VEC3',normalized=True),
                   'COLOR_0':attr(viewid,16,5121,n,'VEC4',normalized=True)}
            if stride==32:
                attrs['TEXCOORD_0']=attr(viewid,20,5126,n,'VEC2')
                attrs['TANGENT']=attr(viewid,28,5120,n,'VEC4',normalized=True)
            idx=attr(view(indices,34963),0,5123 if n<65535 else 5125,len(indices),'SCALAR')
            primitives.append({'attributes':attrs,'indices':idx,'material':mat});total+=len(indices)//3
        asset['nodes'].append({'name':part.name,'mesh':len(asset['meshes'])})
        asset['meshes'].append({'name':part.name,'primitives':primitives})
    while len(buf)%4:buf.append(0)
    asset['buffers'].append({'byteLength':len(buf)})
    asset['extensionsUsed']=['KHR_mesh_quantization'];asset['extensionsRequired']=['KHR_mesh_quantization']
    manifest=json.dumps(asset,separators=(',',':'),allow_nan=False).encode()
    manifest+=b' '*(-len(manifest)%4)
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(manifest),len(manifest),b'JSON'));out.write(manifest)
        out.write(struct.pack('<I4s',len(buf),b'BIN'+bytes(1)));out.write(buf)
    print('Packaged',path,total,'triangles',path.stat().st_size,'bytes')
