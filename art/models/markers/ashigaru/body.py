"""Layered okegawa-dō, swinging kusazuri and sleeved arms."""
from kit import *

def local(z,x,y):
    # Torsion toward the leading shoulder and the forward shift of weight.
    a=radians(-24-10*min(1,max(0,(z-.815)/.42)))
    return V((x*cos(a)-y*sin(a),y*cos(a)+x*sin(a)-.211*(z-.81),z))

def section(z,a,w,h):
    return local(z,w*sin(a),-h*cos(a))

def ring(z,w,h,n=44):
    return [section(z,tau*i/n,w,h) for i in range(n)]

def body():
    # Undershirt and collar
    rows=[(.77,.164,.113),(.88,.164,.125),(.998,.157,.113),(1.118,.186,.123),
          (1.194,.213,.135),(1.258,.229,.117),(1.29,.219,.103),(1.319,.163,.097),
          (1.34,.115,.086),(1.35,.08,.07)]
    surface('Kosode | quilted core',[ring(*s) for s in rows],'cloth',caps=True,sub=1)
    tube('Neck',[local(1.25,0,0),local(1.301,0,0),(.008,-.13,1.35),(.014,-.151,1.454)],[.095,.082,.066,.062],'skin',24)
    for i in range(2):
        s=1 if i else -1
        path=[(.005,.091,1.347),(.072,.062,1.351),(.10,.012,1.344),(.096,-.053,1.327),(.072,-.094,1.315),(.033,-.115,1.292),(-.012,-.114,1.258),(-.047,-.109,1.241)]
        def edge(k):
            return spline([local(z+.019*k,(x-.008*k)*s,y+.003*k-.009*i) for x,y,z in path],4)
        band('Eri | crossed collar',[edge(k) for k in (-1,0,1)],'silk' if i else 'twill',.008,.002)
        tube('Eri | piping',edge(1),.0028,'linen',7)
    # Articulated lames. A shallow arch cut under the arms leaves the sleeve free.
    for i in range(7):
        z0=.897+.047*i
        w=[.177,.178,.181,.189,.201,.213,.219][i]; h=[.140,.139,.139,.146,.153,.158,.161][i]
        def lame(a,t):
            l=(i+t)/7
            cut=max(0,(i+t-4.7)/2.3)**1.25 * abs(sin(a))**3
            z=z0+.060*t-.074*cut+.008*l*cos(2*a)
            trim=.008*(1-t)+.0018*sin(pi*t)
            return section(z,a,w+trim-.011*cut,h+trim)
        row=lambda t:[lame(tau*j/56,t) for j in range(56)]
        surface('Dō | plate %02d'%i,[row(0),row(.093),row(.84),row(1)],'lacquer',caps=True,bevel=.0021)
        loop('Dō | edge',row(.035),.0019,'edge',6)
        for a in [-2.64,-1.89,-1.21,-.67,.67,1.21,1.89,2.64]:
            if i>=5 and abs(sin(a))>.87: continue
            p=lame(a,.38)
            ell('Hoshi',p,(.0052,.0052,.0052),'iron',9,6)
        if i==6:
            for side in (-1,1):
                tube('Dō | collar roll',[lame(side*(.78+j*.053),.96) for j in range(31)],.005,'mail',9)
    # Front and rear upper breast plate, shoulder bridges
    for back in (False,True):
        def mune(t,k):
            x=t*(.176-.036*k)
            z=1.204-.036*t*t+k*(.081+.055*t*t-.009*cos(pi*t))
            y=(1 if back else -1)*(.179-.021*k-.05*t*t)
            return local(z,x,y)
        ts=[i/15 for i in range(-15,16)]
        band('Mune-ita | upper plate',[[mune(t,k) for t in ts] for k in [0,.3,.6,.92,1]],'lacquer',.009,.002)
        for k in (0,1): tube('Mune-ita | rolled welt',[mune(t,k) for t in ts],.0048,'edge',8)
        for t in (-1,1): tube('Binding',[mune(t,k) for k in (0,.3,.6,.9,1)],.004,'edge')
        for t in (-.81,-.39,.39,.81):
            ell('Rivet',mune(t,.48),(.007,.007,.007),'iron',10,6)
    for s in (-1,1):
        def bridge(k,x):
            z=1.255+.086*sin(k*pi)-.01*x
            return local(z,(.139+.028*x)*s,-.133*cos(pi*k))
        ks=[j/18 for j in range(19)]
        band('Watagami | bridge',[[bridge(k,x) for x in (-1,0,1)] for k in ks],'lacquer',.013,.0025)
        for x in (-1,1): tube('Watagami | rim',[bridge(k,x) for k in ks],.0044,'edge')
        at=local(1.257,.122*s,-.15)
        for dx in (-.013,.013):
            tube('Kohaze | knot',spline([local(1.309,.14*s+dx,-.118),local(1.287,.137*s+dx,-.148),local(1.25,.12*s+dx,-.152),local(1.238,.12*s,-.135)]),.005,'cord')
        tube('Kohaze | toggle',[at+V((-.026,.013,0)),at+V((.026,-.013,0))],.0075,'iron',10)
    # Woven obi with a wrapped square knot and loose tabs
    surface('Obi',[ring(z,w,h) for z,w,h in [(.856,.183,.145),(.868,.194,.155),(.886,.189,.150),(.920,.191,.153),(.931,.185,.146)]],'twill',caps=True)
    for j in range(4):
        ps=[section(.87+.015*j+.005*sin(2*a+1.5*j),a,.194,.155) for a in [tau*i/60 for i in range(60)]]
        loop('Obi | turns',ps,.0085,'linen' if j in (0,2) else 'cord',8)
    for s in (-1,1):
        points=[local(.896,.024*s,-.155),local(.914,-.012*s,-.18),local(.888,-.033*s,-.18),local(.876,-.042*s,-.171),local(.827,-.067*s,-.221),local(.785,-.071*s,-.239)]
        tube('Obi | end',spline(points),.0105,'linen',10)
        tube('Obi | end knot',points[-2:], [.011,.014],'cord',9)
        tube('Obi | fringe',[points[-1],points[-1]+V((-.003,-.024,-.038))],[.009,.016],'linen',10)
    for i in range(3):
        x=(i-1)*.012
        tube('Obi | knot turn',spline([local(.878,x,-.167),local(.89,x,-.189),local(.917,x,-.178),local(.912,x,-.155)]),.008,'linen' if i!=1 else 'cord',8)
    tube('Obi | knot',spline([local(.892,-.03,-.169),local(.904,.002,-.192),local(.892,.03,-.169)]),.015,'cord',10)

def skirt():
    # Each of eight tassets fans independently over the bent thighs.
    for i in range(8):
        phi=radians(-23+45*i)
        def panel(a,t,offset=0):
            # world azimuth a, local azimuth offset from front of belt
            b=phi+a*.378
            c=cos(b); s=sin(b)
            lift=(.062*max(0,cos(phi-.49))**4+.023*max(0,cos(phi+1.4))**4)
            x=(.186+.12*t)*s+.017*t-.042*max(0,-s)**2*min(t*2.8,1)
            y=-(.154+.070*t)*c-.014+.019*max(0,-c)*min(t*3,1)
            # Front flares across the advanced left leg
            y-=t*(.128*max(c,0)**2*max(0,cos(b-.59))+.032*max(c,0))
            x+=.042*t*max(0,cos(b-.56))**4
            z=.871-(.298-lift)*t+.008*a*a*t
            return V((x+offset*s,y-offset*c,z))
        for j in range(5):
            def slat(a,v):return panel(a,(j+1.14-v*1.14)/5,.014-.011*v)
            az=[k/5 for k in range(-5,6)]
            band('Kusazuri | %d.%d'%(i,j),[[slat(a,v) for a in az] for v in (0,.5,1)],'lacquer',.005,.0016)
            tube('Kusazuri | edge',[slat(a,.022) for a in az],.00285,'edge',6)
            for a in (-.77,.77):
                ell('Tack',slat(a,.35),(.0047,)*3,'iron',8,5)
            for a in (-.53,.53):
                if j==4: continue
                for d in (-.052,.052):
                    pts=[panel(a+d,(j+v)/5,r) for v,r in [(.73,.008),(.82,.017),(1.12,.017),(1.25,.011),(1.31,.003)]]
                    tube('Odoshi | braid',pts,.00335,'clothDark',6)


