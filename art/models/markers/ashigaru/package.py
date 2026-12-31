"""Pack evaluated geometry with split normals and a linear vertex palette. No addons needed."""
import json, struct, bpy, numpy as np
from collections import defaultdict

FINISHES=[('Cotton and braid',.77,0),('Painted flesh',.54,0),('Urushi',.355,.26),('Brushed steel',.33,.69),('Chestnut',.395,.05),('Ink',.78,.07)]

def finish(mat):
    if mat.name=='plinth':return 5
    if mat.metallic>.4:return 3
    if mat.name in ('wood','grain'):return 4
    if mat.metallic>.15:return 2
    return 0 if mat.roughness>.63 else 1

def stream(mesh):
    n=len(mesh.vertices); nl=len(mesh.loops); nt=len(mesh.loop_triangles)
    pos=np.empty((n,3),'f');mesh.vertices.foreach_get('co',pos.ravel())
    nor=np.empty((nl,3),'f');mesh.corner_normals.foreach_get('vector',nor.ravel())
    loop=np.empty(nl,'i');mesh.loops.foreach_get('vertex_index',loop)
    tri=np.empty((nt,3),'i');mesh.loop_triangles.foreach_get('loops',tri.ravel())
    pos=pos[:,[0,2,1]]; pos[:,2]*=-1
    nor=nor[:,[0,2,1]]; nor[:,2]*=-1
    color=np.asarray(mesh.materials[0].diffuse_color[:3])*255
    data=np.zeros((nl,20),'u1')
    data[:,:12]=np.ascontiguousarray(pos[loop],dtype='<f4').view('u1').reshape(-1,12)
    data[:,12:15]=np.round(np.clip(nor,-1,1)*127).astype('i1').view('u1')
    if mesh.color_attributes.get('Complexion'):
        gradient=np.empty((n,4),'f')
        mesh.color_attributes['Complexion'].data.foreach_get('color',gradient.ravel())
        color=gradient[loop,:3]*255
    data[:,16:19]=np.round(np.clip(color,0,255)).astype('u1');data[:,19]=255
    return data[tri.reshape(-1)]

def reduce_for_map(parts):
    # This pass runs only after saving the master. Small fittings disappear before
    # reduction, so a full rank can still be read at token size.
    skip=('kusari mesh',' | pin',' | sode stud','Tekko | stud',' | splint ridge',' | sleeve piping','Friction','Grain','Maki | winding','Shinogi','braided edge','tabi seam',
          'iron tack','binding edge','ridge','side tie','Tack','Hoshi','Rivet',
          'collar roll','Kote | ridge','Jingasa | small stud','Jingasa | inner hem',
          'Jingasa | fine line','Jingasa | plate seam','Obi | knot turn','rolled selvage',
          'Eri | piping','Watagami | rim','Kusazuri | edge','Dō | edge','Tsuba | rim',
          'Plinth | hairline','Sashimono | hem','trouser seam','split toe',
          'pin light','folded lids','lash margin','lid crease','inner taper','side locks',
          'Ear • concha','Ear • tragus','Nose • nostril','nail','crease','Nail')
    # Retain the legible silhouettes and two large iron plates on each hand.
    # Sewn details, nails, leather liners and individual links are subpixel on
    # the map. Keep the crease shading on the decimated grip itself.
    arm_shapes={'kosode sleeve':.036,'sode lame':.14,'upper shino':.101,
                'forearm shino':.096,'kote bed':.063,'kote binding':.053,
                'hiji-gane | cop':.092,'inner ties':.085,'sode cord':.114}
    hand_shapes={'Palm | sculpted grip':.074,'Tekko | hand plate':.119,
                 'Tekko | thumb plate':.112,'Wrist | folded linen':.066}
    for c in parts:
        for ob in list(c.all_objects):
            name=ob.name
            ratios=arm_shapes if ob.users_collection[0].name.startswith('04 ·') else hand_shapes if ob.users_collection[0].name.startswith('05 ·') else None
            short=name.split('.')[0][4:]
            if (ratios is not None and short not in ratios) or ob.get('omit_lod') or any(s.lower() in name.lower() for s in skip):
                ob['omit_lod']=True
                continue
            for mod in list(ob.modifiers):
                if mod.type in ('BEVEL','SUBSURF') or (mod.type=='SOLIDIFY' and not name.startswith('Jingasa')):
                    ob.modifiers.remove(mod)
            n=len(ob.data.loop_triangles)
            if n<25 or 'Kashi' in name:continue
            ratio=.16
            if name.startswith(('Kusazuri','Dō | plate','Mune-ita','Kote | splint')):ratio=.37
            elif name.startswith(('Portrait','Hair •','Sashimono | white','Kosode | quilted')):ratio=.046
            elif name.startswith('Plinth'):ratio=.46
            elif name.startswith(('Jingasa','Sashimono | mast')):ratio=.22
            elif 'gathered work' in name or 'kyahan' in name or 'Palm' in name:ratio=.085
            elif name.startswith('Odoshi'):ratio=.18
            if ratios is not None:ratio=ratios[short]
            mod=ob.modifiers.new('Sand | distance','DECIMATE')
            mod.ratio=min(1,max(ratio,9/n))
    bpy.context.view_layer.update()

def export(parts,path,lite=False):
    asset={'asset':{'version':'2.0','generator':'Sand / Ashigaru 05'},'scene':0,'scenes':[{'nodes':list(range(len(parts)))}],
           'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'materials':[],'buffers':[]}
    for title,rough,metal in FINISHES:
        asset['materials'].append({'name':title,'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':metal,'roughnessFactor':rough}})
    buf=bytearray();total=0
    def view(data,target,**kwargs):
        while len(buf)%4:buf.append(0)
        index=len(asset['bufferViews'])
        asset['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=data.nbytes,target=target,**kwargs))
        buf.extend(data.tobytes());return index
    def attr(viewid,off,kind,count,typ,**kwargs):
        i=len(asset['accessors'])
        asset['accessors'].append(dict(bufferView=viewid,byteOffset=off,componentType=kind,count=int(count),type=typ,**kwargs));return i
    if lite:reduce_for_map(parts)
    graph=bpy.context.evaluated_depsgraph_get()
    for part in parts:
        surfaces=defaultdict(list)
        for ob in part.all_objects:
            if lite and ob.get('omit_lod'):continue
            m=ob.evaluated_get(graph).data
            if len(m.loop_triangles):
                idx=finish(m.materials[0])
                if lite:idx=2 if idx in [2,3] else 1
                surfaces[idx].append(stream(m))
        primitives=[]
        for mat,slabs in sorted(surfaces.items()):
            data=np.ascontiguousarray(np.concatenate(slabs))
            packed,indices=np.unique(data.view('V20').reshape(-1),return_inverse=True)
            packed=packed.view('u1').reshape(-1,20)
            indices=indices.reshape(-1,3); n=len(packed)
            xyz=packed[:,:12].copy().view('<f4').reshape(-1,3)
            a,b,c=xyz[indices].transpose(1,0,2)
            valid=np.sum(np.cross(b-a,c-a)**2,axis=1)>1e-24
            indices=indices[valid].reshape(-1).astype('<u2' if n<65535 else '<u4')
            viewid=view(packed,34962,byteStride=20)
            attrs={'POSITION':attr(viewid,0,5126,n,'VEC3',min=xyz.min(axis=0).tolist(),max=xyz.max(axis=0).tolist()),
                   'NORMAL':attr(viewid,12,5120,n,'VEC3',normalized=True),
                   'COLOR_0':attr(viewid,16,5121,n,'VEC4',normalized=True)}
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
