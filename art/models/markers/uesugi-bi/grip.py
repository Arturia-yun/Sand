"""Anatomical wrist frames and inverse kinematics for an upright flag pole."""
from workshop import *
from workshop import body_point as P
from standard import grips
import kote, hands, tekko


def elbow_at(shoulder,wrist,side):
    u=.294;f=.255
    t=wrist-shoulder;d=t.length;t.normalize()
    if not (abs(u-f)<d<u+f):raise ValueError(('Unreachable grip',d))
    h=(u*u+d*d-f*f)/(2*d)
    bent=V((side*(.75 if side<0 else .89),.23,-.97))
    v=(bent-t*bent.dot(t)).normalized()
    return shoulder+t*h+v*sqrt(u*u-h*h)


class Upright:
    # mm in hand space. +X toward index, +Z outward from back of hand.
    def __init__(self,s,p,d):
        self.name='L | ' if s>0 else 'R | '
        self.side=s; self.origin=p;self.axis=d
        self.S=P(1.241,.192*s,-.01)
        self.w=V((-11 if s>0 else -29,-72.,31.6))
        e=self.S+V((s*.118,-.081,-.215))
        for _ in range(30):
            out=(e-p)-d.dot(e-p)*d
            self.Y=Matrix.Rotation(s*atan2(self.w.z,-self.w.y),3,d) @ -out.normalized()
            self.Z=s*d.cross(self.Y)
            self.W=self.at(self.w)
            e=elbow_at(self.S,self.W,s)
        self.elbow=e;self.forward=(self.W-e).normalized()
        self.d=self.local(self.forward)
        self.pole,self.lateral=basis(self.forward,self.Z)
        self.u=self.local(self.lateral)*s;self.v=self.local(self.pole)
        print('GRIP',self.name,'shoulder/elbow/wrist',*[tuple(round(x,3) for x in pt) for pt in (self.S,e,self.W)],'palm',self.d,'flexion',round(degrees((e-self.S).angle(self.forward))),flush=True)

    def at(self,p):return self.origin+.001*(self.axis*p[0]+self.Y*p[1]+self.Z*p[2])
    def local(self,p):return V((p.dot(self.axis),p.dot(self.Y),p.dot(self.Z)))
    def cuff(self,l,b,extra=0):return self.w+self.d*l+self.v*((25.+extra)*cos(b))+self.u*((31.8+extra)*sin(b))


class Sleeve(kote.Sleeve):
    shoulder=[(-.307,.025),(-.255,.047),(-.17,.065),(-.043,.074),(.08,.073),
              (.26,.069),(.47,.061),(.66,.057),(.81,.054),(.92,.051),(1.,.0495)]
    def __init__(self,g):
        super().__init__(g,g.S)
        self.L=g.side>0
        outward=V((self.side,-.16,.15))
        self.start_angle=atan2(self.h.dot(outward),self.A.dot(outward))
        # Choose the short arc from the shoulder cap over the elbow to the wrist.
        self.end_angle=kote.wrapped(self.end_angle)
        print('ARM angles',*[round(degrees(k),1) for k in (self.start_angle,self.end_angle)],flush=True)

    def ua(self,t):return self.start_angle*(1-.66*kote.ease((t-.23)/.75))
    def fa(self,t):return self.start_angle*.17+(self.end_angle-self.start_angle*.17)*kote.ease((t-.1)/.9)

    def textiles(self):
        start=len(objects)
        super().textiles()
        # The garment seam is buried beneath the suspended shoulder plates.
        # Removing its raised welt avoids a rigid ring at the arm opening.
        for ob in list(objects[start:]):
            if 'kosode ridge' in ob.name:
                objects.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)

    def shoulder_guard(self):
        tag=self.tag;centre=self.start_angle
        normal=self.A*cos(centre)+self.h*sin(centre)
        tangent=-self.A*sin(centre)+self.h*cos(centre)
        def sode(j,x,t,h=0):
            # Broad, gently curved boards hang from the shoulder. The lower
            # lames move outward and overlap, following the raised upper arm.
            corner=.010*abs(x)**8*(1-2*t)
            length=-.089+.05*j+.065*t+corner+.006*x*x
            width=.089-.0024*j-.003*(2*t-1)**6
            lift=.084+.005*t-.001*j-.019*x*x
            return self.S+self.a*length+normal*(lift+h*.001)+tangent*(x*width)
        def liner(x,t,h=0):return sode(3*t,x*1.055,t,-4+h)
        band(tag+'sode lining',[[liner(x,t) for x in kote.span(18)] for t in kote.samples(25)],'Grip lining',.003,.0008)
        for sign in (-1,1):
            tube(tag+'sode selvedge',[liner(sign,t,1.1) for t in kote.samples(28)],.0017,'leather',8)
        for j in range(4):
            at=lambda x,t,h=0:sode(j,x,t,h)
            band(tag+'sode lame',[[at(x,t) for x in kote.span(22)] for t in (0,.035,.11,.28,.52,.76,.92,.98,1)],'lacquer',.004,.0013)
            tube(tag+'sode rim',[at(x,.975,1.1) for x in kote.span(24)],.00155,'Urushi rim',8)
            if j==0:tube(tag+'sode crown',[at(x,.015,.6) for x in kote.span(24)],.0021,'Raven',9)
            for x in (-.875,.875):
                n=(at(x,.31,1)-at(x,.31)).normalized()
                kote.tuft(tag+'sode stud',at(x,.31,1.4),n,.0022,'Old brass')
            for sign in (-1,1):
                for dx in (-.036,.036):
                    x=sign*.59+dx
                    path=[at(x,t,r) for t,r in ((.21,.1),(.29,2.1),(.51,3.2),(.78,3.5),(.99,3.1),(1.125,1.8),(1.17,-.4))]
                    tube(tag+'sode cord',path,.00205,'Smoke braid',8)
        # Two short ties connect the crown to the cuirass shoulder bridge.
        for sign in (-1,1):
            target=sode(0,sign*.58,.14,2)
            anchor=P(1.328,.156*self.side,.065*sign)
            path=spline([anchor,anchor.lerp(target,.4)+UP*.012,target],7)
            tube(tag+'suspension',path,.0036,'Navy braid',9)
            kote.tuft(tag+'suspension eyelet',target,normal,.0037,'Old brass')


def build_arms():
    for s,(p,d) in grips().items():
        g=Upright(s,p,d)
        if s>0:hands.LEAD=g
        hand=hands.Hand(g);ob=hand.model()
        ob['grip_side']='lower • left' if s>0 else 'upper • right'
        ob['grip_origin']=list(p);ob['grip_unit_axis']=list(d)
        tekko.Tekko(hand).build()
        Sleeve(g).make()

