"""Arm landmarks and hand coordinates share a single line of action."""
from kit import *
A=V((-.297,-.075,.945))
D=V((.363,-.59,.269)).normalized()
REAR=A+D*.042
FRONT=A+D*.659
RADIUS=.0185
ER=V((-.318,.170,1.076))
EL=V((.239,-.390,1.079))
SR=V((-.164,.024,1.262)); SL=V((.156,-.193,1.266))

class Grip:
    """Coordinates in millimetres. +x points along the pole toward the index
    finger, +y along the metacarpals, +z out of the back of the hand."""
    def __init__(self,side,origin,elbow,back,wrist):
        self.side=side
        self.name='L | ' if side==1 else 'R | '
        self.origin=origin
        self.elbow=elbow
        self.Z=basis(D,back)[0]
        self.Y=self.Z.cross(D)*side
        self.w=V(wrist)
        self.W=self.at(self.w)
        self.forward=(self.W-elbow).normalized()
        self.d=self.local(self.forward)
        # The cuff plane is shared by the cloth, the plates, and the skin.
        self.pole,self.lateral=basis(self.forward,self.Z)
        self.u=self.local(self.lateral)*side
        self.v=self.local(self.pole)

    def at(self,p):
        return self.origin+(D*p[0]+self.Y*p[1]+self.Z*p[2])*.001

    def local(self,p):
        return V((p.dot(D),p.dot(self.Y),p.dot(self.Z)))

    def cuff(self,l,b,extra=0):
        return self.w+self.d*l+self.v*((25.0+extra)*cos(b))+self.u*((31.8+extra)*sin(b))

LEAD=Grip(1, FRONT, EL, (.077,-.375,-.926), (-24,-72,31.6))
TRAIL=Grip(-1, REAR, ER, (-.825,-.289,.479), (-41.5,-67.0,31.2))
WL,WR=LEAD.W,TRAIL.W

def transform(objs,scales,offset):
    mat=Matrix.Translation(offset) @ Matrix.Diagonal((*scales,1))
    for ob in objs:ob.data.transform(mat)

def legs_fit(objs):
    for ob in objs:
        sign=1 if ob.name.startswith('L') else -1
        is_pants='trouser' in ob.name
        ankle=V((.170,-.238,.155) if sign==1 else (-.222,.253,.155))
        knee=V((.182,-.308,.513) if sign==1 else (-.255,.045,.460))
        for v in ob.data.vertices:
            p=v.co
            k=max(0,min(1,(p.z-.155)/(knee.z-.155)))
            c=ankle.lerp(knee,k)
            expose=max(0,min(1,(.711-p.z)/.166))
            f=.115 if not is_pants else .073*expose
            p.x+=(p.x-c.x)*f+.019*sign*expose
            p.y+=(p.y-c.y)*f*.76-.009*sign*expose
            if sign<0:
                p.y+=.026*exp(-((p.z-.451)/.146)**2)
                p.x+=.008*exp(-((p.z-.451)/.146)**2)
            p.z=.055+(p.z-.055)*1.052
        ob.data.update()
