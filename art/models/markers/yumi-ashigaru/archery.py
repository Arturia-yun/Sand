"""Asymmetrical laminated yumi at full draw and three-fletched bamboo ya. Metres."""
from kit import *

Z=V((0,0,1))
F=V((1,-.142,.018)).normalized()
U=Quaternion(F,radians(11)) @ (Z-F*F.z).normalized()
R=F.cross(U)
NOCK=V((-.073,-.1845,1.476))
DRAW=.798
GRIP=NOCK+F*DRAW-R*.0215-U*.0525

from curve import drawn
OFFSET,LOWER,UPPER=drawn(DRAW)
def bow_profile():
    return [GRIP+F*x+U*h for x,h in OFFSET]

def colours():
    for row in [('Shunkei','6e3a26',.46,.07),('Bamboo','844831',.55),('Horn','28211f',.41),('Rattan','c89b5c',.57),('Reed','70442a',.55),('Rawhide','9c6a3d',.7),('Tsuru','ae9574',.64),('Ya','ad773e',.47),('Hawk','4a3a2d',.76),('Quill','decfb2',.72),('Flight','9d886d',.69),('Blood silk','732918',.62),('Draw leather','886038',.79),('Deerskin','be9760',.78)]: paint(*row)

def yumi():
    path=bow_profile()
    t=[-LOWER]
    for a,b in zip(path,path[1:]):t.append(t[-1]+(b-a).length)
    def sample(h):
        i=next((j for j in range(len(t)-1) if t[j+1]>=h),len(t)-2)
        q=(h-t[i])/(t[i+1]-t[i]); a=path[i]; b=path[i+1]
        along=(b-a).normalized()
        old=(a-path[i-1]).normalized() if i else along
        new=(path[i+2]-b).normalized() if i+2<len(path) else along
        axis=((old+along)*(1-q)+(along+new)*q).normalized()
        front=axis.cross(R).normalized()
        v=abs(h)/(LOWER if h<0 else UPPER)
        raise_grip=exp(-((h+.014)/.105)**6)
        w=.0107-.0032*v+.0037*raise_grip; d=.0101-.0030*v+.0060*raise_grip
        return a.lerp(b,q),front,w,d
    def ring(h,extra=0):
        a,f,w,d=sample(h)
        return [a+f*(d+extra)*copysign(abs(cos(k*tau/16))**.50,cos(k*tau/16))-R*(w+extra)*copysign(abs(sin(k*tau/16))**.50,sin(k*tau/16)) for k in range(16)]
    surface('Yumi | urushi and bamboo',[ring(h) for h in t],'Shunkei',caps=True)
    for side in (-1,1):
        for j in (-1,1):
            pts=[]
            for h in t:
                a,f,w,d=sample(h); pts.append(a+side*R*w*.987+f*d*j*.50)
            tube('Yumi | bamboo lamination',pts,.00039,'Bamboo',5)
    def binding(name,h,length,pad,mat,thread=False):
        n=max(2,int(length/.009)+1)
        rows=[ring(h+length*k/n,pad) for k in range(n+1)]
        surface(name,rows,mat,caps=True)
        if thread:
            cnt=max(2,round(length/.0043))
            for j in range(cnt):
                x=h+(j+.47)*length/cnt
                loop('Maki | winding',ring(x,pad+.0001),.00068,'Reed' if j%3==0 else 'Rattan',5)
    # Fine, almost black bindings run in two groups, as in the supplied side view.
    for h in [-.805,-.701,-.615,-.543,-.474,-.405,-.338,-.27,-.209,-.148,
              .314,.371,.428,.485,.542,.602,.666,.732,.8,.866,.936,1.001,1.066,1.132,1.205,1.292]:
        binding('Maki | black underwrap',h,.012,.00095,'Horn')
        binding('Maki | winding',h+.004,.002,.0012,'leather')
    for h in (-LOWER+.015,UPPER-.076):
        binding('Maki | plain tip wrap',h,.061,.0012,'wrap')
        for j in range(6):binding('Maki | winding',h+j*.009,.002,.00135,'leather')
    binding('Nigiri | leather grip',-.093,.153,.0019,'leather')
    for i in range(12):binding('Nigiri | grip turn',-.083+i*.0118,.0107,.0028,'wrap')
    for h in (-.094,.054):binding('Nigiri | lock',h,.007,.0029,'leather')
    ce=[]
    for h,sgn in [(-LOWER,1),(UPPER,-1)]:
        binding('Hazu | horn cap',h if sgn>0 else h-.029,.029,.0016,'Horn')
        a,f,w,d=sample(h+sgn*.020)
        for j in range(3):loop('Tsuru | hitch',ring(h+sgn*(.017+j*.003),.0026),.00136,'Tsuru',6)
        ce.append(a-f*(d+.003))
    for side,c in enumerate(ce):
        tube('Tsuru | string',[c,NOCK],.00124,'Tsuru',10)
        v=(c-NOCK).normalized()
        tube('Tsuru | serving',[NOCK,NOCK+v*(.105 if not side else .053)],.0023,'Reed',9)
        tube('Tsuru | end serving',[c,c-v*.055],.0021,'Reed',8)
    print('Yumi arc',t[-1]-t[0], 'm, tip anchors',ce, 'grip',GRIP,'nock',NOCK)

def arrow(nock,direction,length,variant=0):
    o=V(nock); f=V(direction).normalized()
    u,v=basis(f,(0,0,1) if abs(f.z)<.95 else (0,1,0))
    def a(t):return o+f*t
    def stripe(name,x,y,r,mat,n=10):tube('Ya | '+name,[a(x),a(y)],r,mat,n)
    stripe('shaft',.007,length-.046,[.0048,.0051],'Ya',12)
    for x in (.244,.495,.717):stripe('node',x,x+.0031,.00527,'Reed')
    stripe('nock',.002,.022,[.0057,.005],'Quill')
    for s in (-1,1):tube('Ya | nock lip',[a(-.004)+v*s*.0037,a(.009)+v*s*.0031],[.0019,.0029],'Quill',7)
    for x,y in ((.022,.038),(.178,.198),(length-.092,length-.057)):
        stripe('silk',x,y,.0054,'Horn',10)
        for z in (x+.001,y-.003):stripe('winding',z,z+.0022,.0058,'Blood silk' if x<.1 else 'Rattan')
    for i in range(3):
        b=i*tau/3+variant*.367+.19
        def vane(t,h):
            theta=b+.093*t
            w=.0136*min(1,max(0,20*t),max(0,5*(1-t)))*(.95-.42*t+.12*sin(pi*t))
            return a(.036+.144*t-.005*h)+(.0041+h*w)*(u*cos(theta)+v*sin(theta))
        for j,(x,y) in enumerate(zip([0,.054,.22,.32,.49,.60,.74,.85],[.054,.22,.32,.49,.60,.74,.85,1])):
            rows=[[vane(x+(y-x)*k/3,h) for h in (0,.5,1)] for k in range(4)]
            surface('Ya | barred hawk fletch',rows,('Flight','Quill','Hawk','Quill','Hawk','Quill','Flight','Quill')[j],close=False)
        tube('Ya | quill',[vane(k/8,.05) for k in range(9)],.00105,'Quill',5)
    stripe('tang',length-.058,length-.037,.005,'iron')
    rows=[(-.045,.0049,.004),(-.037,.012,.005),(-.029,.0114,.006),(-.006,.0035,.002),(0,.00018,.00015)]
    edges=[(1,0),(.72,.46),(0,1),(-.72,.46),(-1,0),(-.72,-.46),(0,-1),(.72,-.46),(1,0)]
    for k,m in enumerate(('blade','steel','iron','blade','blade','steel','iron','blade')):
        surface('Yanone | forged bevel',[[a(length+t)+w*x*u+h*y*v for x,y in edges[k:k+2]] for t,w,h in rows],m,close=False,smooth=False)
