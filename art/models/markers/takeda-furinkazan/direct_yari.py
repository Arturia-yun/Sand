"""Copy four complete Yari Ashigaru figures at uniform scale and refit the ropes."""
from pathlib import Path
import bpy, hashlib, json, math, array
from mathutils import Matrix, Vector as V
A=V((-.297,-.075,.945))
D=V((.363,-.59,.269)).normalized()
FRONT=A+D*.659
REAR=A+D*.042
SOURCE_GROUND=.055

def tube(ob,points,radii,sides,ref):
    verts=[];faces=[]
    for i,p in enumerate(points):
        axis=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        u=ref-ref.dot(axis)*axis
        if u.length<1e-6:u=V((1,0,0))-axis.x*axis
        u.normalize();v=axis.cross(u)
        for j in range(sides):
            t=j*math.tau/sides;verts.append(p+radii[i]*(u*math.cos(t)+v*math.sin(t)))
            if i:
                a=(i-1)*sides+j;b=(i-1)*sides+(j+1)%sides
                faces.append((a,b,b+sides,a+sides))
    faces += [tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))]
    ob.data.clear_geometry();ob.data.from_pydata(verts,[],faces);ob.data.update()
    for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4

def fingerprint(scene):
    allowed=scene.collection.children['03 | Guy ropes']
    col=scene.collection.children['04 | Marchers']
    guides={o for o in col.all_objects if o.type=='EMPTY' and o.name[:2] in ('01','02','03','04')}
    def mutable(o):
        if o.name in allowed.all_objects:return True
        p=o
        while p:
            if p in guides:return True
            p=p.parent
        return False
    h=hashlib.sha256()
    for o in sorted((q for q in scene.objects if not mutable(q)),key=lambda q:q.name):
        h.update(repr((o.name,tuple(tuple(v) for v in o.matrix_world),o.parent.name if o.parent else None,o.hide_render)).encode())
        if o.type=='MESH':
            co=array.array('f',[0.])*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',co);h.update(co.tobytes())
            h.update(repr([(p.vertices[:],p.material_index) for p in o.data.polygons]).encode())
            h.update(repr([m.name if m else None for m in o.data.materials]).encode())
    return h.hexdigest()

def refit_rope(scene,root,i):
    rope=scene.objects[f'Guy {i} | main flax rope'];pre=f'Guy {i} | '
    upper=root.get('upper grip hand','L');lower='R' if upper=='L' else 'L'
    top=root.matrix_world@V(root[upper+' | local grip']);low=root.matrix_world@V(root[lower+' | local grip'])
    d=(top-low).normalized();start=V(rope['anchored at']);radius=.0185*root.scale.x
    span=(top-start).length
    sag=min(.014,span*.004)
    def main(t):
        # The taut span has one small gravity deflection. Its endpoint
        # tangents follow the anchor-to-hand axis without inherited bends.
        return start.lerp(top,t)-V((0,0,sag*16*t*t*(1-t)*(1-t)))
    pts=[main(j/116) for j in range(117)]
    pts += [top.lerp(low,j/12) for j in range(1,13)]
    # The free end releases from the lower hand and settles toward gravity.
    tail_length=.30*root.scale.x
    tip=low-d*tail_length*.18-V((0,0,tail_length*.90))
    for j in range(1,19):
        t=j/18;u=1-t
        pts.append(low*u**3+(low-d*tail_length*.34)*3*u*u*t+(tip+V((0,0,tail_length*.33)))*3*u*t*t+tip*t**3)
    ref=d.cross(V((0,0,1))).normalized()
    rs=[radius]*len(pts);rs[-4:]=[radius*.98,radius*.96,radius*.92,radius*.87]
    tube(rope,pts,rs,10,ref)
    rope['grip center']=tuple(top);rope['lower grip center']=tuple(low);rope['grip axis']=tuple(d)
    rope['upper hand']=upper;rope['lower hand']=lower;rope['contact rings']=(116,128)
    rope['grip radius']=radius;rope['map ratio']=.62;root[upper+' | contact']=tuple(top);root[lower+' | contact']=tuple(low)
    rope['path revision']='Taut anchor-aligned span with a single small gravity deflection and a hanging free end'
    rope['gravity sag']=sag
    for label,sign,r in [('raised fibre',1,.00156),('shadow fibre',-1,.00137)]:
        dense=[pts[min(len(pts)-2,j//3)].lerp(pts[min(len(pts)-1,j//3+1)],(j%3)/3) for j in range((len(pts)-1)*3+1)];ply=[]
        for j,p in enumerate(dense):
            axis=(dense[min(len(dense)-1,j+1)]-dense[max(0,j-1)]).normalized()
            u=(ref-ref.dot(axis)*axis).normalized();v=axis.cross(u);a=j*.76+i*.9
            ply.append(p+sign*(radius-.00135)*(u*math.cos(a)+v*math.sin(a)))
        tube(scene.objects[pre+label],ply,[r]*len(ply),5,ref)
    tie=scene.objects[pre+'tail whipping']
    axis=(pts[-1]-pts[-3]).normalized()
    tube(tie,[tip-axis*t for t in (.003,.004,.006,.009,.011,.013,.014)],[radius*k for k in (.95,1.04,1.09,1.04,1.1,1.04,.91)],10,ref)
    return {'upper':list(top),'lower':list(low),'radius':radius}

def replace_guides(scene,source_path):
    source_path=Path(source_path).resolve();source_hash=hashlib.sha256(source_path.read_bytes()).hexdigest()
    before=fingerprint(scene);col=scene.collection.children['04 | Marchers']
    roots=sorted((o for o in col.all_objects if o.type=='EMPTY'),key=lambda o:o.name)
    assert len(roots)==5
    with bpy.data.libraries.load(str(source_path),link=False) as (src,dst):
        assert 'Ashigaru' in src.collections
        dst.collections=['Ashigaru']
    source=dst.collections[0];src=sorted([o for o in source.all_objects if o.type=='MESH'],key=lambda o:o.name)
    assert len(src)>1500
    originals={o:o.matrix_world.copy() for o in src}
    old=[]
    for root in roots[1:]:
        old.extend(list(root.children_recursive))
    oldmeshes={o.data for o in old if o.type=='MESH'}|{o['map mesh'] for o in old if 'map mesh' in o}
    bpy.data.batch_remove(ids=old)
    bpy.data.batch_remove(ids=[m for m in oldmeshes if not m.users])
    report=[]
    for i,root in enumerate(roots[1:],1):
        scale=root.scale.x;xy=root.location.xy.copy();turn=root.rotation_euler.z
        # A whole-character uniform transform. Meshes and modifiers are copied unchanged.
        root.matrix_world=Matrix.Translation((xy.x,xy.y,.1155-scale*SOURCE_GROUND))@Matrix.Rotation(turn,4,'Z')@Matrix.Scale(scale,4)
        for key in list(root.keys()):del root[key]
        root['role']='escort';root['Reference armour']='ashigaru.blend / complete current figure'
        root['Scale from source']=scale;root['direct source instance']=True;root['source sha256']=source_hash
        root['source object count']=len(src);root['source collection']='Ashigaru'
        for obj in src:
            copy=obj.copy();copy.name=f'{i:02} | Complete Yari · '+obj.name
            col.objects.link(copy);copy.parent=root;copy.matrix_parent_inverse=Matrix.Identity(4);copy.matrix_basis=originals[obj]
            copy['source object']=obj.name;copy['source section']=obj.users_collection[0].name;copy['map ratio']=1.0
            if 'map mesh' in copy:del copy['map mesh']
            copy.hide_render=False;copy.hide_viewport=False
        bpy.context.view_layer.update()
        grips={}
        report.append({'root':root.name,'scale':scale,'objects':len(src),'transform':list(root.location),'rotation_z':turn,'grips':grips})
    from articulate_yari import apply_pose
    poses=apply_pose(scene,source_path.parent)
    for i,root in enumerate(roots[1:],1):report[i-1]['grips']=refit_rope(scene,root,i)
    bpy.data.batch_remove(ids=list(source.all_objects))
    for c in list(source.children_recursive):
        if c.name in bpy.data.collections:bpy.data.collections.remove(c)
    if source.name in bpy.data.collections:bpy.data.collections.remove(source)
    bpy.context.view_layer.update()
    after=fingerprint(scene);assert before==after,'Protected geometry changed'
    scene['guide pose revision']='Four complete current Yari Ashigaru figures, uniformly scaled, articulated arms and marching legs, fitted two-hand ropes'
    scene['marcher sources']='Central bearer retained. Four guides copied from current ashigaru.blend, full-detail source armour and hands, articulated pose, refitted continuous source textiles.'
    scene['direct guide source sha256']=source_hash
    return {'source':str(source_path),'source_sha256':source_hash,'preserved_geometry_sha256':before,'guides':report,'poses':poses}
