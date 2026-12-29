"""The shoulder line, articulated sleeves and the thumb draw."""
from archery import *
from fittings import grip

LS=V((.178,-.040,1.355)); LE=V((.449,-.121,1.382)); LW=GRIP-F*.076-R*.025-U*.027
RS=V((-.178,.004,1.355)); RE=V((-.444,-.121,1.474)); RW=NOCK-F*.107+R*.014-U*.024
CHIN=V((-.002,-.074,1.431))
HEAD=Matrix.Translation(CHIN) @ Matrix.Rotation(radians(73),4,'Z') @ Matrix.Rotation(radians(1.4),4,'X')

def neck():
    # The upper section follows the skull, while the concealed base remains
    # centred in the kosode. The occipital join ends inside the portrait mesh.
    rows=[]
    sections=[(1.348,0,-.020,.061,.049,0),
              (1.373,-.003,-.026,.055,.046,.17),
              (1.399,-.009,-.036,.048,.043,.40),
              (1.423,-.015,-.046,.044,.041,.65),
              (1.447,-.021,-.054,.043,.040,.83),
              (1.471,-.026,-.061,.043,.039,.96),
              (1.491,-.029,-.065,.044,.039,1),
              (1.510,-.030,-.066,.041,.035,1)]
    for z,x,y,w,d,turn in sections:
        a=radians(73)*turn;ring=[]
        for i in range(64):
            q=tau*i/64
            # Shallow paired sternocleidomastoid planes, no separate cords.
            hollow=.0014*exp(-((z-1.439)/.044)**2)*cos(2*q+.30)
            xx=(w+hollow)*sin(q);yy=-(d+hollow)*cos(q)
            ring.append((x+xx*cos(a)-yy*sin(a),y+xx*sin(a)+yy*cos(a),z))
        rows.append(ring)
    surface('Neck | turned',rows,'skin',caps=True,sub=2)

def arms():
    for s,S,E,W in [(1,LS,LE,LW),(-1,RS,RE,RW)]:
        a=(E-S).normalized(); b=(W-E).normalized()
        def get(rows,t):
            for (x,r),(x1,r1) in zip(rows,rows[1:]):
                if t<=x1:return r+(r1-r)*(t-x)/(x1-x)
            return rows[-1][-1]
        # The shaped kote is a continuous fabric foundation. Pull it smooth above
        # the arm, with the small amount of free fabric on the underside.
        paint('Kote silk','827e70',.82)
        paint('Kote backing','626361',.79)
        paint('Kote piping','464542',.8)
        paint('Kote seam','ada186',.75)
        profile=[(-.31,.018),(-.24,.049),(-.11,.066),(.02,.069),(.18,.066),(.37,.059),(.52,.057),(.68,.052),(.815,.047),(.95,.044),(1,.044),(1.075,.036),(1.13,.010)]
        u,v=basis(a,(0,0,1))
        def sleeve(t,q,pad=0):
            c=cos(q); k=sin(q); az=q+.32*s
            r=get(profile,t)
            hang=max(0,sin((t+.16)*pi/.99))**1.3
            r+=.00145*cos(6*az+1.9*t)+.0010*sin(9*az-2.3*t)
            r+=.007*hang*max(0,-c)**1.6
            # Two long, shallow bias folds from the back seam. Short folds at flexion only.
            for m in (1,-1):
                r+=exp(-((t-.51)/.38)**2)*(.0027*exp(-((c+.19*m+.48*t)/.23)**2)-.0033*exp(-((c+.31*m+.45*t)/.16)**2))
            for j,p in enumerate((.127,.76,.902)):
                d=t-p-(.195 if not j else .107)*sin(q+j*1.9)-.037*cos(q*2+s)
                r+=(.0031*exp(-((d+.039)/.049)**2)-.0052*exp(-(d/.032)**2))*(.56-.39*c)
            center=S.lerp(E,t)-Z*(.003+.008*hang)+b*.003*max(0,t)**4
            return center+(r+pad)*(u*c+v*k*.94)
        surface('Kote | upper fabric',[[sleeve(-.31+1.44*j/48,tau*i/40) for i in range(40)] for j in range(49)],'Kote silk',caps=True,sub=1)
        # A dark outer panel supports the short, sewn-on splints.
        def tab(t,q,h):return sleeve(t,(q+.52)*s+.07,h)
        ts=[.036,.084,.146,.245,.37,.50,.616,.683,.752]
        def edge(t):return .93+.19*sin(pi*(t-.036)/.716)
        band('Kote | backing',[[tab(t,edge(t)*j/12,.00125) for j in range(-12,13)] for t in ts],'Kote backing',.0015,.00045)
        for m in (-1,1):
            tube('Kote | piping',[tab(t,edge(t)*m,.0026) for t in ts],.0015,'Kote piping',6)
            tube('Kote | seam',[tab(t,(edge(t)-.061)*m,.0028) for t in ts],.00057,'Kote seam',5)
        for j in range(-2,3):
            p=j*.358
            t0=.138+abs(j)*.032;t1=.672-abs(j)*.022
            steps=[t0,t0+.018,.29,.355,.42,.49,.54,t1-.018,t1]
            def splint(t,v):return tab(t,p+v*.127*(.78 if t==t0 or t==t1 else 1),.0049-.0018*abs(v))
            band('Kote | splint',[[splint(t,d) for d in (-1,0,1)] for t in steps],'lacquer',.0022,.00072)
            for t in [t0+.034,t1-.034]:
                ell('Kote | iron tack',splint(t,0),(.00205,)*3,'iron',8,5)
        tube('Kosode | sleeve seam',[sleeve(i/36,pi-.54*s,.0005) for i in range(37)],.00135,'Kote piping',6)
        # The elbow turns inside a cloth gusset. An inset iron cap protects the point.
        outward=(a-b).normalized() if s<0 else V((0,.75,-.66)).normalized()
        e1,e2=basis(outward,(0,0,1))
        def cap(radius,height):return [E+outward*height+radius*(e1*cos(tau*i/24)+e2*sin(tau*i/24)*1.16) for i in range(24)]
        surface('Kote | elbow cop',[cap(r,h) for r,h in [(.016,.017),(.039,.029),(.038,.035),(.031,.043),(.017,.049),(.005,.05)]],'lacquer',caps=True)
        loop('Kote | elbow rim',cap(.037,.036),.0017,'mail',7)
        # Flat and tilted alternating mail rings over the mobile elbow zone.
        points=[]; faces=[]
        def ringmail(c,e,f,n,odd):
            offset=len(points)
            x=(e+n*(.98 if odd else -.07)).normalized()
            g=x.cross(f).normalized()
            for j in range(8):
                r=x*cos(j*tau/8)+f*sin(j*tau/8)
                for i in range(4):
                    points.append(c+.0048*r+.00091*(r*cos(i*pi/2)+g*sin(i*pi/2)))
                    p=offset+j*4;q=offset+(j+1)%8*4
                    faces.append((p+i,p+(i+1)%4,q+(i+1)%4,q+i))
        for j in range(9):
            t=.727+j*.0265
            for i in range(-6,7):
                q=(i+.46*(j%2))*.159
                c=tab(t,q,.0026)
                n=(tab(t,q,.0036)-c).normalized()
                f=n.cross(a).normalized()
                e=f.cross(n).normalized()
                ringmail(c,e,f,n,(i+j)%2)
        mesh('Kote | kusari',points,faces,'mail')
        # An asymmetric set of dark-lacquer splints along the outside of the forearm.
        u,v=basis(b,(0,-.89,.56))
        def arm(t,q,k=0):
            r=get([(-.04,.029),(.03,.043),(.185,.046),(.31,.046),(.57,.041),(.8,.034),(1,.030)],t)+k
            return E.lerp(W,t)+r*(u*cos(q)+v*sin(q)*1.035)
        def row(t,k=0):return [arm(t,i*tau/32,k) for i in range(32)]
        surface('Kote | fitted linen',[row(-.04+1.04*i/22) for i in range(23)],'Kote backing',caps=True)
        for i in range(-3,4):
            q=i*.467
            low=.126+.012*abs(i); high=.907-.02*abs(i)
            ts=[low,.23,.31,.47,.57,.71,.8,high]
            band('Kote | splint',[[arm(t,q+k,.003+.0026*(1-abs(k)/.2)) for k in [-.205,-.1,0,.1,.205]] for t in ts],'lacquer',.003,.0009)
            tube('Kote | ridge',[arm(t,q,.006) for t in ts],.0011,'edge',5)
            for t in (low+.032,high-.032):ell('Kote | iron tack',arm(t,q,.006),(.0023,)*3,'iron',8,5)
        for t in (.092,.227,.731,.944):
            def fitted(x,pad):
                def thickness(q):return .0013+.0054*min(1,max(0,(cos(q)+.23)*4)) if .19<t<.87 else .002
                return [arm(x,q,thickness(q)+pad) for q in (j*tau/48 for j in range(48))]
            band('Kote | hemp binding',[fitted(t+w,0) for w in (-.017,.017)],'Kote piping' if t<.1 or t>.9 else 'Kote silk',.002,.0005,True)
            loop('Kote | binding edge',fitted(t+.015,.0011),.0011,'cord',6)
        tube('Kote | cuff',[E.lerp(W,.912),W],[.034,.032],'twill',24)

def push_hand():
    for name,c,r in [('Nail','c58765',.47),('Nail rim','d4a181',.5),('Grip crease','8c5236',.6),('Wrist cloth','c4b999',.71)]:paint(name,c,r)
    start=len(objects)
    grip(1,GRIP,LW,LE,U)
    for ob in objects[start:]:
        for v in ob.data.vertices:
            q=v.co-GRIP
            v.co-=U*.092*q.dot(U)

def draw_hand():
    # Right hand, palm turned inward. Thumb curls across the string below the nock.
    def p(x,y,z):return NOCK+(F*x+R*y+U*z)*.001
    def path(title,pts,r,mat):
        coords=spline([p(*q) for q in pts],4)
        radii=[.001*(a+(b-a)*j/4) for a,b in zip(r,r[1:]) for j in range(4)]+[.001*r[-1]]
        tube('Yugake | '+title,coords,radii,mat,14)
    sections=[(-130,12,-24,24,28),(-113,14,-24,28,30),(-95,14,-24,28,31),(-78,13,-24,27,36),(-52,16,-23,23,40),(-34,20,-22,20,42),(-24,23,-21,18,41),(-16,24,-20,12,37),(-12,26,-19,4,26)]
    def ring(x,y,z,w,h):
        return [p(x,y-w*copysign(abs(cos(tau*j/32))**.8,cos(tau*j/32)),z+h*copysign(abs(sin(tau*j/32))**.8,sin(tau*j/32))) for j in range(32)]
    surface('Yugake | deerskin palm',[ring(*row) for row in sections],'Draw leather',caps=True,sub=1)
    path('thumb stall',[(-70,2,-19),(-46,-4,-15),(-24,-11,-17),(-10,-12,-18),(5,-10,-18),(14,-1,-19),(13,8,-21),(9,14,-23)],[20,18,15,13,12,11,8,3],'Deerskin')
    path('index',[(-39,25,7),(-19,24,10),(-3,17.6,9),(9,17,4),(19,16,-6),(24,13,-12),(26,10,-16)],[12,12,10,9.7,9.2,7.1,2.6],'Deerskin')
    path('middle lock',[(-35,30,-11),(-16,32,-10),(-1,30,-14),(12,24,-22),(16,15,-29),(12,7,-34),(6,3,-35)],[11.6,11.4,11,10.6,10,8.4,2.5],'Deerskin')
    for i in range(2):
        a=i*6; z=-31-18*i
        path('folded fingers',[(-39,27,z),(-21-a,31,z),(-9-a,26,z-3),(-5-a,15,z-6),(-10-a,4,z-8),(-22-a,1,z-7),(-27-a,3,z-4)],[11,11,10,9,8,7.3,3],'skin')
    for j in range(4):
        x=-116+j*7
        surface('Yugake | tied cuff',[ring(x+k,14,-24,30+pad,33+j*.7+pad) for k,pad in [(0,-2),(1,0),(6,0),(7,-2)]],'leather' if j in (0,3) else 'Rawhide',caps=True)
    for i in (-1,1):path('stitch',[(-91,41,-24+i*8),(-69,39,-23+i*13),(-44,37,-22+i*19),(-31,36,-21+i*21)], [.64,.7,.8,.48],'Reed')
