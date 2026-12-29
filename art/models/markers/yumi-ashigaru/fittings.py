"""Sand series plinth, uchigatana, and the left hand, adapted for the archer."""
from kit import *

def plinth():
    def turn(label,rz,mat):
        surface(label,[[(r*cos(j*tau/128),r*sin(j*tau/128),z) for j in range(128)] for r,z in rz],mat,caps=(mat=='plinth'))
    turn('Plinth | ink',[(.50,0),(.515,.003),(.521,.009),(.523,.013),(.523,.042),(.519,.049),(.514,.053),(.509,.055),(.487,.055)],'plinth')
    turn('Plinth | old silver',[(.522,.012),(.525,.014),(.525,.02),(.522,.022)],'pewter')
    turn('Plinth | top fillet',[(.521,.043),(.524,.044),(.524,.048),(.521,.051),(.514,.0543),(.506,.0554),(.503,.0554),(.502,.0545)],'pewter')
    loop('Plinth | hairline',[(.523*cos(j*tau/128),.523*sin(j*tau/128),.026) for j in range(128)],.0008,'edge')


def sword():
    a=V((.195,-.082,.905)); d=V((.41,.85,-.33)).normalized(); u,v=basis(d)
    def pt(t):return a+d*t-u*.028*sin(3.7*t)+v*.046*t*t
    def profile(label,keys,mat,n=24):
        rows=[[pt(t)+cos(b*tau/n)*u*h+sin(b*tau/n)*v*w for b in range(n)] for t,h,w in keys]
        return surface(label,rows,mat,caps=True,bevel=.001)
    profile('Saya | black lacquer',[(-.066,.026,.018),(.087,.026,.017),(.236,.025,.016),(.368,.024,.016),(.512,.022,.015),(.642,.019,.014),(.68,.018,.013)],'lacquer')
    for t in [-.065,.645]:
        m=.026 if t<0 else .020
        profile('Saya | furniture',[(t,m+.002,.019),(t+.008,m+.002,.019),(t+.012,m,.018),(t+.029,m,.017)],'mail')
    profile('Kojiri',[(.671,.020,.016),(.68,.019,.015),(.685,.015,.012)],'iron')
    profile('Tsuba | dark iron',[(-.083,.049,.043),(-.075,.05,.044)],'mail',32)
    loop('Tsuba | rim',[pt(-.079)+u*.049*cos(i*tau/32)+v*.043*sin(i*tau/32) for i in range(32)],.0038,'iron')
    profile('Habaki',[(-.094,.025,.019),(-.06,.026,.019)],'iron')
    profile('Tsuka | rayskin',[(-.309,.020,.013),(-.20,.019,.013),(-.087,.021,.014)],'black')
    for s in (-1,1):
        for i in range(9):
            def wrap(j,k):
                b=j*tau/20; t=-.1-.023*i+s*.010*sin(b)+k*.0057
                return pt(t)+(.021+.001*s)*u*cos(b)+(.0149+.0008*s)*v*sin(b)
            band('Tsuka-ito | woven hemp',[[wrap(j,k) for j in range(20)] for k in (-1,1)],'linen' if s==1 else 'cord',.002,.00065,True)
    profile('Kashira | cap',[(-.321,.018,.011),(-.316,.023,.016),(-.301,.023,.016)],'mail')
    for i in range(4):
        t=.027+i*.011
        loop('Sageo | knot',[pt(t)+u*.029*cos(j*tau/16)+v*.02*sin(j*tau/16) for j in range(16)],.0055,'leather')
    for i in (-1,1):
        tube('Sageo | ties',spline([pt(.061),pt(.038)+v*.024, (.163,-.101,.89),(.137,-.155,.886),(.168+.035*i,-.18,.855),(.192+.045*i,-.192,.76)]),.0053,'cord')
def _smooth(rows, steps=2):
    out=[]
    for i in range(len(rows)-1):
        a,b,c,d=[rows[max(0,min(len(rows)-1,i+j))] for j in (-1,0,1,2)]
        for j in range(steps):
            t=j/steps
            out.append(tuple(y+.5*t*((z-x)+t*(2*x-5*y+4*z-w+t*(3*y-3*z+w-x)))
                             for x,y,z,w in zip(a,b,c,d)))
    return out+[rows[-1]]


def grip(side, origin, wrist, elbow, axis):
    # The same local thumb-side axis is used on both hands. Reflect winding for R.
    xr=axis
    wr=V(wrist)-origin
    a=(wr-wr.dot(xr)*xr).normalized()
    b=(xr*side).cross(a)
    angle=radians(63 if side>0 else 66)
    zr=a*cos(angle)-b*sin(angle)
    yr=zr.cross(xr)*side
    label='L | ' if side>0 else 'R | '
    def world(p):
        return origin+(xr*p[0]+yr*p[1]+zr*p[2])*.001
    def local(v):
        return V((v.dot(xr),v.dot(yr),v.dot(zr)))
    w=local(wr)*1000
    e=local((V(elbow)-V(wrist)).normalized())

    def shell(name, rings, mat, close=True):
        n=len(rings[0])
        verts=[world(p) for row in rings for p in row]
        faces=[]
        for k in range(len(rings)-1):
            for j in range(n if close else n-1):
                a=k*n+j
                b=k*n+(j+1)%n
                faces.append((a,a+n,b+n,b))
        if close:
            faces.extend((tuple(range(n)),tuple(reversed(range(len(verts)-n,len(verts))))))
        if side<0:
            faces=[tuple(reversed(f)) for f in faces]
        mesh(label+name,verts,faces,mat)

    def line(name,pts,r,mat):
        tube(label+name,[world(p) for p in pts], [v*.001 for v in r],mat,n=6)

    # A broad metacarpal arch rolls into the wrist, with contracted hypothenar
    # and thenar pads on its underside. Pinch out the transverse knuckle ridges.
    turn=54 if side<0 else 20
    wristrows=[(*tuple(w+e*t),r,h,turn) for t,r,h in ((25,31,26),(10,34,28),(0,35,28))]
    rows=wristrows+[
        (-29,-62,35,37,29,turn*.68),(-22,-49,31,41,29,turn*.5),
        (-14,-35,29,45,27,turn*.3),(-9,-24,31,46.5,21.5,turn*.16),
        (-5,-13,33,47,16,turn*.1),(-3,-3,33,47.5,14.8,0),
        (-1,5,32,46.5,13,0),(0,11,31,44,10,0),(1,15,31,38,5,0),(2,16,30,27,1,0)]
    rings=[]
    for x,y,z,rx,rz,tilt in _smooth(rows,3):
        ring=[]
        t=radians(tilt)
        for i in range(48):
            c,s=cos(tau*i/48),sin(tau*i/48)
            u=copysign(abs(c)**.8,c)
            v=copysign(abs(s)**.78,s)
            X=x+rx*cos(t)*u
            Y=y-rx*sin(t)*u
            Z=z+rz*v
            if s>0:
                Z+=2*cos((u-.23)*12.7)*s*max(0,1-abs(Y-2)/34)
                Z+=u*min(1,max(0,(Y+45)/35))*3
            if s<0:
                Z-=4.5*abs(u)*max(0,1-abs(Y+38)/27)
                Z=max(Z,min(Z+6,18.4-Y*Y/34))
            ring.append((X,Y,Z))
        rings.append(ring)
    shell('Palm',rings,'skin')
    # Pressed hand plate follows the metacarpals, stopping short of the knuckles.
    rows=[]
    for j in range(4,26):
        k=(j-4)/21
        row=[]
        for i in range(5,20):
            x,y,z=rings[j][i]
            row.append(world((x+(x+10)*.042,y-1.5,z+3.2+1.5*sin(k*3.14159))))
        rows.append(row)
    band(label+'Tekko | pressed plate',rows,'lacquer',.003,.001)
    for edge in (rows[0],rows[-1]):tube(label+'Tekko | rim',edge,.0017,'edge',6)
    for col in (1,13):
        tube(label+'Tekko | welt',[r[col] for r in rows],.0017,'mail',6)
        for idx in (3,-4):ell(label+'Tekko | stud',rows[idx][col],(.0032,)*3,'iron',8,5)

    def digit(name,rows,thumb=False):
        rows=_smooth(rows,2)
        sections=[]
        frames=[]
        for k,row in enumerate(rows):
            p=V(row[:3])
            t=(V(rows[min(len(rows)-1,k+1)][:3])-V(rows[max(0,k-1)][:3])).normalized()
            if thumb:
                f=k/(len(rows)-1)
                h=V((1-f,-.65*(1-f),-.1-f))
                u=t.cross(h).normalized()
            else:
                u=(V((1,0,0))-t*t.x).normalized()
            v=u.cross(t).normalized()
            rx,rz=row[3:]
            frames.append((p,u,v,rx,rz))
            ring=[]
            for i in range(14):
                x=cos(tau*i/14)
                z=sin(tau*i/14)
                ring.append(p+rx*copysign(abs(x)**.86,x)*u+rz*copysign(abs(z)**.9,z)*v)
            sections.append(ring)
        shell(name,sections,'skin')
        # A thin curved nail sitting on the last phalanx, with a cream free edge.
        nail=[]
        for k,width in zip(range(-10,-2),(.28,.52,.62,.64,.65,.64,.59,.45)):
            p,u,v,rx,rz=frames[k]
            r=[]
            for i in range(-4,5):
                x=i*width/4
                r.append(p+rx*x*u+v*(rz*(1-abs(x)**2.32)**.45+.32))
            nail.append(r)
        shell(name+' nail',nail,'Nail',False)
        line(name+' nail rim',nail[-1],[.14]+[.39]*7+[.14],'Nail rim')
        for ix in ((4,7) if thumb else (5,9)):
            p,u,v,rx,rz=frames[2*ix]
            line(name+' crease',[p+u*rx*x+v*rz*(1-abs(x)**2.32)**.45 for x in (-.55,-.28,0,.28,.55)],
                 [.08,.41,.47,.41,.08],'Grip crease')

    # Individual proximal and middle phalanges wrap a 37 mm shaft. The little
    # finger ends first, and the tips of the middle two roll under the thumb.
    for i,(name,x,size) in enumerate((('Index',33.6,1),('Middle',10,1.04),('Ring',-13.2,.98),('Little',-34.2,.86))):
        stagger=(1,1,0,-2.7)[i]
        tilt=(1.4,0,-.9,-1.2)[i]
        reach=(0,3,1,-6)[i]
        rows=[(x-4,-12,32+stagger,10*size,8),
              (x-2,-4,33.2+stagger,12.2*size,12),
              (x,4,32.8+stagger,12.8*size,14*size),
              (x+tilt,11.5,29.6+stagger,11.7*size,12*size),
              (x+tilt,22,21+stagger,11*size,11*size),
              (x+tilt,28,11+stagger,11.8*size,11.2*size),
              (x+tilt,29,6+stagger,11.5*size,11.1*size),
              (x+tilt,28.5,0,10.8*size,10.25*size),
              (x+tilt,26.7,-10,10.1*size,9.85*size),
              (x+tilt,22,-18,10.45*size,10*size),
              (x,17,-22,10*size,9.6*size),
              (x-.3,11-reach*.38,-25,9.9*size,9.7*size),
              (x-.9,4-reach*.7,-27.4,9.5*size,9.45*size),
              (x-1.35,-2-reach,-27.6,8.25*size,8*size),
              (x-1.55,-5-reach,-27,5.7*size,5.3*size),
              (x-1.6,-7.3-reach,-26.35,1.5,1.4)]
        digit(name,rows)
    digit('Thumb',[(0,-48,27,14,11),(13,-41,22,21,18),
          (24,-35,16,22,17),(33,-31,6,17,15),(38,-28,-4,15,14),
          (39,-24,-15.5,14,13),(37,-19,-27,13,12.5),
          (33,-13,-36.5,13.5,12),(29,-7,-41,13.5,11.7),
          (23,-.5,-44.8,13.2,11.4),(17,5,-45.5,12.5,11),
          (12,9.5,-45,11,9),(9,12,-44.4,7.5,6),(6.7,13.6,-44,2,2)],True)

    # Folded linen at the end of the vambrace. The short last turn is tucked
    # into the previous wrap and the bottom edge follows the wrist obliquely.
    u=(-e).cross(V((0,0,1))).normalized()
    v=u.cross(-e).normalized()
    for j in range(2):
        rings=[]
        for l,r,h in [(5,35,31),(4,39.5,34.5),(3,40,35),(0,40.5,35.5),(-5,40.5,35.5),(-6,40,35),(-7,38,33),(-6,34,26)]:
            ring=[]
            for i in range(28):
                a=tau*i/28
                offset=5-j*10+l+sin(a+j*.5)*3
                ring.append(w+offset*e+u*cos(a)*(r+.75*j)+v*sin(a)*(h+.5*j))
            rings.append(ring)
        shell('Wrist binding',rings,'linen' if j==0 else 'Wrist cloth')
