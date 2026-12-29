"""Self-contained GLB with tiled PBR surfaces and a separate map mesh."""
import json, struct, bpy, numpy as np
from collections import defaultdict
from grain import family, CORD, LEATHER, BAMBOO
from patina import GAIN, STRENGTH
from swatches import SWATCHES
from kit import surface, cos, sin, tau
import kit


# No float UVs or images on the map. Pigment and material response are still
# separate on iron, lacquer, fabric, and flesh at both viewing distances.
FINISHES=[('Asa',.827,0),('Painted flesh',.59,0),('Urushi',.385,.135),
          ('Tetsu',.368,.875),('Take',.52,0),('Ink',.54,.145),
          ('Nawa',.787,0),('Leather',.549,.02),('Silver',.328,.804),('Matt',.736,0)]


def finish(key,lite):
    title=family(key)
    if title:return {t:i for i,(t,*_) in enumerate(FINISHES)}[title] if not lite else {'Asa':0,'Tetsu':3,'Urushi':2,'Nawa':0,'Take':1}[title]
    if key=='plinth':return 5
    if key in {'pewter','edge'}:return 3 if lite else 8
    if lite:return 1
    if key in LEATHER:return 7
    if key in BAMBOO or key in CORD:return 9
    return 1


def stream(mesh,swatch=None):
    n=len(mesh.vertices); nl=len(mesh.loops); nt=len(mesh.loop_triangles)
    pos=np.empty((n,3),'f');mesh.vertices.foreach_get('co',pos.ravel())
    nor=np.empty((nl,3),'f');mesh.corner_normals.foreach_get('vector',nor.ravel())
    loop=np.empty(nl,'i');mesh.loops.foreach_get('vertex_index',loop)
    tri=np.empty((nt,3),'i');mesh.loop_triangles.foreach_get('loops',tri.ravel())
    pos=pos[:,[0,2,1]];pos[:,2]*=-1
    nor=nor[:,[0,2,1]];nor[:,2]*=-1
    # Collapsing a narrow crease can leave an unreferenced vertex with a
    # null normal. Fall back to the polygon on either side in that case.
    zeros=np.sum(nor*nor,axis=1)<.01
    if np.any(zeros):
        for face in mesh.polygons:
            for l in face.loop_indices:
                if zeros[l]:
                    x,y,z=face.normal
                    nor[l]=[x,z,-y] if x*x+y*y+z*z>.01 else [0,1,0]
    stride=28 if swatch else 20
    data=np.zeros((nl,stride),'u1')
    data[:,:12]=np.ascontiguousarray(pos[loop],dtype='<f4').view('u1').reshape(-1,12)
    data[:,12:15]=np.round(np.clip(nor,-1,1)*127).astype('i1').view('u1')
    color=np.asarray(mesh.materials[0].diffuse_color[:3])
    gradient=mesh.color_attributes.get('Pigment') or mesh.color_attributes.get('Complexion')
    if gradient:
        rgb=np.empty((n,4),'f')
        gradient.data.foreach_get('color',rgb.ravel()); color=rgb[loop,:3]
    if swatch:
        color=color/GAIN[swatch]
        uv=np.empty((nl,2),'<f4')
        mesh.uv_layers['Grain'].data.foreach_get('uv',uv.ravel());uv[:,1]=1-uv[:,1]
        data[:,20:28]=uv.view('u1').reshape(-1,8)
    data[:,16:19]=np.round(np.clip(color*255,0,255)).astype('u1');data[:,19]=255
    return data[tri.reshape(-1)]


def add_tangents(packed,xyz,indices):
    # Accumulate the two chart axes, discarding zero-area UV faces at thin
    # solidified rims. Orthogonalize against the actual packed split normals.
    uv=packed[:,20:28].copy().view('<f4').reshape(-1,2)
    nor=packed[:,12:15].view('i1').astype('f')/127
    nor/=np.maximum(np.linalg.norm(nor,axis=1,keepdims=True),1.e-9)
    tri=indices.reshape(-1,3)
    a,b,c=xyz[tri].transpose(1,0,2);p,q=b-a,c-a
    u,v,w=uv[tri].transpose(1,0,2);x,y=v-u,w-u
    det=x[:,0]*y[:,1]-x[:,1]*y[:,0]
    orient=np.where(abs(det)>1.e-10,np.sign(det),0)[:,None]
    def sum_dir(direction):
        axes=direction*orient/np.maximum(np.linalg.norm(direction,axis=1,keepdims=True),1.e-12)
        total=np.zeros_like(nor)
        for j in range(3):np.add.at(total,tri[:,j],axes)
        return total
    tangent=sum_dir(p*y[:,1:2]-q*x[:,1:2]); bitangent=sum_dir(q*x[:,0:1]-p*y[:,0:1])
    tangent-=nor*np.sum(tangent*nor,axis=1,keepdims=True)
    missing=np.sum(tangent*tangent,axis=1)<1.e-9
    tangent[missing]=np.cross(nor[missing],np.eye(3)[np.argmin(np.abs(nor[missing]),axis=1)])
    tangent/=np.maximum(np.linalg.norm(tangent,axis=1,keepdims=True),1.e-10)
    sign=np.where(np.sum(np.cross(nor,tangent)*bitangent,axis=1)<0,-1,1)
    tangents=np.column_stack((tangent,sign))
    return np.column_stack((packed,np.rint(tangents*127).astype('i1').view('u1')))


def materials(asset,view,lite):
    if not lite:
        asset.update(textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
    def image(name):
        i=len(asset['images'])
        buf=view(np.frombuffer(SWATCHES[name],dtype='u1'),None)
        asset['images'].append(dict(name=name,bufferView=buf,mimeType='image/png'))
        asset['textures'].append(dict(name=name,sampler=0,source=i))
        return i
    for j,(title,rough,metal) in enumerate(FINISHES):
        if lite and j==4:continue
        if lite and j>5:break
        pbr=dict(metallicFactor=metal,roughnessFactor=rough)
        mat=dict(name=title,doubleSided=True,pbrMetallicRoughness=pbr)
        if not lite and title in GAIN:
            pbr.update(baseColorTexture={'index':image(title+' Color')},
                       metallicRoughnessTexture={'index':image(title+' Surface')},
                       metallicFactor=1. if title in {'Tetsu','Urushi'} else 0.,roughnessFactor=1.)
            mat['normalTexture']=dict(index=image(title+' Normal'),scale=STRENGTH[title])
            if title=='Urushi':
                mat['extensions']={'KHR_materials_clearcoat':{'clearcoatFactor':.26,'clearcoatRoughnessFactor':.27}}
        asset['materials'].append(mat)


def map_plinth(folder):
    # Maintain continuous rings at 64 angular steps instead of collapsing across the silver inlay.
    for ob in folder.objects:ob['omit_lod']=True
    kit.collection=folder
    for label,mat,profile in [('Field','plinth',[(.50,0),(.521,.005),(.521,.048),(.51,.055),(.485,.055)]),
                              ('Stripe','pewter',[(.521,.011),(.525,.013),(.525,.021),(.521,.022)]),
                              ('Lip','pewter',[(.522,.043),(.525,.047),(.511,.0554),(.503,.05545)])]:
        surface('Map | '+label,[[(r*cos(i*tau/64),r*sin(i*tau/64),z) for i in range(64)] for r,z in profile],mat,caps=(mat=='plinth'))

def reduce_for_map(parts):
    # This pass runs only after saving the master. Small fittings disappear before
    # reduction, so a full rank can still be read at token size.
    skip=('longitudinal grain','cut fibre','pruned bud','nodal ridge','sheath scar',
          'braided edge','tabi seam','Tack','Hoshi','Rivet','folded kyahan','side knot',
          'Eri | seam','Eri | faded edge','rolled selvage','repair tack','Mending |',
          'Plinth | hairline','trouser seam','split toe','Hachigane | worn edge',
          'pin light','folded lids','lash margin','lid crease','inner taper','side locks',
          'Ear • concha','Ear • tragus','Nose • nostril','nail','crease','Nail',
          'Hair • fine','Stubble','Wear |','Wrap | diagonal fold','rubbed lip','punched hole',
          'Tasuki | rolled edge','Kosode | seam','Kosode | cuff seam','Kosode | hem stitch',
          'Kusazuri | leather edge','Haraate | binding','Haraate | leather piping')
    for c in parts:
        if c.name=='Plinth':
            map_plinth(c);continue
        for ob in list(c.all_objects):
            name=ob.name
            if any(s.lower() in name.lower() for s in skip):
                ob['omit_lod']=True
                continue
            for mod in list(ob.modifiers):
                if mod.type in ('BEVEL','SUBSURF') or (mod.type=='SOLIDIFY' and not name.startswith(('Haraate | course','Kusazuri | pendant','Tasuki | crossed'))):
                    ob.modifiers.remove(mod)
            n=len(ob.data.loop_triangles)
            if n<25:continue
            ratio=.106
            if name.startswith(('Kusazuri | pendant','Haraate | course','Haraate | chest','Eri | outer')):ratio=.25
            elif name.startswith(('Portrait','Hair •','Kosode | field')):ratio=.065
            elif name.startswith(('Bamboo | oblique','Bamboo | inner')):ratio=.4
            elif name.startswith('Hakama'):ratio=.055
            elif name.startswith('Kosode | rolled'):ratio=.193
            elif 'knee repair' in name or 'Kosode | darn' in name:ratio=.14
            elif 'kyahan' in name or 'gaiter lace' in name:ratio=.17
            elif 'Palm' in name:ratio=.063
            elif name.startswith(('Wrap | folded','Hachigane | beaten','Farmhand')):ratio=.084
            elif name.startswith('Take | hemp') and '.' in name:
                ob['omit_lod']=True
                continue
            elif name.startswith('Odoshi'):ratio=.131
            mod=ob.modifiers.new('Sand | distance','DECIMATE')
            mod.ratio=min(1,max(ratio,9/n))
    bpy.context.view_layer.update()

def export(parts,path,lite=False):
    asset={'asset':{'version':'2.0','generator':'Sand / Nouhei'},'scene':0,'scenes':[{'nodes':list(range(len(parts)))}],
           'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'materials':[],'buffers':[]}
    buf=bytearray();total=0
    def view(data,target,**kwargs):
        while len(buf)%4:buf.append(0)
        index=len(asset['bufferViews'])
        asset['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=data.nbytes,**kwargs))
        if target is not None:asset['bufferViews'][index]['target']=target
        buf.extend(data.tobytes());return index
    def attr(viewid,off,kind,count,typ,**kwargs):
        i=len(asset['accessors'])
        asset['accessors'].append(dict(bufferView=viewid,byteOffset=off,componentType=kind,count=int(count),type=typ,**kwargs));return i
    materials(asset,view,lite)
    if lite:reduce_for_map(parts)
    graph=bpy.context.evaluated_depsgraph_get()
    for part in parts:
        surfaces=defaultdict(list)
        for ob in part.all_objects:
            if lite and ob.get('omit_lod'):continue
            m=ob.evaluated_get(graph).data
            if len(m.loop_triangles):
                key=m.materials[0].name
                idx=finish(key,lite)
                if lite and idx==5:idx=4
                surfaces[idx].append(stream(m,None if lite else family(key)))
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
            # The two waraji laces start from the same toe post. Keep one copy
            # of overlapping faces so an import round-trip preserves triangle counts.
            indices=indices[valid]
            _, first=np.unique(np.sort(indices,axis=1),axis=0,return_index=True)
            indices=indices[np.sort(first)].reshape(-1).astype('<u2' if n<65535 else '<u4')
            if stride==28:packed=add_tangents(packed,xyz,indices)
            viewid=view(packed,34962,byteStride=packed.shape[1])
            attrs={'POSITION':attr(viewid,0,5126,n,'VEC3',min=xyz.min(axis=0).tolist(),max=xyz.max(axis=0).tolist()),
                   'NORMAL':attr(viewid,12,5120,n,'VEC3',normalized=True),
                   'COLOR_0':attr(viewid,16,5121,n,'VEC4',normalized=True)}
            if stride==28:
                attrs['TEXCOORD_0']=attr(viewid,20,5126,n,'VEC2')
                attrs['TANGENT']=attr(viewid,28,5120,n,'VEC4',normalized=True)
            idx=attr(view(indices,34963),0,5123 if n<65535 else 5125,len(indices),'SCALAR')
            primitives.append({'attributes':attrs,'indices':idx,'material':mat});total+=len(indices)//3
        asset['nodes'].append({'name':part.name,'mesh':len(asset['meshes'])})
        asset['meshes'].append({'name':part.name,'primitives':primitives})
    while len(buf)%4:buf.append(0)
    asset['buffers'].append({'byteLength':len(buf)})
    asset['extensionsUsed']=['KHR_mesh_quantization'];asset['extensionsRequired']=['KHR_mesh_quantization']
    if not lite:asset['extensionsUsed'].append('KHR_materials_clearcoat')
    manifest=json.dumps(asset,separators=(',',':'),allow_nan=False).encode()
    manifest+=b' '*(-len(manifest)%4)
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(manifest),len(manifest),b'JSON'));out.write(manifest)
        out.write(struct.pack('<I4s',len(buf),b'BIN'+bytes(1)));out.write(buf)
    print('Packaged',path,total,'triangles',path.stat().st_size,'bytes')
