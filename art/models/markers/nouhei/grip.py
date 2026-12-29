"""The Sand hand sculpt adapted to an unarmoured grip around a bamboo shaft."""
from kit import V, mesh, tube
from math import sin, cos, tau, copysign, radians
from takeyari import AX

def _smooth(rows, steps=2):
    out=[]
    for i in range(len(rows)-1):
        a,b,c,d=[rows[max(0,min(len(rows)-1,i+j))] for j in (-1,0,1,2)]
        for j in range(steps):
            t=j/steps
            out.append(tuple(y+.5*t*((z-x)+t*(2*x-5*y+4*z-w+t*(3*y-3*z+w-x)))
                             for x,y,z,w in zip(a,b,c,d)))
    return out+[rows[-1]]


def _grip(side, origin, wrist, elbow):
    # The same local thumb-side axis is used on both hands. Reflect winding for R.
    xr=AX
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

    # Linen wrist binding. The short last turn is tucked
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
