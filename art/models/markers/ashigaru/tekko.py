"""Small iron hand defences, textile cuff and attachments.
The wrist is sampled from pose. The four metacarpal ridges and the thumb piece
are fitted to the actual hand cage, with a softer, wider lining under the iron.
"""
from kit import *


def clamp(t,lo,hi):return min(hi,max(t,lo))

def blend(t):
    t=clamp(t,0,1)
    return t*t*(3.-2*t)


def curve(row,t):
    i=int(clamp(floor(t),0,len(row)-2)); f=t-i
    a,b,c,d=(row[clamp(i+k,0,len(row)-1)] for k in (-1,0,1,2))
    return b+.5*f*((c-a)+f*((2*a-5*b+4*c-d)+f*(3*(b-c)+d-a)))


def tuft(name,at,axis,r,mat='iron'):
    # A very shallow, seated rivet, with a flat dark foot.
    u,v=basis(axis)
    def ring(k,h):return [at+r*(axis*h+(u*cos(i*pi/5)+v*sin(i*pi/5))*k) for i in range(10)]
    surface(name,[ring(1.06,-.43),ring(1.05,.01),ring(.86,.36),ring(.42,.55)],mat,caps=True)


def normal(f,x,t):
    return (f(x+.005,t)-f(x-.005,t)).cross(f(x,t+.006)-f(x,t-.006)).normalized()


def wrist(g):
    tag=g.name+'Wrist | '
    # Two oblique, overlapping turns of cotton, over a closed undercuff.
    angles=[g.side*j*tau/44 for j in range(44)]
    def at(k,b,r=0):return g.at(g.cuff(k,b,r))
    surface(tag+'undercuff',[[at(k,b,r) for b in angles] for k,r in [(-24,2.7),(-17,2.9),(-6,1.9),(6,1.8),(11,.45)]], 'clothDark',caps=True)
    for j in (0,1):
        def cloth(h,b,r=0):
            tilt=1.6*sin(b+.33*j)+1.15*sin(2*b+1.6*j)+.56*cos(3*b+1.)
            k=-16.1+12.4*j+h+tilt
            ripple=.34*sin(6*b+.063*h)+.22*sin(13*b-.069*h)+.38*cos(.39*h+.68*sin(3*b))
            return at(k,b,4.02+.34*j+(.64+.23*j)*cos(h*.195)+r+ripple)
        outline=[(-2,-1.94),(-1.65,-.53),(-1.12,.16),(.1,.45),(1.5,.25),(3.5,.04),(5.4,.02),(6.8,.32),(8.5,.13),(11,.17),(12.5,.45),(13.24,.01),(13.6,-1.05),(13,-2.88)]
        outline.extend([(8.7,-3.2),(1.,-3.7)])
        n=len(angles)
        vv=[cloth(t,b,r) for t,r in outline for b in angles]; faces=[]
        for k in range(len(outline)):
            for i in range(n):
                a=k*n+i;b=k*n+(i+1)%n
                faces.append((a,b,(b+n)%len(vv),(a+n)%len(vv)))
        mesh(tag+'folded linen',vv,faces,'Wrist cloth' if not j else 'linen')
        closed_thread(tag+'selvage',[cloth(11.5,b,.45) for b in angles],.00054,'twill',6)
    # The diagonal ties roll over the hem, and a flat tucked end breaks the
    # continuous outline on the little-finger side of the palm.
    for j in (-1,1):
        def pt(b,r=0):return at(-7.2+1.9*j+2.35*sin(b+.42)+.85*sin(3*b),b,5.45+r)
        closed_thread(tag+'narrow braid',[pt(b) for b in angles],.00156,'cord',8)
    def tab(s,h):
        b=-1.67+s*.46+.1*h
        return at(-5.8+5.53*h+6.*s,b,6.77+1.1*cos(2*s)-.85*h*h)
    band(tag+'turned end',[[tab(j/6,h) for j in range(-6,7)] for h in (-1,-.72,0,.72,1)],'Wrist cloth',.0019,.00057)


class Tekko:
    def __init__(self,hand):
        self.h=hand;self.g=hand.g;self.label=self.g.name+'Tekko | '
        self.palm=[[hand.v[j] for j in row[:25]] for row in hand.rings]
        self.thumb=[[hand.v[j] for j in row] for row in hand.thumb_rows]

    def back(self,x,t,h=0):
        # A restrained four-lobed edge. The narrow proximal corners are rounded
        # and flare gradually to avoid the old pointed cuff silhouette.
        a=abs(x)
        near=4.8+.93*x*x+.24*x+.22*x**6
        broad=12.62+.55*sin(x*pi*.8)-1.01*a**4-.15*cos(4*pi*x)+.16*x
        k=near+(broad-near)*t
        span=.903+.042*t-.042*exp(-((t-.39)/.21)**2)-.068*(1-blend(6*t))-.06*blend(8*(t-.905))
        j=12.-11.87*x*span
        p=curve([curve(row,j) for row in self.palm],k)
        # Only the long arch of the hand is transferred to the forged plate.
        # Small ridges and the dished centre are modelled on the outside.
        crown=curve([row[12] for row in self.palm],k)
        z=crown.z-(8.7-2.35*t)*x*x+.98*x+.82*t
        p.z=(.45*p.z+.55*z)+.85
        n=V((.33*x,-.06-.09*x,1)).normalized()
        flutes=(.55-.47*cos(4*pi*x+.09))*blend((t-.32)*1.8)*(1.-.56*a**2)
        return self.g.at(p+n*(h+.84*sin(pi*t)*(1-x*x)+flutes))

    def thimble(self,x,t,h=0):
        # A separate short plate protects the outside of the thumb base. The
        # terminal phalanx, joint flexion crease and the nail stay uncovered.
        k=.21+12.7*t+.96*x*x*(.5-t)
        w=4.54+.24*sin(t*pi)-.94*(t-.36)**2-1.2*(1-blend(t*6))-.85*blend((t-.79)*5)
        j=8.40+x*w+.56*(1-t)
        p=curve([curve(s,j) for s in self.thumb],k)
        ctr=curve([sum(s,V())/len(s) for s in self.thumb],k)
        return self.g.at(p+(p-ctr).normalized()*(h+.53+.61*(1-x*x)))

    def jacket(self,f,tag,small=False):
        label=self.label+tag
        def n(x,t):return (f(x,t,1)-f(x,t)).normalized()
        def grid(k):return [j/k for j in range(-k,k+1)]
        foot=.036 if not small else .043
        # Dark leather lining visibly extends beyond the iron on every side.
        def pad(x,t,h=0):return f(x*1.06,-foot+t*(1+2*foot),.96+h)
        def iron(x,t,h=0):return f(x,t,3.12+h)
        for face,mat,title,thick,bevel in [(pad,'Grip | margin','bed',.0027,.00069),(iron,'lacquer','plate',.0022,.00074)]:
            xs=grid(7 if small else 14)
            ts=[0.,.036,.12,.21,.34,.48,.61,.76,.85,.932,.974,1.]
            rows=[[face(x,t) for x in xs] for t in ts]
            if normal(face,.02,.5).dot(n(.02,.5))<0:rows.reverse()
            band(label+' '+title,rows,mat,thick,bevel)
        # A rolled lip catches a broken highlight above recessed leather piping.
        for sign in (-1,1):
            tube(label+' leather welt',[pad(sign,j/22,1.19) for j in range(23)],.00114,'leather',7)
            tube(label+' iron turn',[iron(sign,j/22,.78) for j in range(23)],.00065,'mail',7)
            tube(label+' folded edge',[iron(x,0 if sign==-1 else 1,.61) for x in grid(17)],.00093 if not small else .00076,'edge',8)
            if not small:
                for i in range(9):
                    mid=.112+.095*i
                    tube(label+' stitch',[pad(sign*.986,mid+d,1.47+q) for d,q in [(-.031,-.46),(-.021,.12),(0,.31),(.021,.12),(.031,-.46)]],.00031,'Leather lace',5)
        for x in ((0.,) if small else (-.745,.745)):
            for t in ((.15,.83) if small else (.205,.827)):
                direction=n(x,t); p=iron(x,t,1.05)
                tuft(label+' stud',p,direction,.00172 if small else .00207,'iron')
        if small:return
        # Narrow ties pass through paired dark eyelets at the finger end.
        for x0 in (-.51,.53):
            for dx in (-.054,.054):
                x=x0+dx
                tuft(label+' eyelet',iron(x,.912,1),n(x,.912),.00173,'black')
                pts=[iron(x,t,h) for t,h in [(.902,.37),(.916,1.7),(.948,2.24),(.995,1.89),(1.024,.76),(1.042,-1.2),(1.035,-3.72)]]
                tube(label+' finger tie',pts,.00098,'Grip | binding',8)

    def build(self):
        wrist(self.g)
        self.jacket(self.back,'hand')
        self.jacket(self.thimble,'thumb',True)
        # Supple tabs connect the main plate to the wrist, and two smaller
        # cords let the thumb pivot free from the larger metacarpal plate.
        for i in (-1,1):
            def connect(x,t,h=0):
                a=self.g.at(self.g.cuff(-17.7,i*.5+x*.136,2.85+h))
                b=self.back(i*.46+x*.14,.074,1.15+h)
                axis=self.g.pole*cos(i*.5)+self.g.lateral*self.g.side*sin(i*.5)
                return a.lerp(b,t)+axis*(.00301*sin(t*pi)+.00109*sin(2*t*pi))
            band(self.label+'wrist hinge',[[connect(x,t) for x in (-1,-.68,0,.68,1)] for t in (0,.128,.205,.377,.513,.66,.817,1)],'leather',.00215,.00049)
            for j in (-1,1):
                tube(self.label+'wrist lace',[connect(.43*j,k/18,1.02-.82*exp(-((k-1)/3)**2)) for k in range(19)],.00081,'Leather lace',6)
            x=i*.454;t=.089
            n=(self.back(x,t,1)-self.back(x,t)).normalized()
            tuft(self.label+'wrist anchor',self.back(x,t,4.11),n,.00176,'mail')
            for row in (.474,.554):
                tube(self.label+'wrist thread',[connect(f,row,h) for f,h in [(-1.08,.52),(-.84,1.48),(-.41,1.85),(.24,1.91),(.86,1.48),(1.03,.49)]],.00046,'cord',6)
        for j in (0,1):
            p=self.back(.99,.4+.179*j,1.34);q=self.thimble(.51+.31*j,.082,1.17)
            mid=p.lerp(q,.6)+self.g.Z*.004+self.g.at((5.,-1.,0.))-self.g.origin
            v=(self.thimble(.51+.31*j,.082,2.17)-q).normalized()
            a=p.lerp(mid,.88);b=q+v*.00326
            def strap(t):
                return (1-t)**3*p+3*t*(1-t)**2*a+3*t*t*(1-t)*b+t**3*(q-.00071*v)
            tube(self.label+'thumb hinge',[strap(i/14) for i in range(15)],.00147,'Grip | binding',8)
