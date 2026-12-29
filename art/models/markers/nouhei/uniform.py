"""Unarmoured kosode, wrapped sash, rolled sleeves and bare forearms."""
from kit import *
from takeyari import TRAIL,LEAD,AX

STANCE_ARMS=[(-1,(-.176,.003,1.247),(-.390,.108,1.025),(-.346,-.079,.877),TRAIL),
             ( 1,(.166,-.184,1.246),(.342,-.419,1.129),(.205,-.602,1.222),LEAD)]

def dye(m,hexcode):
    mat=mats[m]
    rgb=[int(hexcode[i:i+2],16)/255 for i in (0,2,4)]
    col=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]+[1.]
    mat.diffuse_color=col
    next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=col

def palette():
    for n,h in [('skin','995b3e'),('skinLit','c7845d'),('skinShade','86472f'),('cloth','425d6c'),('clothDark','273f4c'),('linen','cfbf9f'),('twill','817460'),('cord','9d8054'),('leather','472f22'),('iron','70685c')]:dye(n,h)
    for n,h in [('Indigo selvage','566e77'),('Mend','5a6c6e'),('Thread','bcad8b'),('Sash','836644'),('Bast','bf9a60'),('Sash shadow','664e36'),('Fustian','958665')]:paint(n,h,.78)
    paint('Tendon','ab6b4d',.61)

def frame(z,x,y):
    a=radians(-24-4*min(1,max(0,(z-.85)/.43)))
    cy=-.014-.205*abs(z-.867) if z<.867 else -.014-.187*(z-.867)
    return V((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)+cy,z))

def lerp_dims(rows,t):
    for p,q in zip(rows,rows[1:]):
        if t<=q[0]:
            k=max(0,(t-p[0])/(q[0]-p[0]));return [a+(b-a)*k for a,b in zip(p[1:],q[1:])]
    return rows[-1][1:]

def torso_coords(z,a,dr=0):
    w,h=lerp_dims([(.712,.218,.165),(.763,.208,.155),(.814,.197,.140),(.862,.179,.126),(.9,.166,.118),(.945,.167,.125),(.997,.161,.119),(1.068,.177,.121),(1.18,.204,.13),(1.24,.218,.128),(1.28,.215,.119),(1.31,.196,.102),(1.333,.143,.090),(1.347,.107,.078),(1.351,.081,.061)],z)
    r=(.0028*sin(a*11+z*6)+.0017*cos(a*19-z*9)+.0009*cos(a*23+z*23))
    r*=(.5+.6*exp(-((z-.97)/.1)**2)+.8*exp(-((z-.752)/.088)**2))
    r+=.0032*sin(z*60+sin(a*3+z*12)*1.6)*exp(-((z-.961)/.11)**2)
    r+=.0015*sin(z*83+sin(a*4+z*11)*1.2)*exp(-((z-1.175)/.11)**2)
    r+=dr
    return frame(z,(w+r)*sin(a),-(h+r)*cos(a))

def coat():
    def hem_pt(t,a,lift=0):
        hem=.734+.011*cos(4*a+.8)+.023*max(0,cos(a-.5))**2
        z=hem+t*(1.351-hem)
        return torso_coords(z,a,lift)
    def hem(t,dr=0): return [hem_pt(t,tau*i/72,dr) for i in range(72)]
    coat_ob=surface('Kosode | field linen',[hem(t) for t in [0,.005]+[j/52 for j in range(1,53)]],'cloth',sub=1)
    lining=coat_ob.modifiers.new('Thin woven cloth','SOLIDIFY')
    lining.thickness=.0011
    lining.offset=-1
    band('Kosode | folded hem',[hem(t,.0008) for t in (0,.002,.009,.012)],'clothDark',.0012,.00025,True)
    loop('Kosode | hem stitch',hem(.010,.0016),.00055,'Indigo selvage')
    for a0 in (-1.48,1.48,pi):
        tube('Kosode | seam',[hem_pt(j/56,a0+.03*sin(j/10),.0007) for j in range(1,48)],.00072,'Indigo selvage',5)
    tube('Neck | sun darkened',[frame(1.266,0,0),frame(1.305,0,0),(.003,-.119,1.352),(.011,-.137,1.423)],[.094,.08,.073,.067],'skin',32)
    for s in [-1,1]:
        # Both lapels follow the same surface as the coat, with the wearer's left on top.
        controls=[(pi,1.348),(2.52,1.347),(1.7,1.351),(1.17,1.344),(.84,1.332),(.52,1.315),(.34,1.29),(.19,1.267),(.02,1.245),(-.16,1.216),(-.31,1.186),(-.51,1.16)]
        def collar(k,d=0):
            pts=[]
            for i,(a,z) in enumerate(controls):
                front=min(1,i/5)
                thickness=.003+.007*(s==1)*front*max(0,1-abs(a)/.75)
                inner=z+(k-.04)*.017
                edge=torso_coords(inner,s*(a-.052*k*front),thickness+d)
                if i<=5:
                    w=min(1,.35*(6-i))
                    neck=frame(1.347+.018*k-.00115*i*i,(.099-k*.009+d)*sin(s*a),-(.101-k*.004+d)*cos(a)-.009)
                    edge=edge.lerp(neck,w)
                pts.append(edge)
            return spline(pts,4)
        band('Eri | undershirt',[collar(k,-.0003) for k in (.23,.84,1.32)],'linen',.0025,.00045)
        band('Eri | outer collar',[collar(k,.003) for k in (-1,-.3,.73)],'clothDark',.0035,.00065)
        tube('Eri | faded edge',collar(.69,.005),.00115,'Indigo selvage',6)
        tube('Eri | seam',collar(-.72,.005),.00072,'Indigo selvage',5)

def sash():
    def belt(a,t,extra=0):
        z=.875+.056*t+.008*sin(a-.55)+.004*cos(3*a+t)
        return frame(z,(.191+extra+.002*cos(6*a))*sin(a),-(.146+extra+.002*sin(5*a))*cos(a))
    def strip(t,dr=0):return [belt(i*tau/64,t,dr) for i in range(64)]
    surface('Obi | woven sash',[strip(t,dr) for t,dr in [(-.14,-.006),(-.08,.002),(.03,.003),(.27,.001),(.57,.004),(.72,0),(1,.004),(1.04,-.007)]],'Sash',caps=True)
    for k in (0,1,2,3):
        loop('Obi | turns',[belt(a,k*.28+.045*sin(a*3+k),.0052) for a in (i*tau/64 for i in range(64))],.0043,'Bast' if k in (0,3) else 'Sash shadow')
    for s in [-1,1]:
        ps=[(.02*s,.151,.889),(-.02*s,.159,.921),(-.038*s,.169,.907),(-.036*s,.175,.888),(-.054*s,.191,.848),(-.085*s,.208,.800+s*.014),(-.104*s,.214,.764+s*.010)]
        def tab(k):return spline([frame(z+k*.005,x+k*.017,y+k*.004) for x,y,z in ps],3)
        band('Obi | tails',[tab(k) for k in (-1,0,1)],'Sash',.0032,.0006)
        for k in (-.9,.9):tube('Obi | selvage',tab(k),.0011,'Bast')
    for x in (-.013,0,.013):
        tube('Obi | knot',spline([frame(z,x,y) for z,y in [(.885,.145),(.889,.18),(.902,.188),(.922,.167),(.918,.146)]],3),.009,'Bast' if x else 'Sash',9)

def arms():
    for s,sh,el,wr,grip in STANCE_ARMS:
        S,E,W=map(V,(sh,el,wr));axis=(E-S).normalized();d=(W-E).normalized();u,v=basis(axis,(s,0,0))
        def sleeve(t,b,offset=0):
            radius,=lerp_dims([(-.27,.037),(-.185,.068),(-.08,.087),(.06,.094),(.29,.087),(.61,.083),(.71,.086),(.79,.076),(.87,.072),(.945,.064),(.975,.054),(.996,.043)],t)
            q=b+1.75*s
            r=radius*(.972+.039*cos(5*q+t*2)+.025*sin(8*q+1.8*t)+.018*cos(3*q-3*t))
            for j,tc in enumerate([.18,.38,.57,.685]):
                delta=t-tc-(.065+.028*cos(j))*sin(q+j*1.5)-.019*cos(3*q+tc)
                r+=(.0055*exp(-((delta+.033)/.041)**2)-.010*exp(-(delta/.025)**2))*(.66+.33*cos(q-j))
            return S.lerp(E,t)+(r+offset)*(u*cos(b)+v*sin(b))+d*(.008*max(0,t)**5)
        def row(t,offset=0):return [sleeve(t,tau*i/32,offset) for i in range(32)]
        sleeve_ob=surface('Kosode | rolled sleeve',[row(-.27+1.245*j/46) for j in range(47)],'cloth',caps=True,sub=1)
        for j in range(2):
            def turn(t,h=0):return [sleeve(.765+j*.096+t*.109+.012*cos(b+1.3*j),b,.0023+h) for b in (tau*i/36 for i in range(36))]
            surface('Kosode | cuff',[turn(t,h) for t,h in [(-.07,-.0025),(.02,.0018),(.17,.003),(.7,.0018),(.97,.0008),(1.03,-.002)]],'Indigo selvage' if j==0 else 'clothDark')
            loop('Kosode | cuff seam',turn(.78,.0017),.00072,'Indigo selvage' if j else 'clothDark')
        if s==-1:
            def cloth_patch(f,g,extra=0):return sleeve(.245+g*.31+.025*sin(5*f),-.46+f*.89-.05*g,.0015+extra)
            repair=band('Kosode | darn',[[cloth_patch(i/20,j/20) for i in range(21)] for j in range(21)],'Mend',.001,.00018)
            fitted=repair.modifiers.new('Fit to finished sleeve','SHRINKWRAP')
            fitted.target=sleeve_ob
            fitted.wrap_method='NEAREST_SURFACEPOINT'
            fitted.wrap_mode='ABOVE_SURFACE'
            fitted.offset=.0012
            repair.modifiers.move(len(repair.modifiers)-1,0)
            for j in range(4):
                for i in range(7):
                    def stitch_p(k,height):
                        a=(i+.51+.16*k+.126*sin(4*i+j))/7; b=.025+.049*k
                        f,g=[(a,b),(b,a),(a,1-b),(1-b,a)][j]
                        return cloth_patch(f,g,height)
                    tube('Mending | sleeve stitch',[stitch_p(k,h) for k,h in [(-1,-.0024),(-.5,.0011),(.09,.0018),(.65,.0015),(1,-.0008)]],.00055,'Thread',6)
        u,v=basis(d,(s,.4,-.4))
        def forearm(t,b):
            x,y=lerp_dims([(-.2,.028,.029),(-.125,.05,.046),(0,.057,.051),(.165,.059,.055),(.34,.056,.053),(.55,.046,.044),(.79,.036,.034),(.905,.035,.031),(1.02,.033,.028)],t)
            f=.0027*cos(b*3+2*t)*sin(pi*t)+.0021*cos(4*b+2.3*t)*sin(pi*t)
            return E.lerp(W,t)+(x+f)*cos(b)*u+(y+f)*sin(b)*v
        surface('Farmhand | bare forearm',[[forearm(-.2+1.22*i/21,tau*j/32) for j in range(32)] for i in range(22)],'skin',caps=True,sub=1)

def grasp():
    from grip import _grip
    for key,col,rough in [('Nail','c88667',.46),('Nail rim','dbab85',.51),('Grip crease','86452f',.69),('Wrist cloth','a29478',.8)]:paint(key,col,rough)
    for s,sh,el,wr,grip in STANCE_ARMS:_grip(s,grip,wr,el)
