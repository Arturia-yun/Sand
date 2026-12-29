"""Fit the project's two ashigaru to the Takeda standard.

Run this script in an isolated Blender background process with the *finished*
Takeda scene open. The models in ../ashigaru and ../yumi-ashigaru are read
only as local libraries. Only the marchers are replaced. No linked assets,
deformation modifiers, generators or external scripts are needed at run time.
"""
from collections import defaultdict
from mathutils.bvhtree import BVHTree
from math import atan2, cos, pi, radians, sin, sqrt
from pathlib import Path
import re
import sys
import bpy
from mathutils import Matrix, Quaternion, Vector as V

X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
SPEAR = 'ashigaru'
BOW = 'yumi-ashigaru'


def clamp(t):
    return max(0.,min(1.,t))


def turn(deg, axis='Z'):
    return Matrix.Rotation(radians(deg),3,axis)


def frame(direction, normal):
    a=direction.normalized()
    c=a.cross(normal).normalized()
    return Matrix((a,c.cross(a),c)).transposed()


def limb(start,end,out,origin,tip,hint,width=1.):
    """Map a rigid arm or greave. Scale length independently of its girth."""
    dest=frame(end-start,out)
    src=frame(tip-origin,hint)
    stretch=Matrix.Diagonal(((end-start).length/(tip-origin).length,width,width))
    rot=dest @ stretch @ src.transposed()
    return lambda p: start+rot@(p-origin)


def clean(name):
    return re.sub(r'\.\d{3}$','',name)


def choose(kind,index,o):
    """Return source group, semantic mesh, detail fraction and map fraction.

    Retain broad overlapping plates, seams, the eyes, thumbs and sandal ties.
    Hidden fittings, mail rings and the repeated edging straw are omitted.
    """
    spear=kind==SPEAR
    n=clean(o.name)
    if index==1:
        if not n.startswith('L | '):return
        k=n[4:]
        if k=='gathered work trousers' and not spear:return 'pants','Hakama',.21,.17
        if k in ('tabi','rice straw sole'):
            return 'foot','Tabi and waraji',(.30 if spear else .14) if k=='tabi' else .5,.5
        if k in ('rice straw ties','split toe','heel fastening'):
            if k=='rice straw ties' and len(o.data.vertices)<48:return
            return 'foot','Straw ties',.26 if spear else .15,0
        if k.startswith('Suneate | iron splint'):
            return 'shin','Greave splints',.21,.22
        if k in ('Suneate | padded foundation','Suneate | hemp tape'):
            return 'shin','Greave straps',.24,.14
        if k in ('kyahan','kyahan overlap','calf binding','suneate iron'):
            return 'shin','Suneate' if spear else 'Kyahan',.17 if k=='kyahan' else .28,.18
        return
    if index==2 or (spear and index==3):
        if n.startswith('Kusazuri'):
            if re.search(r'\| \d+\.\d+',n):return 'skirt','Kusazuri',.70 if spear else .55,.32
            if 'bound hem' in n or 'edge' in n:return 'skirt','Skirt welts',.245,0
        if n.startswith('Odoshi'):
            return 'skirt','Odoshi',.32 if spear else .255,0
        if n.startswith('Dō | plate'):return 'chest','Dō',.42,.31
        if n.startswith('Dō | edge'):return 'chest','Lacquer edging',.19,0
        if n.startswith(('Mune-ita | upper','Watagami | bridge','Watagami | shoulder','Dō | lateral')):
            return 'chest','Upper breastplate',.45,.34
        if n.startswith(('Mune-ita | rolled','Watagami | rim','Kohaze | knot','Kohaze | doubled','Kohaze | toggle')):
            return 'chest','Shoulder fittings',.235,0
        if n.startswith('Kosode'):return 'chest','Kosode',.33,.27
        if n.startswith('Eri | crossed'):return 'chest','Crossed collar',.64,.32
        if n.startswith('Obi'):
            if n in ('Obi','Obi | foundation'):return 'chest','Obi',.45,.55
            return 'chest','Belt knot and turns',.19,0
        if n.startswith(('Hoshi','Rivet')) and 'hinge' not in n:
            if sum(v.co.y for v in o.data.vertices)>0:return
            return 'chest','Breastplate rivets',.25,0
        return
    if index==(4 if spear else 3):
        if spear:
            if not n.startswith('R | '):return
            k=n[4:]
            if k in ('kosode sleeve','kote backing'):return 'upper','Sleeve',.165,.25
            if k in ('sode lame','sode top','upper shino'):return 'upper','Sode',.52,.31
            if k in ('sode cord','sode rim'):return 'upper','Shoulder lacing',.29,0
            if k=='joint textile':return 'elbow','Elbow gusset',.23,.18

        else:
            # Isolate the archer's left arm. His leather shooting glove is excluded.
            center=sum((v.co for v in o.data.vertices),V())/len(o.data.vertices)
            if center.x<.02:return
            if n=='Kote | upper fabric':return 'upper','Sleeve',.175,.25
            if n=='Kote | backing':return 'upper','Sleeve facing',.39,.18
            if n=='Kote | splint':
                if len(o.data.vertices)==27:return 'upper','Upper splints',.69,.36
                return 'lower','Forearm splints',.63,.28
            if n=='Kote | fitted linen':return 'lower','Kote',.185,.24
            if n=='Kote | hemp binding':return 'lower','Kote bindings',.31,0
            if n=='Kote | cuff':return 'lower','Cuffs',.50,0
            if n=='Kote | elbow cop':return 'cap','Elbow cop',.45,.26
        return
    if not spear and index==4 and n.startswith('L | '):
        k=n[4:]
        if k=='Palm':return 'hand','Palm',.122,.22
        if k in ('Thumb','Index','Middle','Ring','Little'):return 'hand',k,.225,.19
        if k=='Tekko | pressed plate':return 'hand','Tekko',.26,.20
        if k=='Wrist binding':return 'wrap','Wrist wraps',.28,0
        return
    if index==(6 if spear else 5):
        if n.startswith('Neck'):return 'neck','Neck',.52,.36
        if n.startswith('Portrait'):return 'head','Portrait',.145,.118
        if n=='Hair • swept back':return 'head','Hair',.144,.22
        if n=='Ear • helix':return 'head','Ears',.14,.18
        if n in ('Eyes • sclera','Eyes • iris','Eyes • pupil','Eyes • hair','Eyes • folded lids','Eyes • lash margin'):
            basic=n in ('Eyes • sclera','Eyes • iris','Eyes • pupil')
            return 'head','Eyes' if basic else 'Lids',.22,.12 if basic else 0
        if n=='Brows • brush':return 'head','Eyebrows',.35,.24
        if n in ('Mouth • seam','Mouth • vermilion','Nose • nostril'):return 'head','Mouth seam' if n=='Mouth • seam' else 'Expression',.145,.21 if n=='Mouth • seam' else 0
        return
    if index==(7 if spear else 6):
        if 'shell' in n:return 'hat','Jingasa',.39,.225
        if 'rolled iron lip' in n:return 'hat','Brim',.265,0
        if n.startswith(('Shinobi','Headband','Jingasa | inner band','Jingasa | knot','Jingasa | chin knot')):
            return 'head','Chin straps',.235,0
        if n.startswith(('Jingasa | cap','Jingasa | crown')):return 'hat','Crown',.26,.25
        if n=='Jingasa | plate seam':return 'hat','Jingasa ribs',.38,0


def light_grid(mesh,kind,label,tag):
    """Select full rings or the outward faces of lames for the map mesh.

    Individual reduction of thin iron sheets tends to crumble their silhouette.
    Both resolutions deform the same source vertices with the same pose.
    """
    spear=kind==SPEAR
    def grid(width,rows,columns,closed=False,caps=False,inflate=0.):
        vs=[];fs=[]
        for row in rows:
            pts=[mesh.vertices[width*row+k].co.copy() for k in columns]
            if inflate:
                c=sum(pts,V())/len(pts)
                pts=[c+(p-c)*(1+inflate) for p in pts]
            vs.extend(pts)
        n=len(columns)
        for r in range(len(rows)-1):
            for k in range(n if closed else n-1):
                a=r*n+k;b=r*n+(k+1)%n
                fs.append((a,b,b+n,a+n))
        if caps:fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
        return vs,fs
    if label=='Kusazuri':
        return grid(11,[0,2],[0,3,7,10]) if spear else grid(13,[0,3],[0,3,6,9,12])
    if label=='Dō':
        return grid(56,[0,3],range(0,56,4),True) if spear else grid(33,[0,3],range(0,33,4))
    if label=='Jingasa':
        rows=[0,3,5,6,8,11] if spear else [0,3,5,6,8,12,14]
        return grid(96,rows,range(0,96,4),True,True)
    if label=='Suneate':
        if 'suneate iron' in tag:return grid(8,[0,3,5,7,10],[1,3,5],False)
        if 'calf binding' in tag:return grid(28,[1,2],range(0,28,3),True,False,.03)
        return grid(24,[0,6,12,21,30,37,43],range(0,24,3),True,True,-.026)
    if label=='Greave splints':return grid(16,[0,7,10,13,19],[2,6,10])
    if label=='Greave straps':
        if 'foundation' in tag:return grid(33,[0,8,14,19,26],range(0,33,4))
        return
    if label=='Kyahan':
        if tag.endswith('kyahan'):return grid(32,[0,8,17,26,36,46],range(0,32,4),True,True)
        if tag.endswith('calf binding'):return grid(32,[1,3],range(0,32,4),True,False,.02)
        return
    if label=='Sode':
        if tag.endswith('sode lame'):return grid(19,[0,3],range(0,19,3))
        if tag.endswith('upper shino'):return grid(5,[0,2,5],[0,2,4])
        return
    if label=='Upper splints':return grid(3,[0,4,8],[0,2])
    if label=='Forearm splints':return grid(5,[0,2,5,7],[0,4])
    if label=='Kote':return grid(32,[0,4,8,14,22],range(0,32,4),True,True,-.011)
    if label=='Obi':
        w=44 if spear else 48
        return grid(w,[0,2,4],range(0,w,3),True,True,.028)
    if label=='Upper breastplate':
        if 'upper plate' in tag:
            return grid(31,[0,2,4],range(0,31,3)) if spear else grid(29,[0,2,4],range(0,29,4))
        if tag.startswith('Watagami'):
            return grid(3,range(0,19,3),[0,2]) if spear else grid(28,[0,4],range(0,28,3))
        return
    # The socks contain separate toe patches and non-uniform end rings.
    # Reduce their original closed surface together with the sandal sole.
    # Treating them as a regular grid leaves gaps across the instep.
    if label=='Tabi and waraji':return


class Library:
    """Transient read-only references. Copy only the required evaluated surfaces."""
    def __init__(self,references):
        self.geometry=defaultdict(list)
        self.map_geometry=defaultdict(list)
        self.finishes={}
        self.mats={}
        for kind in (SPEAR,BOW):self.read(references/kind/(kind+'.blend'),kind)

    def read(self,path,kind):
        keep={b:set(getattr(bpy.data,b)) for b in ('collections','objects','meshes','materials')}
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            dst.collections=[n for n in src.collections if re.match('^0[1-7] · ',n)]
        items=[]
        for col in dst.collections:
            index=int(col.name[:2])
            bpy.context.scene.collection.children.link(col)
            for ob in sorted(col.objects,key=lambda q:q.name):
                sel=choose(kind,index,ob)
                if not sel:continue
                zone,group,ratio,lod=sel
                proxy=light_grid(ob.data,kind,group,clean(ob.name))
                if proxy:
                    self.map_geometry[kind,zone,group].append((clean(ob.data.materials[0].name),*proxy))
                # Keep only the shell's outer surface and the rolled lip at this scale.
                for m in list(ob.modifiers):
                    if m.type!='SOLIDIFY' or group not in ('Sode','Kusazuri','Upper breastplate','Dō'):
                        ob.modifiers.remove(m)
                mod=ob.modifiers.new('Miniature','DECIMATE')
                mod.ratio=ratio
                items.append((ob,zone,group,lod))
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        for ob,zone,group,lod in items:
            evaluated=ob.evaluated_get(graph)
            me=evaluated.data
            if not me.polygons:raise ValueError('Empty part '+ob.name)
            mat=me.materials[0]
            key=clean(mat.name)
            self.finishes[kind,key]=(tuple(mat.diffuse_color[:3]),mat.roughness,mat.metallic)
            tint=me.color_attributes.get('Complexion')
            self.geometry[kind,zone].append((group,lod,key,
                [evaluated.matrix_world @ v.co for v in me.vertices],
                [tuple(f.vertices) for f in me.polygons],
                [f.use_smooth for f in me.polygons],
                [tuple(d.color) for d in tint.data] if tint else []))
        # Dispose of the library instances, never the data already in the scene.
        temp=[i for b in keep for i in getattr(bpy.data,b) if i not in keep[b]]
        bpy.data.batch_remove(ids=temp)
        bpy.context.view_layer.update()
        print('Reference',kind,len(items),'original component meshes sampled',flush=True)

    def paint(self,kind,key,i,group):
        rgb,rough,metal=self.finishes[kind,key]
        label=key
        if key in ('lacquer','Shino'):
            if i==0:
                rgb=(.106,.019,.012) if group!='Jingasa' else (.068,.014,.010)
                label='Oxblood lacquer' if group!='Jingasa' else 'Oxblood jingasa'
            elif i==4:
                rgb=(.026,.017,.015);label='Chestnut lacquer'
            elif i==3:
                rgb=(.015,.019,.026);label='Blue-black lacquer'
            rough,metal=.365,.285
        elif key in ('Kote silk','cloth','Trousers | hemp'):
            rgb=[(.442,.410,.340),(.36,.35,.308),(.297,.305,.277),(.33,.319,.27),(.385,.345,.275)][i]
            label='Kosode and hakama '+str(i)
        elif key in ('Kote backing','Sleeve hemp'):
            rgb=(.128,.126,.113);label='Smoked hemp'
        elif key in ('skin','Portrait | complexion'):
            rgb=[(.41,.174,.084),(.403,.171,.084),(.376,.158,.078),(.45,.203,.107),(.427,.184,.096)][i]
            label=key+' '+str(i)
        elif key=='clothDark' and group=='Odoshi':
            rgb=(.395,.308,.177);label='Linen braid'
        elif key=='cord' and group=='Jingasa crest':
            rgb=(.66,.467,.216);label='Clan badge';rough,metal=.35,.48
        sig=label,tuple(rgb),rough,metal
        if sig in self.mats:return self.mats[sig]
        mat=bpy.data.materials.new('Retinue | '+label)
        self.mats[sig]=mat
        mat.use_nodes=True
        mat.diffuse_color=(*rgb,1);mat.metallic=metal;mat.roughness=rough
        nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
        shader=next(q for q in nodes if q.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value=(*rgb,1)
        shader.inputs['Roughness'].default_value=rough
        shader.inputs['Metallic'].default_value=metal
        if key=='Portrait | complexion':
            attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='Complexion';attr.location=(-440,130)
            link(attr.outputs['Color'],shader.inputs['Base Color'])
        if key in ('lacquer','Shino'):
            shader.inputs['Coat Weight'].default_value=.14
            shader.inputs['Coat Roughness'].default_value=.27
        if key in ('cloth','Kote silk','Trousers | hemp','Kote backing','linen'):
            shader.inputs['Sheen Weight'].default_value=.10
            coord=nodes.new('ShaderNodeTexCoord');coord.location=(-950,-90)
            noise=nodes.new('ShaderNodeTexNoise');noise.location=(-740,-90)
            noise.inputs['Scale'].default_value=208
            noise.inputs['Detail'].default_value=2.2
            bump=nodes.new('ShaderNodeBump');bump.location=(-400,-110)
            bump.inputs['Distance'].default_value=.00042
            bump.inputs['Strength'].default_value=.23
            link(coord.outputs['Object'],noise.inputs['Vector'])
            link(noise.outputs['Fac'],bump.inputs['Height'])
            link(bump.outputs['Normal'],shader.inputs['Normal'])
        return mat


# Shoulder and grip landmarks in the two source files, in full-size metres.
BS=V((.178,-.04,1.355)); BE=V((.449,-.121,1.382))
SS=V((-.164,.024,1.262)); SE=V((-.318,.170,1.076))
BF=V((1,-.142,.018)).normalized()
BU=Quaternion(BF,radians(11)) @ (Z-BF*BF.z).normalized()
BR=BF.cross(BU)
BG=V((-.073,-.1845,1.476))+BF*.798-BR*.0215-BU*.0525
BW=BG-BF*.076-BR*.025-BU*.027
# The source artist compressed the hand alone along the shaft of the bow.
HAND_WRIST=BW-BU*(.092*(BW-BG).dot(BU))
HAND_FRAME=frame(BU,HAND_WRIST-BG)
REF_HIP=V((.091,-.005,.875))
REF_KNEE=V((.235,-.034,.500))
REF_ANKLE=V((.319,.019,.143))


def hinge(a,b,first,second,hint):
    """Two-bone solve with the knee or elbow on the nominated side."""
    ab=b-a
    dist=ab.length
    axis=ab.normalized()
    projected=(dist*dist+first*first-second*second)/(2*dist)
    height=sqrt(max(.00001,first*first-projected*projected))
    result=a+axis*projected+height*(hint-axis*hint.dot(axis)).normalized()
    return result


def refl(p,side):
    return V((side*p.x,p.y,p.z))


class Marcher:
    """A small, independently editable figure. Coordinates are full size until parented."""
    def __init__(self,root,i,library,col):
        self.root=root;self.i=i;self.lib=library;self.col=col
        self.items=defaultdict(list)
        self.map_items=defaultdict(list)
        self.kind=[SPEAR,SPEAR,BOW,SPEAR,BOW][i]
        self.step=[1,1,-1,-1,-1][i]
        self.stride=[.177,.217,.172,.199,.204][i]
        self.push=[11.5,14.,8.,16.,13.][i]
        self.scale=[.520,.463,.443,.452,.457][i]
        self.offset=[-.010,-.018,-.003,-.014,-.011][i]
        self.lean=[.071,.085,.054,.069,.082][i]
        self.twist=[-9.,7.5,1.8,-3.5,-6.5][i]
        self.headturn=[6.5,-1.,8.,-3.,-8.][i]
        self.pitch=[-3.,-4.,-2.,-4.5,-1.][i]
        self.hipturn=turn(-self.step*7.)
        self.chestturn=turn(self.twist)
        self.worldturn=turn(root.rotation_euler.z*180/pi)
        self.root.scale=(self.scale,)*3
        self.root.empty_display_size=.095
        self.root['Reference armour']=self.kind+'.blend'
        self.root['Scale from source']=self.scale
        self.root['Leading foot']='L' if self.step==1 else 'R'
        self.root['Reference hand']='yumi-ashigaru / Tenouchi'
        self.root['Forward tilt']=self.lean
        self.center=V((0,0,.055))

    def local(self,world):
        return self.worldturn.transposed()@(V(world)-self.root.location)/self.scale+self.center

    def add(self,src,section,transform,side='',flip=False):
        items=self.lib.geometry[src,section]
        assert items,(src,section)
        for label,lod,key,points,faces,sm,col in items:
            mat=self.lib.paint(src,key,self.i,label)
            verts=[transform(p)-self.center for p in points]
            faces=[t[::-1] for t in faces] if flip else faces
            self.items[(side+label,lod,src)].append((verts,faces,sm,mat,col))
        for label in set(item[0] for item in items):
            for key,points,faces in self.lib.map_geometry.get((src,section,label),()):
                vs=[transform(p)-self.center for p in points]
                fs=[tuple(reversed(t)) for t in faces] if flip else faces
                mat=self.lib.paint(src,key,self.i,label)
                self.map_items[side+label].append((vs,fs,mat))

    def finish(self):
        for (label,lod,src),chunks in self.items.items():
            vs,fs,ms,ids,shading,tints=[],[],[],[],[],[]
            for verts,faces,smooth,mat,attr in chunks:
                n=len(vs)
                fs.extend([tuple(k+n for k in f) for f in faces])
                vs.extend(verts);shading.extend(smooth)
                if mat not in ms:ms.append(mat)
                ids.extend([ms.index(mat)]*len(faces));tints.extend(attr)
            name=f'{self.i:02d} · {label}'
            me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs)
            for mat in ms:me.materials.append(mat)
            me.polygons.foreach_set('material_index',ids)
            me.polygons.foreach_set('use_smooth',shading)
            if tints:
                assert len(tints)==len(vs)
                layer=me.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT')
                layer.data.foreach_set('color',[v for t in tints for v in t])
            me.update()
            if label in ('Dō','Kusazuri','Upper breastplate','Jingasa') or label.endswith(('Sode','Forearm splints','Greave splints','Upper splints')):
                me.set_sharp_from_angle(angle=radians(42.))
            ob=bpy.data.objects.new(name,me);self.col.objects.link(ob)
            ob.parent=self.root
            ob['reference']=src
            ob['map ratio']=float(lod)
            if label in self.map_items:
                coords,faces,indices,mats=[],[],[],[]
                for verts,polys,mat in self.map_items[label]:
                    n=len(coords);coords.extend(verts)
                    if mat not in mats:mats.append(mat)
                    faces.extend(tuple(n+j for j in poly) for poly in polys)
                    indices.extend([mats.index(mat)]*len(polys))
                proxy=bpy.data.meshes.new('Map · '+name)
                proxy.from_pydata(coords,[],faces)
                for mat in mats:proxy.materials.append(mat)
                proxy.polygons.foreach_set('material_index',indices)
                proxy.polygons.foreach_set('use_smooth',[True]*len(faces))
                proxy.update()
                proxy.set_sharp_from_angle(angle=radians(52.))
                ob['map mesh']=proxy

    def spine(self,p):
        t=clamp((p.z-.955)/.402)
        rot=turn(-self.step*7*(1-t)+self.twist*t)
        return rot@p+V((0,-self.lean*(p.z-.94),self.offset))

    def torso(self):
        spear=self.kind==SPEAR
        def torso_fit(p):
            if spear:
                z=(p.z-.085)/.952
                # Undo the spear's combat lean and its 24 to 34 degree twist.
                q=V((p.x/.938,(p.y+.007)/.942+.211*(z-.81),z))
                q=turn(24+10*clamp((z-.815)/.42)) @ q
                q.x*=.889;q.y*=.902;q.z=.957+(z-.892)*1.007
            else:
                t=clamp((p.z-.972)/.381)
                q=turn(.117*t*180/pi)@(p+Y*(.016*t))
            return self.spine(q)
        self.add(self.kind,'chest',torso_fit)
        self.add(BOW,'neck',lambda p:self.spine(p+Y*.016))

        def moving_skirt(p):
            if spear:
                # The yari figure's eight tassets flare over his left thigh.
                # Relax the fighting stance while retaining the raised leading edge.
                q=V((p.x/.95,(p.y+.004)/.955,(p.z-.081)/.956))
                t=clamp((.871-q.z)/.285)
                q.x=(q.x-.013*t)*.9
                q.y=(q.y+.014)*(.87-.16*t*clamp(-q.y*8))
                q.z=.935+(.871-q.z)*(-.94)
                q=refl(q,self.step)
            else:
                q=p.copy()
                t=clamp((.937-p.z)/.27)
                c=clamp(.54-(p.y/.17)*.61)
                lead=clamp(.55+self.step*p.x/.32)
                q.y-=.102*t*c*(.26+.74*lead)
                q.z+=.028*t*lead*c
            # Extra room for the forward knee and the back of the trailing thigh.
            q.y+=t*(.021*clamp(6*q.y)-.007*clamp(-6*q.y))
            return self.hipturn@q+Z*self.offset
        self.add(self.kind,'skirt',moving_skirt,flip=spear and self.step<0)

    def portrait(self):
        spear=self.kind==SPEAR
        pivot=V((.012,-.158,1.378)) if spear else V((-.002,-.074,1.431))
        source=turn(23 if spear else 73)@turn(1. if spear else 1.4,'X')
        head=turn(self.headturn)@turn(self.pitch,'X')@turn([1.,-.5,1.3,-.8,.8][self.i],'Y')
        chin=self.spine(V((0,-.050,1.43)))
        fit=lambda p:chin+head@(source.transposed()@(p-pivot))
        self.add(self.kind,'head',fit)
        if spear:
            self.add(SPEAR,'hat',fit)
        else:
            # This hat was tipped for a bowstring and does not share the head pivot.
            center=V((-.006,-.015,1.573))
            def align_hat(p):
                q=p-center
                q.z-=.126*q.x-.074*q.y
                q.z-=.081*q.y
                return chin+head@(q+V((0,.001,.127)))
            self.add(BOW,'hat',align_hat)
        if self.i==0:
            # Project the four small gilt lozenges onto the original conical shell.
            shell=next(chunks[0] for (label,lod,src),chunks in self.items.items() if label=='Jingasa')
            hat=BVHTree.FromPolygons(shell[0],shell[1])
            pts=[];faces=[]
            for x,u in ((0,.082),(-.016,.098),(.016,.098),(0,.114)):
                for dx,du in ((-.014,0),(0,.013),(.014,0),(0,-.013)):
                    a=x+dx; r=.195-u-du+.043
                    above=chin+head@V((a,-sqrt(r*r-a*a),.37))-self.center
                    surface=hat.ray_cast(above,head@(-Z))[0]
                    assert surface is not None
                    pts.append(surface+head@Z*.0018)
                pts.extend(v-head@Z*.006 for v in pts[-4:])
                j=len(pts)-8
                faces.extend([(j,j+3,j+2,j+1),(j+4,j+5,j+6,j+7)])
                faces.extend((j+k,j+(k+1)%4,j+4+(k+1)%4,j+4+k) for k in range(4))
            badge=self.lib.paint(SPEAR,'cord',0,'Jingasa crest')
            self.items['Jingasa crest',1.,SPEAR].append((pts,faces,[False]*len(faces),badge,[]))

    def leg(self,side):
        leading=side==self.step
        tag='L | ' if side==1 else 'R | '
        spear=self.kind==SPEAR
        hip=self.hipturn@V((.091*side,0,.876+self.offset))
        ref=V((.189,-.247,.1602)) if spear else REF_ANKLE
        ref_knee=V((.201,-.317,.537)) if spear else REF_KNEE
        old_yaw=8.616 if spear else 33
        yaw=turn(6.5 if leading else 10.0)
        roll=turn([-3,-5,0,-2,-4][self.i] if leading else self.push,'X')
        foot_frame=yaw @ roll @ turn(-old_yaw)
        def shoe_frame(p):return foot_frame@(p-ref)
        shoe=self.lib.geometry[self.kind,'foot']
        floor=min(shoe_frame(p).z for name,_,_,pts,*__ in shoe if name=='Tabi and waraji' for p in pts)
        ankle=V((side*(.105 if leading else .116),self.stride*(-1 if leading else 1),-floor+.055))
        knee=hinge(hip,ankle,.396,.379,V((.115*side,-1,0)))
        self.root[tag+'knee']=tuple(knee-self.center)
        self.add(self.kind,'foot',lambda p:ankle+refl(shoe_frame(p),side),tag,side<0)
        shin=limb(refl(ankle,side),refl(knee,side),yaw@(-Y),ref,ref_knee,turn(old_yaw)@(-Y),.946 if spear else 1.)
        self.add(self.kind,'shin',lambda p:refl(shin(p),side),tag,side<0)
        def trousers(p):
            t=clamp((p.z-.5)/.375)
            lower=clamp((.48-p.z)/.021)*.16
            prev=REF_KNEE.lerp(REF_HIP,t).lerp(REF_ANKLE,lower)
            current=knee.lerp(hip,t).lerp(ankle,lower)
            d=p-prev
            d.x*=1.075 if spear else 1.
            q=current+refl(d,side)
            f=clamp((.94-q.z)/.276)
            fit=clamp((q.z-.593)/.074)
            if fit:
                h=self.hipturn.transposed()@q
                r=sqrt((h.x/(.145+.109*f))**2+(h.y/(.107+.083*f+.039*f*clamp(-h.y*8)))**2)
                if r>1:
                    factor=1+fit*(1/r-1);q.x*=factor;q.y*=factor
            return q
        self.add(BOW,'pants',trousers,tag,side<0)


    @staticmethod
    def hand_pose(axis,back,side,expand):
        """Use the bow hand's thumb axis, knuckle order, wrist cuff and finger curl.

        Adapt the inside of the grip to hemp or bamboo while retaining the
        finger thickness of the bow hand.
        """
        hand=frame(axis,back) @ Matrix.Diagonal((1.,1.,float(side)))
        def grip(p):
            u=HAND_FRAME.transposed()@(p-BG)
            rad=sqrt(u.y*u.y+u.z*u.z)
            falloff=1.-.32*clamp((rad-.047)/.056)
            factor=1.+expand*falloff/max(.017,rad)
            u.y*=factor;u.z*=factor
            return hand@u
        return grip

    def arm(self,side,grasp):
        tag='L | ' if side==1 else 'R | '
        spear=self.kind==SPEAR
        shoulder=self.spine(V(((.189 if spear else .177)*side,0,1.323 if spear else 1.335)))
        point,up,radius=grasp
        center=self.local(point)
        axis=self.worldturn.transposed()@up.normalized()
        delta=radius/self.scale-.0201
        high=center.z>1.2
        hint=V((side*(.86 if high else 1.48),.34,-1.29))
        if not self.i:hint=V((side*(1.45 if high else .99),.24,-1.25))
        elbow=shoulder+V((side*.115,-.009,-.268))
        for _ in range(12):
            grip=self.hand_pose(axis,elbow-center,side,delta)
            wrist=center+grip(HAND_WRIST)
            elbow=hinge(shoulder,wrist,.296,.247,hint)
        self.root[tag+'contact']=tuple(point)
        self.root[tag+'elbow']=tuple(elbow-self.center)
        self.root[tag+'shoulder']=tuple(shoulder-self.center)
        self.root[tag+'wrist']=tuple(wrist-self.center)
        a=(elbow-shoulder).normalized();b=(wrist-elbow).normalized()
        outer=V((side,-.16,.04))
        if spear:
            source_s,source_e,normal,mirror,width=SS,SE,V((-.0847,-.0153,-.020)),-side,.91
        else:
            upperdir=(BE-BS).normalized()
            ref=Quaternion(upperdir,.59)@(Z-upperdir*upperdir.z).normalized()
            source_s,source_e,normal,mirror,width=BS,BE,ref,side,1.
        transform=limb(refl(shoulder,mirror),refl(elbow,mirror),refl(outer,mirror),source_s,source_e,normal,width)
        def upper(p):
            q=refl(transform(p),mirror)
            # The light sleeve tucks under the darker, continuous elbow gusset.
            length=(q-elbow).dot(a)
            cuff=clamp((length+.080)/.048)
            q-=cuff*.25*(q-elbow-length*a)
            q-=a*.85*max(0.,length+.018)
            return q
        self.add(self.kind,'upper',upper,tag,mirror<0)
        gusset=limb(elbow,elbow+a*.94,X*side,SE,SE+(SE-SS).normalized(),-X,.836)
        self.add(SPEAR,'elbow',gusset,tag)
        tip=(a-b+V((side*.24,.06,0))).normalized()
        cap=limb(elbow+tip*.009,elbow+tip*1.17,outer,BE,BE+V((0,.75,-.66)).normalized(),X,1.00)
        self.add(BOW,'cap',cap,tag)
        forearm=limb(elbow,wrist,outer+V((0,-.53,.08)),BE,BW,V((0,-.89,.56)),1.025)
        self.add(BOW,'lower',forearm,tag)
        self.add(BOW,'hand',lambda p:center+grip(p),tag,side<0)
        # A wrap at the cuff bridges the difference between the bow's original
        # hand angle and a new line of pull. It follows the forearm at its seam.
        wrap=limb(wrist,wrist+b,outer,HAND_WRIST,HAND_WRIST+(BW-BE).normalized(),BR,1.14)
        self.add(BOW,'wrap',wrap,tag)
        print(self.i,tag,'grasp' if grasp else 'free','shoulder/elbow/wrist',*(tuple(round(c,3) for c in q) for q in (shoulder,elbow,wrist)),
              'lengths',round((shoulder-elbow).length,3),round((elbow-wrist).length,3),
              'angle',round((-a).angle(b)*180/pi,2),flush=True)


def rope_point(rope,j):
    return rope.matrix_world @ (sum((rope.data.vertices[j*10+k].co for k in range(10)),V())*.1)


def pole(z):
    return V((-.101-.038*(z-.30),-.155+.039*(z-.30),z))


def rope_tube(ob,points,radii,sides,reference):
    """Re-tube the line including both hands. Preserve its object and rope material."""
    vs=[];fs=[]
    for i,p in enumerate(points):
        axis=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        u=(reference-reference.dot(axis)*axis).normalized();v=axis.cross(u)
        for j in range(sides):
            a=2*pi*j/sides
            vs.append(p+radii[i]*(u*cos(a)+v*sin(a)))
            if i:
                j0=(i-1)*sides+j;j1=(i-1)*sides+(j+1)%sides
                fs.append((j0,j1,j1+sides,j0+sides))
    fs.extend([tuple(reversed(range(sides))),tuple(range(len(vs)-sides,len(vs)))])
    me=ob.data;me.clear_geometry();me.from_pydata(vs,[],fs)
    for f in me.polygons:f.use_smooth=len(f.vertices)==4
    me.update()


def hermite(a,b,ta,tb,t):
    s=1-t
    return s*s*(1+2*t)*a+s*s*t*ta+t*t*(1+2*s)*b-t*t*s*tb


def two_hands(scene,figure,rope):
    """The taut upper run ends in a two-handed pull, then a short hanging tail.

    Ring 116 and ring 128 locate the centres of the upper and lower fists. The
    original four hitches remain on the ferrule. The rope is regenerated from
    those points, so re-fitting this file does not accumulate deformation.
    """
    i=figure.i
    side,cross,reach,high,drop,pull,tuck,tail=[None,
        (-1,.130,.472,1.257,.198,.064,.051,.262),
        (-1,.146,.418,1.353,.254,.098,.033,.229),
        ( 1,.150,.415,1.260,.202,.067,.021,.247),
        ( 1,.142,.455,1.321,.244,.074,.048,.269)][i]
    def to_world(p):return figure.root.location+figure.worldturn@(p-figure.center)*figure.scale
    top=to_world(V((side*cross,-reach,high)))
    low=to_world(V((side*(cross-pull),-reach+tuck,high-drop)))
    start=V(rope['anchored at'])
    prefix=f'Guy {i} | '
    # Derive the new lead from the existing knot's exact direction of release.
    exit_mesh=scene.objects[prefix+'pole hitch exit']
    end=sum((exit_mesh.data.vertices[24+j].co for j in range(8)),V())/8
    assert (start-rope_point(rope,0)).length<.0001
    run=top-start;run.z=0;run.normalize()
    across=run.cross(Z)
    sag=[0,.071,.082,.088,.063][i];phase=[0,.9,2.1,3.2,4.6][i]
    def runpoint(t):
        arc=sin(pi*t)
        return start.lerp(top,t)+arc*(run*.046-Z*sag+across*(.028*sin(pi*.71*t+phase)))
    leaving=runpoint(.014)-end
    lead=(runpoint(.999)-top).normalized()
    handle=(top-low).normalized()
    upper_axis=lead.lerp(handle,.46).normalized()
    lower_axis=handle.lerp(Z,.30).normalized()
    def main(t):
        if t<.042:
            # Meet the short exit above, including its last full ring.
            v=clamp((t-.014)/.028)
            return runpoint(t)-leaving*(1.-v*v*(3.-2.*v))*clamp(t/.014)
        if t<.964:return runpoint(t)
        a=runpoint(.964);length=(a-top).length
        return hermite(a,top,(runpoint(.965)-a).normalized()*length,-upper_axis*length,(t-.964)/.036)
    pts=[main(j/116) for j in range(117)]
    spacing=(low-top).length
    pts.extend(hermite(top,low,-upper_axis*spacing,-lower_axis*spacing,j/12) for j in range(1,13))
    hang=tail*figure.scale
    tip=low-(lower_axis*.33+Z*.67)*hang+figure.worldturn@V((.002*side,-.006,0))
    pts.extend(hermite(low,tip,-lower_axis*hang,-Z*hang,j/14) for j in range(1,15))
    radii=[.00845]*len(pts)
    radii[-4:]=[.0083,.0080,.0075,.0071]
    rope_tube(rope,pts,radii,10,across)
    rope['grip center']=tuple(top);rope['lower grip center']=tuple(low)
    rope['upper hand']='L' if side==1 else 'R';rope['lower hand']='R' if side==1 else 'L'
    rope['contact rings']=(116,128)
    dense=[main(j/348) for j in range(349)]
    for label,sign,r in [('raised fibre',1,.00156),('shadow fibre',-1,.00137)]:
        ply=[]
        for j,p in enumerate(dense):
            a=j*.76+phase
            axis=(dense[min(348,j+1)]-dense[max(0,j-1)]).normalized()
            u=(across-across.dot(axis)*axis).normalized();v=axis.cross(u)
            ply.append(p+sign*.0071*(u*cos(a)+v*sin(a)))
        rope_tube(scene.objects[prefix+label],ply,[r]*len(ply),5,across)
    # Tightly bound end keeps the tail legible against the skirt.
    tie=bpy.data.objects.get(prefix+'tail whipping')
    if not tie:
        tie=bpy.data.objects.new(prefix+'tail whipping',bpy.data.meshes.new(prefix+'tail whipping'))
        scene.collection.children['03 | Guy ropes'].objects.link(tie)
        tie.data.materials.append(bpy.data.materials['Takeda | Rope fibres in shadow'])
    rope_tube(tie,[tip+Z*t for t in (.003,.004,.006,.009,.011,.013,.014)],
              [.0080,.0088,.0092,.0088,.0093,.0088,.0077],10,across)
    return {side:(top,upper_axis,.00845),-side:(low,lower_axis,.00845)}


def fit_company(scene,refdir):
    if not bpy.app.background:raise RuntimeError('Run the build in a separate Blender background process.')
    col=scene.collection.children['04 | Marchers']
    people=sorted([o for o in col.all_objects if o.type=='EMPTY'],key=lambda o:o.name)
    assert len(people)==5 and people[0].name.startswith('00 | Standard')
    library=Library(Path(refdir))
    old=[o for o in col.all_objects if o.type=='MESH' and o.parent in people]
    oldmeshes={o.data for o in old}|{o['map mesh'] for o in old if 'map mesh' in o}
    oldmats={m for o in old for m in o.data.materials if m}
    bpy.data.batch_remove(ids=old)
    bpy.data.batch_remove(ids=[m for m in oldmeshes if not m.users])
    bpy.data.batch_remove(ids=[m for m in oldmats if not m.users])
    people[0].location.x=-.031
    people[0].location.y=.056
    people[1].location.y=-.716
    for i,root in enumerate(people):
        figure=Marcher(root,i,library,col)
        figure.torso();figure.portrait()
        hands={}
        if i:
            rope=scene.objects[f'Guy {i} | main flax rope']
            assert rope['held by']==root.name
            hands=two_hands(scene,figure,rope)
        else:
            up=(pole(1.15)-pole(.4)).normalized()
            hands={1:(pole(.786),up,.0239),-1:(pole(.632),up,.0244)}
        for side in (1,-1):
            figure.leg(side)
            figure.arm(side,hands[side])
        figure.finish()
    scene['guide pose revision']='Ashigaru / double-handed pulls, fitted rope grips and independent elbow bends'
    scene['marcher sources']='ashigaru.blend + yumi-ashigaru.blend'
    bpy.context.view_layer.update()
    print('COMPANY',len(col.all_objects),'objects',sum(len(o.data.loop_triangles) for o in col.all_objects if o.type=='MESH'),'triangles',flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    target=Path(args[0]).resolve()
    refs=Path(args[1]).resolve() if len(args)>1 else Path(__file__).resolve().parents[1]
    sc=bpy.context.scene
    assert sc.get('flag clearance refined') and sc.objects.get('Sashimono | gold text on woven silk')
    assert target!=Path(bpy.data.filepath).resolve(),'Provide a separate destination for the fitted figure study.'
    fit_company(sc,refs)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
