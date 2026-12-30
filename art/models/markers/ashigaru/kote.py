"""A continuous bent sleeve with inset mail and fitted shino-kote.
Bend coordinates are shared by the cloth, backing, linkwork and iron plates.
World positions are metres. The short relief offsets passed to them are mm.
"""
from kit import *
from pose import SL, SR, LEAD, TRAIL
from hands import hermite,gauss,ease,sat
from tekko import tuft


def blend(a,b,f):return a+(b-a)*f

def wrapped(a):return atan2(sin(a),cos(a))

def span(n):return [j/n for j in range(-n,n+1)]

def samples(n):return [i/n for i in range(n+1)]

def full(n):return [i*tau/n for i in range(n)]

def raised(f,t,b):return (f(t,b,1)-f(t,b)).normalized()


def thread(name,path,r,mat,n=6):
    ob=tube(name,path,r,mat,n);ob['omit_lod']=True
    return ob


def stitchline(name,fn,count,mat='Kote seam',r=.00049):
    # Batched running stitches with both ends tucked into the seam.
    # Space them by distance over the bent cloth, including the compressed
    # seam inside the elbow. Uniform parameters would pile thread up there.
    from bisect import bisect_right
    path=[fn(i/80,0) for i in range(81)]; distances=[0.]
    for a,b in zip(path,path[1:]):distances.append(distances[-1]+(b-a).length)
    count=min(count,int(distances[-1]/(12.5*r)))
    if count<1:return
    def point(s,h):
        length=s*distances[-1]
        k=max(1,min(80,bisect_right(distances,length)))
        t=(k-1+(length-distances[k-1])/(distances[k]-distances[k-1]))/80
        return fn(t,h)
    verts=[];faces=[]
    for i in range(count):
        row=[]
        for s,h in [(.04,-.64),(.18,.12),(.44,.3),(.74,.09),(.82,-.68)]:
            row.append(point((i+s)/count,h))
        n=5;u=None
        for j,p in enumerate(row):
            d=row[min(4,j+1)]-row[max(0,j-1)]
            u,v=basis(d,u); a=len(verts)
            for k in range(n):
                verts.append(p+r*(u*cos(k*tau/n)+v*sin(k*tau/n)))
                if j<4:
                    x=a+k;y=a+(k+1)%n
                    faces.append((x,y,y+n,x+n))
        faces.extend([tuple(reversed(range(a-4*n,a-3*n))),tuple(range(a,a+n))])
    ob=mesh(name,verts,faces,mat);ob['omit_lod']=True


class Sleeve:
    # Longitudinal profile, half axes. Kote backing and metal are additional.
    shoulder=[(-.307,.010),(-.255,.042),(-.17,.061),(-.043,.0715),(.08,.073),
              (.26,.069),(.47,.061),(.66,.057),(.81,.054),(.92,.051),(1.,.0495)]
    lower=[(0,.0495,.0495),(.106,.051,.052),(.235,.0515,.0528),(.375,.048,.0505),
           (.535,.041,.046),(.716,.0337,.040),(.832,.0295,.0363),(.93,.0257,.0328),(1.,.0249,.03165)]

    def __init__(self,g,S):
        self.g=g;self.S=S;self.E=E=g.elbow;self.W=W=g.W
        self.L=g is LEAD;self.side=g.side;self.tag=g.name
        self.a=(E-S).normalized();self.d=g.forward
        self.La=(E-S).length;self.Ld=(W-E).length
        self.h=self.a.cross(self.d).normalized()
        self.bend=self.a.angle(self.d)
        self.A=self.a.cross(self.h);self.B=self.d.cross(self.h)
        self.out=(self.A+self.B).normalized()
        self.curve=.5*self.bend*.061
        self.end_angle=atan2(g.pole.dot(self.h),g.pole.dot(self.B))
        self.start_angle=radians(-62 if self.L else 109)
        self.angles=full(56)


    def ua(self,t):
        return self.start_angle+radians(22 if self.L else -32)*ease((t-.11)/.93)

    def fa(self,t):
        return blend(radians(-18 if self.L else 51),self.end_angle,ease((t-.04)/.98))

    def allowance(self,b):
        # On the inside the fabric folds back before the point of the elbow.
        # Outside it follows a longer radius. This asymmetric fillet preserves
        # the olecranon while keeping the two sleeve halves from cutting across.
        k=.0495*cos(b)
        return .0086+.5*(sqrt(k*k+.000185)-k)

    def upper(self,t,b,r=0):
        lift=self.allowance(b)*tan(self.bend*.5)*max(0,t)**2.52
        length=self.La*t-lift
        cen=self.S+self.a*length
        radius=hermite(self.shoulder,t)[0]
        outer=self.A*cos(b)+self.h*sin(b)
        q=wrapped(b-self.ua(t))
        inside=ease((abs(q)-.91)/.81)
        # Bias folds are strongest at the armpit and the flexor side. Under
        # the rigid splints the same cloth is pulled nearly flat.
        sag=ease((t+.18)/.47)*ease((1.-t)/.24)
        ripple=.0016*sin(5*b+2.14*t)+.0019*cos(7*b-4.95*t+.4*self.side)+.00075*sin(13*b+4*t)
        fold=0.
        for j,(at,amp,width,slope) in enumerate([(.08,.005,.043,.125),(.24,.0042,.036,-.19),(.51,.0033,.048,.168),(.682,.0043,.045,-.168),(.79,.00545,.037,-.112),(.892,.0046,.032,-.074)]):
            d=t-at+slope*sin(q-.27*j)+.036*cos(2*q+j*1.61)
            fold+=amp*(.86*gauss(d+width*.9,width*1.32)-gauss(d,width*.71))*(.75+.25*sin(2.3*b+1.5*j))
        hang=max(0,-outer.z)**1.35
        # Fabric buckles on the flexor side; a tension fold runs toward the
        # armpit from the lower edge of the sewn reinforcement.
        w=wrapped(q-pi)
        k=w+.72*(t-.57)+.15*self.side
        bias=(.00495*gauss(k-.21,.21)-.0046*gauss(k,.116)+.00314*gauss(k+.19,.15))*gauss(t-.53,.38)
        d=t-.821-.129*sin(w+.81)+.061*cos(2*w+.26)
        crush=gauss(w-.27,.98)*(.00574*gauss(d+.049,.049)-.00591*gauss(d,.028)+.00328*gauss(d-.062,.043))
        radius+=sag*((.076+.974*inside)*(ripple+1.29*fold)+.0049*hang+.0021*cos(q-.56)+bias+crush)
        return cen+outer*(radius+r*.001)

    def turn(self,t,b,r=0):
        k=.0495*cos(b);a=self.allowance(b)
        u=self.A*cos(self.bend*t)+self.a*sin(self.bend*t)
        cen=self.E-self.out*(a/cos(self.bend*.5))
        s=sin(pi*t)**2
        pad=s*(.0026*max(0,cos(b))**2+.0015*cos(2*b)-.0017*sin(5*pi*t+.88*sin(b))*max(0,-cos(b)))
        return cen+u*(k+a)+self.h*(.0495*sin(b))+(u*cos(b)+self.h*sin(b))*(pad+r*.001)

    def fore(self,t,b,r=0):
        lift=self.allowance(b)*tan(self.bend*.5)*(max(0,1-t)**1.86)
        length=self.Ld*t+lift
        cen=self.E+self.d*length
        rd,rl=hermite(self.lower,t)
        beta=self.fa(t)
        main=self.B*cos(beta)+self.h*sin(beta)
        cross=self.h*cos(beta)-self.B*sin(beta)
        q=b-beta
        fold=ease((abs(wrapped(q))-1.15)/.9)*ease(t/.22)*ease((.98-t)/.22)
        waves=.00142*cos(8*q+3.7*t)+.00112*sin(5*q-3*t)
        for i,k in enumerate((.16,.33,.69,.82)):
            z=t-k+.051*cos(q+i*1.49)+.094*sin(2*q+.57*i)
            waves+=.0023*gauss(z-.038,.068)-.0033*gauss(z,.032)
        tucked=gauss(t-.348,.071)+gauss(t-.778,.063)
        extra=r*.001+fold*waves*(1-.91*tucked)-.00086*tucked*fold
        return cen+main*((rd+extra)*cos(q))+cross*((rl+extra)*sin(q))

    def joint(self,z,b,r=0):
        if z < -self.curve:return self.upper(1+(z+self.curve)/self.La,b,r)
        if z > self.curve:return self.fore((z-self.curve)/self.Ld,b,r)
        return self.turn(.5+.5*z/self.curve,b,r)

    def textiles(self):
        tag=self.tag
        # One uninterrupted skin from shoulder cap to the undercuff.
        rows=[[self.upper(t,b) for b in self.angles] for t in [-.303,-.283,-.252,-.218,-.18,-.134,-.09,-.045]+samples(44)]
        rows.extend([[self.turn(t,b) for b in self.angles] for t in samples(19)[1:]])
        rows.extend([[self.fore(.956*t,b) for b in self.angles] for t in samples(34)[1:]])
        surface(tag+'kosode sleeve',rows[::-1],'Sleeve hemp',caps=True,sub=1)
        # Set-in sleeve seam, sewn along the inside of the arm with a tucked cuff.
        def back(t,h=0):return self.upper(t,self.ua(t)+pi-.56+.16*self.side+.072*cos(5*t),.94+h)
        tube(tag+'gusset seam',[back(t*1.06-.085) for t in samples(55)],.00108,'twill',7)
        stitchline(tag+'gusset stitch',lambda t,h:back(t*.87-.043,1.09+h),30)
        def setin(t,h=0):return self.upper(-.078+.04*cos(t*tau-.42),t*tau,1.07+h)
        closed_thread(tag+'kosode ridge',[setin(t) for t in samples(56)[:-1]],.00164,'twill',7)
        # A fitted fabric foundation is cut in one piece around the crooked arm.
        def contour(k):
            if k<0:
                t=1.+k*(1.-.128)
                return self.upper,t,self.ua(t),1.251+.152*t
            if k<=1:
                return self.turn,k,blend(self.ua(1),self.fa(0),ease(k)),blend(1.403,1.846,ease(k))
            t=(k-1)*.914
            return self.fore,t,self.fa(t),1.846+.126*t
        def cloth(k,x,h=0):
            f,t,centre,w=contour(k)
            return f(t,centre+w*x,1.86+h)
        ks=[-1+i/25 for i in range(26)]+[j/14 for j in range(1,15)]+[1+i/24 for i in range(1,25)]
        # The end of the lower forearm panel is bound beneath the wrist wrap.
        band(tag+'kote bed',[[cloth(k,x) for x in span(16)] for k in ks],'Mail ground',.0022,0)
        for s in (-1,1):
            path=[cloth(k,s,1.06) for k in ks]
            for _ in range(5):path=[path[0]]+[p.lerp((l+r)/2,.42) for l,p,r in zip(path,path[1:],path[2:])]+[path[-1]]
            tube(tag+'sleeve piping',path,.00137,'leather',8)
            for start,end,n in [(-.94,-.022,33),(.039,.967,14),(1.02,1.98,26)]:
                stitchline(tag+'panel stitch',lambda t,h:cloth(blend(start,end,t),s*.949,1.24+h),n,'Kote seam')
        for k in (-1,2):tube(tag+'hem cord',[cloth(k,x,1.01) for x in span(22)],.00168,'Kote fold',7)

    def shoulder_guard(self):
        tag=self.tag
        # Each lame overlaps the one below by 8 mm and is rolled in at the
        # two ends. The top is supported by two ties on the shoulder bridge.
        centre=self.start_angle
        def sode(j,x,t,h=0):
            q=x*(1.075-.073*t+.011*j-.062*(2*t-1)**6)
            b=centre+q+.024*j*self.side
            distance=-.054+j*.042+.051*t+.011*x*x+.0021*x**6*(1-2*t)
            n=self.A*cos(b)+self.h*sin(b)
            r=.0866+.0058*t-.0027*j-.0013*x*x-.0096*(1-t)**2*(j==0)
            return self.S+self.a*distance+n*(r+.001*h)
        def liner(x,t,h=0):return self.upper(-.13+.475*t,centre+x*1.121,5.3+h)
        band(tag+'sode lining',[[liner(x,t) for x in span(14)] for t in samples(10)],'Grip lining',.004,.00094)
        for s in (-1,1):
            tube(tag+'sode selvedge',[liner(s,t,1.4) for t in samples(17)],.00203,'leather',8)
            stitchline(tag+'shoulder stitch',lambda t,h:liner(s*.977,t,2.5+h),18)
        for j in range(3):
            at=lambda x,t,h=0:sode(j,x,t,h)
            band(tag+'sode lame',[[at(x,t) for x in span(14)] for t in (0,.05,.14,.42,.71,.88,.96,1.)],'lacquer',.0036,.00118)
            tube(tag+'sode rim',[at(x,.97,1.23) for x in span(16)],.00175,'edge',8)
            if j==0:tube(tag+'sode crown',[at(x,.022,.89) for x in span(16)],.0034,'mail',8)
            for x in (-.895,-.382,.382,.895):
                n=(at(x,.41,1)-at(x,.41)).normalized()
                tuft(tag+'sode stud',at(x,.41,1.73),n,.00234)
            for sign in (-1,1):
                for offset in (-.031,.031):
                    x=sign*.636+offset
                    for t in (.36,.79):
                        n=(at(x,t,1)-at(x,t)).normalized()
                        tuft(tag+'sode eyelet',at(x,t,1.76),n,.00253,'black')
                    path=[at(x,t,r) for t,r in [(.35,.29),(.38,2.49),(.46,3.66),(.58,4.02),(.7,3.77),(.77,2.88),(.802,.42)]]
                    tube(tag+'sode cord',path,.00181,'Leather lace',8)
                    thread(tag+'cord twist',[at(x-.008,t,h) for t,h in [(.384,3.4),(.48,5.09),(.6,5.53),(.715,5.16),(.77,3.81)]],.00041,'Kote seam')
        for side in (-1,1):
            q=side*.487
            tgt=sode(0,q,.21,2)
            u=(tgt-self.S).normalized()
            anchor=self.S-u*.018+V((0,side*.028,.063))
            mid=anchor.lerp(tgt,.64)+V((0,0,.021))
            tube(tag+'suspension',spline([anchor,mid,tgt],7),.00482,'leather',9)
            tuft(tag+'suspension eyelet',tgt,u,.0045,'Grip lining')

    def splints(self,upper=False):
        tag=self.tag+('upper ' if upper else 'forearm ')
        radius=2 if upper else 4
        for j in range(-radius,radius+1):
            spacing=.435 if upper else .392
            centre=j*spacing
            if upper:
                lo=.355-.026*(j%2);hi=.696-.028*abs(j)+.01*(j%2)
                fn=self.upper;clock=self.ua
            else:
                lo=.179+.017*abs(j)+.004*(j%2);hi=.891-.011*abs(j)
                fn=self.fore;clock=self.fa
            def plate(t,x,h=0):
                curve=(.028 if upper else .014)*x*x*(1.-2*t)
                k=blend(lo,hi,t)+curve
                scale=(.421 if upper else .417)*(1-.173*(2*t-1)**8)
                b=clock(k)+centre+x*spacing*scale
                ridge=(1-abs(x))*(1.76 if upper else 2.27)
                return fn(k,b,4.91+ridge+.48*sqrt(max(0,1-x*x))+h)
            # A forged channel has its own continuous return on the back.
            # This avoids inward-pointing bevels at the small rounded ends.
            xs=(-.95,-.66,-.227,-.046,.046,.227,.66,.95)
            section=[(x,1.24) for x in xs]+[(1.,.83),(1.,-.64),(.921,-1.18),(.32,-1.59),(-.32,-1.59),(-.921,-1.18),(-1.,-.64),(-1.,.83)]
            ts=(0,.013,.041,.11,.19,.34,.49,.63,.8,.914,.961,.988,1.)
            rows=[]
            for t in ts:
                taper=1.-.104*(2*t-1)**24
                rows.append([plate(t,x*taper,h*(1.-.41*(2*t-1)**42)) for x,h in section])
            surface(tag+'shino',rows if (rows[0][1]-rows[0][0]).cross(rows[1][0]-rows[0][0]).dot(plate(0,-.85,1)-plate(0,-.85))>0 else rows[::-1], 'Shino' if upper else 'lacquer',caps=True)
            thread(tag+'ridge',[plate(t,0,1.11) for t in ts],.00051,'edge')
            for t in (.109,.89):
                u=(plate(t,0,1)-plate(t,0)).normalized()
                tuft(tag+'pin',plate(t,0,1.14),u,.00191 if upper else .00174)
            # Paired small hitch stitches disappearing into the mounting cloth.
            for t in ((.19,.79) if upper else (.14,.867)):
                for x in (-1,1):
                    points=[plate(t+k,x*dx,h) for k,dx,h in [(-.009,1.19,-2.19),(-.003,1.1,.7),(0,.92,1.95),(.003,.71,1.54),(.005,.61,.68)]]
                    thread(tag+'side tack',points,.00081,'Kote fold')

    def secure(self):
        # A double turn at either end of the splints. Vary the radius over
        # woven backing and bare textile so each tie follows its support.
        f=self.fore
        def tie(t,q,h=0):
            w=abs(wrapped(q))
            # Compress the strap onto the padded ground between the splints
            # and the inner facing, then carry it over the crossed ties.
            pad=1.52+5.93*(1-ease((w-1.556)/.448))+2.21*(1-ease((w-1.955)/.245))
            pad+=2.6*ease((w-2.46)/.335)+2.35*ease((w-2.795)/.32)
            return f(t,self.fa(t)+q,pad+h)
        angles=full(92)
        tag=self.tag
        for j,k in enumerate((.349,.778)):
            def at(q,x,h=0):
                t=k+.009*sin(q-.52*j)-.004*sin(2*q)+.0176*x
                return tie(t,q,h+.51*cos(x*pi*.5))
            band(tag+'kote binding',[[at(q,s) for q in angles] for s in (-1,-.73,.08,.75,1)],'Leather lace',.00185,.00029,True)
            for i in (-1,1):
                closed_thread(tag+'binding edge',[at(q,i*.685,1.06) for q in angles],.00086,'cord',7)
            stitchline(tag+'binding seam',lambda t,h:at(-1.58+t*3.16,-.01,1.16+h),29,'Kote seam',.00043)
        # The seam of the soft underside is closed by crossed cord, actually
        # anchored in two bound facings. No loose zigzags above the sleeve.
        def fac(t,x,h=0):return f(t,self.fa(t)+pi+.393*x,1.56+h)
        for s in (-1,1):
            band(tag+'lacing tab',[[fac(.222+t*.644,s+.234*x) for x in (-1,0,1)] for t in samples(27)],'Kote fold',.00234,.00055)
            thread(tag+'lacing margin',[fac(.226+t*.636,s*1.195,1.42) for t in samples(27)],.00081,'leather')
        ks=[.224,.303,.403,.511,.617,.726,.832]
        for i,(a,b) in enumerate(zip(ks,ks[1:])):
            for s in (1,-1):
                def tiepoint(t):
                    x=s*(1-2*t);h=1.4+(.45 if s==1 else 2.52)*sin(pi*t)**2
                    return fac(blend(a,b,t),x,h)
                tube(tag+'inner ties',[tiepoint(t) for t in samples(12)],.00127,'cord',7)
        for t in ks:
            for j in (-1,1):
                n=(fac(t,j,1)-fac(t,j)).normalized()
                tuft(tag+'eyelet',fac(t,j,1.09),n,.00243,'leather')
                tuft(tag+'eyelet insert',fac(t,j,1.99),n,.00158,'Grip lining')
        for j in (-1,1):
            # Finish the seam with an angled toggle and two short tucked tails.
            # All four ends disappear back into the cloth facing.
            path=[fac(.826+.009*j,.96*j,1.49),fac(.851,.74*j,2.43),
                  fac(.861,.035*j,2.62),fac(.84,-.15*j,3.7),fac(.814,.02*j,4.41),
                  fac(.789,.12*j,2.42),fac(.764,.09*j,1.78)]
            thread(tag+'tie return',spline(path,3),.00125,'Leather lace',7)

    def make(self):
        self.textiles();self.shoulder_guard()
        self.splints(True);self.splints(False);self.secure()
        self.elbow()

    def elbow(self):
        # A short, slightly scalloped hiji-gane sits on the actual outside of
        # the elbow, offset toward the lateral epicondyle. No spherical shell.
        tag=self.tag+'hiji-gane | '
        shift=-.294 if self.L else .522
        rx=.728;ry=.0448
        def cop(a,k,h=0):
            scallop=(.956+.044*cos(8*a))*k
            b=shift+cos(a)*rx*scallop
            z=sin(a)*ry*scallop
            dish=8.18+7.75*(1-k*k)+.77*sin(pi*k)**2*cos(8*a)
            return self.joint(z,b,dish+h)
        angles=full(48)
        # Low domed boss, hammer-fluted toward the margin. Arch roll on the
        # rim and an iron lip; the contact edge buries in the soft backing.
        for title,mat,profile in [
            ('cushion','Grip lining',[(1.09,-6.7),(1.075,-3.51),(1.015,-1.54),(.88,-3.),(.36,-4.6),(.072,-4.1)]),
            ('cop','Shino',[(1.006,-3.08),(1.013,-1.06),(1.,.37),(.948,.49),(.891,.17),(.844,-.46),(.71,-.19),(.59,.09),(.41,.13),(.235,.042),(.124,.02),(.045,-.08)])]:
            inner=[(.05,-10.9),(.29,-10.1),(.53,-9.26),(.75,-8.1),(.946,-6.56)] if title=='cushion' else [(.048,-3.4),(.34,-3.37),(.64,-3.29),(.88,-3.21)]
            surface(tag+title,[[cop(a,k,h) for a in angles[::-1]] for k,h in inner+profile],mat,caps=True)
        closed_thread(tag+'rolled lip',[cop(a,.979,.42) for a in angles],.0011,'edge',7)
        closed_thread(tag+'inner turn',[cop(a,.842,-.29) for a in angles],.00066,'mail',6)
        p=cop(0,0);n=(cop(0,0,1)-p).normalized()
        tuft(tag+'central boss',p,n,.0061,'mail')
        tuft(tag+'dome pin',p+n*.00286,n,.00318,'iron')
        for i in range(8):
            a=i*tau/8
            n=(cop(a,.73,1)-cop(a,.73)).normalized()
            tuft(tag+'eyelet',cop(a,.735),n,.00205,'black')
            thread(tag+'wire return',[cop(a,k,h) for k,h in [(.73,-1.55),(.756,.61),(.89,1.17),(1.,1.63),(1.087,.26),(1.122,-2.85)]],.00081,'Rings',7)
        self.mail(shift,rx,ry)

    def mail(self,offset,rx,ry):
        # Japanese-style linkwork: a flat ring, then a small upright connector.
        # Each column is laid out by distance travelled over the outside of the
        # bent sleeve. A fixed count on the inner elbow would crush the rows.
        from bisect import bisect_right
        tag=self.tag+'elbow '
        verts=[];faces=[];centres={}
        def link(p,u,v,r1,r2,gauge,n=10):
            start=len(verts);axis=u.cross(v).normalized()
            for i in range(n):
                a=i*tau/n; radial=(u*cos(a)+v*sin(a)).normalized()
                pt=p+u*(r1*cos(a))+v*(r2*sin(a))
                for k in range(4):
                    verts.append(pt+gauge*(radial*cos(k*pi*.5)+axis*sin(k*pi*.5)))
                    x=start+4*i;y=start+4*((i+1)%n)
                    faces.append((x+k,y+k,y+(k+1)%4,x+(k+1)%4))
        def fits(z,b):
            if ((b-offset)/rx)**2+(z/ry)**2<1.244:return False
            if z < -self.curve:
                t=1+(z+self.curve)/self.La
                q=abs(b-self.ua(t))
                return q<1.212 and t>.695-.124*min(1,q*.91)
            if z>self.curve:
                t=(z-self.curve)/self.Ld
                q=abs(b-self.fa(t))
                return q<1.695 and t<.157+.038*q
            t=.5+.5*z/self.curve
            angle=blend(self.ua(1),self.fa(0),ease(t))
            return abs(b-angle)<1.211+.419*ease(t)
        pitch=.01138
        def pt(z,b):return self.joint(z,b,4.88)
        # Invert the arc length along each meridian. Locate j=0 at the cap.
        for col in range(-15,16):
            b=col*.2135
            zs=[j*.0022 for j in range(-90,64)]
            ps=[pt(z,b) for z in zs];ss=[0.]
            for p,q in zip(ps,ps[1:]):ss.append(ss[-1]+(q-p).length)
            for j in range(-20,16):
                s=ss[90]+pitch*(j+.048*sin(2.11*col))
                k=bisect_right(ss,s)
                if not 0<k<len(ss):continue
                z=blend(zs[k-1],zs[k],(s-ss[k-1])/(ss[k]-ss[k-1]))
                if not fits(z,b):continue
                p=pt(z,b)
                v=(pt(z+.0005,b)-pt(z-.0005,b)).normalized()
                u=(pt(z,b+.006)-pt(z,b-.006)).normalized()
                n=u.cross(v).normalized();u=v.cross(n).normalized()
                # Never pile links together on compressed cloth near the pit.
                near=min(((p-x[0]).length for (cc,i),x in centres.items() if cc>=col-2),default=1.)
                if near<.01009:continue
                centres[col,j]=(p,n)
                link(p,u,v,.00419,.00416,.000754)
        # The tilt between links is largest where the inside of the elbow
        # compresses. Fit each connector in 3D, checking clearance against all
        # nearby rings. A closer return keeps the wire within the eye.
        from mathutils.bvhtree import BVHTree
        from collections import Counter
        iron=BVHTree.FromPolygons(verts,faces)
        attachments=Counter()
        seen=set()
        def connect(a,b):
            if (a,b) in seen or (b,a) in seen:return
            seen.add((a,b));p,m=centres[a];q,n=centres[b]
            delta=(q-p);dist=delta.length
            if dist>.014: return
            u=delta.normalized();v=basis(u,m+n)[0]
            for off,recess,radius,gauge in ((.16,2.23,2.91,.653),(-.16,1.91,2.94,.651),(.49,1.87,3.03,.63),(-.5,1.8,3.04,.63),(.02,1.63,3.22,.618)):
                start=len(verts); base=len(faces)
                link((p+q)*.5+v*(off*.001),u,v,dist*.5-recess*.001,radius*.001,gauge*.001,10)
                test=BVHTree.FromPolygons(verts[start:],[tuple(k-start for k in f) for f in faces[base:]])
                if not iron.overlap(test):
                    attachments[a]+=1;attachments[b]+=1;return
                del verts[start:];del faces[base:]
        for (i,j),(p,n) in centres.items():
            if (i,j+1) in centres:connect((i,j),(i,j+1))
            nextcol=[(k,(p-q).length) for k,(q,_) in centres.items() if k[0]==i+1]
            if nextcol:connect((i,j),min(nextcol,key=lambda q:q[1])[0])
        ob=mesh(tag+'| kusari mesh',verts,faces,'Rings');ob['omit_lod']=True
        ob['flat_links']=len(centres)
        # Whipstitch the outside edge, including the last rings at the crook,
        # to the double fabric backing. The two legs are hidden in the weave.
        for (i,j),(p,n) in centres.items():
            if attachments[i,j]>2 or (attachments[i,j]==2 and (i+j)%2):continue
            direction=(self.a+self.d).normalized()
            u=basis(n,direction)[0]
            if n.dot(p-self.E)<0:n=-n
            if j<0:u=-u
            if abs(i)>6:u=n.cross(u).normalized()*(1 if i>0 else -1)
            line=[p+.001*(u*t+n*h) for t,h in [(2.39,-3.87),(2.45,.08),(3.02,1.08),(4.29,1.42),(5.42,.82),(5.93,-.29),(5.89,-3.9)]]
            thread(tag+'| mail stitch',line,.00058,'Kote fold',6)


def build():
    paint('Sleeve hemp','98988e',.815);paint('Mail ground','454542',.83)
    paint('Kote fold','68655b',.78);paint('Kote seam','c2ad8b',.77)
    paint('Rings','4a4b49',.435,.57);paint('Shino','242626',.39,.46)
    paint('Grip lining','3f3830',.73);paint('Leather lace','947d60',.68)
    for g,S in ((LEAD,SL),(TRAIL,SR)):Sleeve(g,S).make()
