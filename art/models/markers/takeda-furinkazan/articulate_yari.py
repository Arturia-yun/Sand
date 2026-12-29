"""Articulate the complete source meshes without reducing their detail."""
import bpy,math,json
from mathutils import Vector as V,Matrix,Quaternion
Z=V((0,0,1));X=V((1,0,0))
D=V((.363,-.59,.269)).normalized();A=V((-.297,-.075,.945))

def clamp(x):return max(0,min(1,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def frame(d,ref):
 d=d.normalized();u=(V(ref)-d*d.dot(V(ref))).normalized();return u,d.cross(u)

def source_arm(side):
 upper=side=='L';origin=A+D*(.659 if upper else .042)
 e=V((.239,-.390,1.079) if upper else (-.318,.170,1.076))
 s=V((.156,-.193,1.266) if upper else (-.164,.024,1.262))
 back=V((.077,-.375,-.926) if upper else (-.825,-.289,.479));z=frame(D,back)[0];y=z.cross(D)*(1 if upper else -1)
 a,b,c=(-24,-72,31.6) if upper else (-41.5,-67,31.2)
 w=origin+(D*a+y*b+z*c)*.001
 return s,e,w,origin

def align_twist(old_axis,new_axis,qref):
 q=old_axis.rotation_difference(new_axis);axis=new_axis.normalized();ref=frame(old_axis,Z)[0]
 aa=q@ref;bb=qref@ref;aa=(aa-axis*aa.dot(axis)).normalized();bb=(bb-axis*bb.dot(axis)).normalized()
 turn=math.atan2(axis.dot(aa.cross(bb)),aa.dot(bb));return Quaternion(axis,turn)@q

def arm_solution(side,grip,axis):
 s,e,w,origin=source_arm(side);sgn=1 if side=='L' else -1
 q0=D.rotation_difference(axis);off=q0@(w-origin)
 radial=(off-axis*off.dot(axis)).normalized();want=V((sgn,.28,0));want=(want-axis*want.dot(axis)).normalized()
 phi=math.atan2(axis.dot(radial.cross(want)),radial.dot(want));qh=Quaternion(axis,phi)@q0
 wt=grip+qh@(w-origin);l1=(e-s).length;l2=(w-e).length;to=wt-s;dist=to.length
 assert abs(l1-l2)<dist<l1+l2,(side,dist,l1+l2)
 u=to.normalized();along=(l1*l1-l2*l2+dist*dist)/(2*dist);r=math.sqrt(max(0,l1*l1-along*along))
 pole=V((sgn*.88,.30,-.56));out=(pole-u*pole.dot(u)).normalized();et=s+u*along+out*r
 qf=align_twist(w-e,wt-et,qh);qu=(e-s).rotation_difference(et-s)
 return {'S':s,'E':e,'W':w,'O':origin,'targetE':et,'targetW':wt,'upperQ':qu,'lowerQ':qf,'handQ':qh,'grip':grip,'axis':axis,'lengths':[l1,l2]}

def matrix_at(q,old,new):return Matrix.Translation(new)@q.to_matrix().to_4x4()@Matrix.Translation(-old)

def copy_deform(o,fn):
 o.data=o.data.copy()
 for v in o.data.vertices:v.co=fn(v.co)
 o.data.update();o['pose treatment']='Original mesh smoothly articulated, full topology retained'

def remake_sleeve(root,arms,side):
 import sys,copy
 from pathlib import Path
 source=SOURCE_LIBRARY
 sys.path.insert(0,str(source))
 import kit,pose,kote
 for mat in bpy.data.materials:
  key=mat.name.rsplit('.',1)[0] if mat.name.rsplit('.',1)[-1].isdigit() else mat.name
  if key not in kit.mats:kit.mats[key]=mat
 a=arms[side];old=pose.LEAD if side=='L' else pose.TRAIL;g=copy.copy(old)
 g.origin=a['grip'];g.elbow=a['targetE'];g.W=a['targetW'];g.Z=a['handQ']@old.Z;g.Y=a['handQ']@old.Y
 g.forward=(g.W-g.elbow).normalized();g.pole,g.lateral=kit.basis(g.forward,g.Z)
 kote.LEAD=g if side=='L' else pose.LEAD
 sleeve=kote.Sleeve(g,a['S'])
 kit.collection=root.users_collection[0]
 oldset=set(bpy.context.scene.objects);sleeve.textiles()
 new=[o for o in bpy.context.scene.objects if o not in oldset]
 oldparts=[o for o in root.children if o.get('source object','').startswith(side+' | ') and any(t in o['source object'].lower() for t in ('kosode sleeve','gusset seam','gusset stitch','kosode ridge','kote bed','sleeve piping','panel stitch','hem cord'))]
 bpy.data.batch_remove(ids=oldparts)
 for o in new:
  n=o.name;o.name=root.name[:2]+' | Complete Yari · '+n;o.parent=root;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix.Identity(4)
  o['source object']=n;o['source section']='04 · Kosode & kote';o['map ratio']=1.;o['pose treatment']='Same source sleeve construction at new joint landmarks, full textile detail'
  for j,m in enumerate(o.data.materials):
   clean=m.name.rsplit('.',1)[0] if m.name.rsplit('.',1)[-1].isdigit() else m.name
   if clean in bpy.data.materials:o.data.materials[j]=bpy.data.materials[clean]


def apply_pose(scene,source_library):
 global SOURCE_LIBRARY
 SOURCE_LIBRARY=source_library
 roots=sorted([o for o in scene.collection.children['04 | Marchers'].all_objects if o.type=='EMPTY'],key=lambda o:o.name)
 reports=[]
 for i,root in enumerate(roots[1:],1):
  upper_side='R' if i in (1,2) else 'L';sgn=1 if upper_side=='L' else -1
  top=V((sgn*.17,-.355,1.285+[0,.0,.015,-.025,.008][i]))
  rope=scene.objects[f'Guy {i} | main flax rope']
  anchor=root.matrix_world.inverted()@V(rope['anchored at'])
  axis=(anchor-top).normalized()
  low=top-axis*(.180+[0,.0,.012,-.007,.005][i])
  targets={upper_side:top,('R' if upper_side=='L' else 'L'):low}
  arms={side:arm_solution(side,targets[side],axis) for side in ('L','R')}
  phase=1 if i in (1,4) else -1
  legdata={}
  for side in ('L','R'):
   ss=1 if side=='L' else -1
   e0=V((.170,-.238,.155) if ss==1 else (-.222,.253,.155));k0=V((.182,-.308,.513) if ss==1 else (-.255,.045,.460))
   # Apply the same vertical fit used by the owning source asset.
   e0.z=.055+(e0.z-.055)*1.052;k0.z=.055+(k0.z-.055)*1.052
   a1=V((ss*.111,(-.22 if ss*phase>0 else .19)+[0,0,.012,-.018,.018][i],e0.z))
   d=(k0-e0).length;horizontal=V((ss*.004,-.095 if ss*phase>0 else -.125,0))
   k1=a1+horizontal+Z*math.sqrt(d*d-horizontal.length_squared)
   qshin=(k0-e0).rotation_difference(k1-a1)
   f0=V((.15,-.99,0) if ss==1 else (-.85,-.50,0)).normalized();f1=V((ss*.045,-1,0)).normalized();qfoot=f0.rotation_difference(f1)
   legdata[side]=(e0,k0,a1,k1,qshin,qfoot)
  for o in root.children:
   n=o.get('source object','');side=n[:1]
   if side not in arms or not n.startswith(side+' | '):continue
   a=arms[side];q1=a['upperQ'];q2=a['lowerQ'];e=a['E'];et=a['targetE']
   label=n[4:].lower()
   is_hand=o.get('source section','').startswith('05')
   leg=o.get('source section','').startswith('01')
   if is_hand:
    o.matrix_basis=matrix_at(a['handQ'],a['O'],a['grip'])@o.matrix_basis;o['pose treatment']='Original complete hand and hand armour, rigid joint transform'
   elif leg:
    e0,k0,a1,k1,qs,qf=legdata[side]
    if any(t in label for t in ('tabi','straw','braided','rolled selvage','split toe')):
     o.matrix_basis=matrix_at(qf,e0,a1)@o.matrix_basis
    elif 'trouser' in label:
     delta=k1-k0
     def pants(p):
      p=p.copy();weight=1-smooth((p.z-k0.z-.014)/.285);return p+delta*weight
     copy_deform(o,pants)
    else:
     # Soft ankle connection accommodates the foot's forward heading.
     def shin(p):
      return a1+qs@(p-e0)
     copy_deform(o,shin)
   elif any(t in label for t in ('sode','upper shino','upper pin','upper ridge','upper side tack')):
    o.matrix_basis=matrix_at(q1,e,et)@o.matrix_basis
   elif any(t in label for t in ('forearm shino','forearm pin','forearm ridge','forearm side tack')):
    o.matrix_basis=matrix_at(q2,e,et)@o.matrix_basis
   else:
    bisector=((e-a['S']).normalized()+(a['W']-e).normalized()).normalized()
    def bend(p):
     weight=smooth(((p-e).dot(bisector)+.070)/.140);q=q1.slerp(q2,weight);result=et+q@(p-e)
     fore=(a['W']-e).normalized();near=smooth((.115-(p-a['W']).length)/.075)
     if near:
      qw=q2.slerp(a['handQ'],near);result=a['targetW']+qw@(p-a['W'])
     return result
    copy_deform(o,bend)
  remake_sleeve(root,arms,'L');remake_sleeve(root,arms,'R')
  root['L | local grip']=tuple(arms['L']['grip']);root['R | local grip']=tuple(arms['R']['grip'])
  root['upper grip hand']=upper_side;root['pull axis local']=tuple(axis)
  root['pose revision']='Two hands aligned with the anchor under tension, lowered elbows and staggered marching feet'
  reports.append({'root':root.name,'upper_hand':upper_side,'arms':{side:{'shoulder':list(a['S']),'elbow':list(a['targetE']),'wrist':list(a['targetW']),'grip':list(a['grip']),'lengths':a['lengths']} for side,a in arms.items()},'legs':{side:{'ankle':list(v[2]),'knee':list(v[3])} for side,v in legdata.items()}})
 bpy.context.view_layer.update();return reports
