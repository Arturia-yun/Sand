"""An uchigatana koshirae with a continuous shallow curve and proper fittings."""
from workshop import *

def build():
    throat=body_point(.852,.278,-.006)
    chord=V((.073,.974,-.214)).normalized()
    edge,side=basis(chord,UP)
    length=.699;sori=.019
    def at(t):return throat+chord*(length*t)+edge*(4*sori*t*(1-t))
    def frame(t):
        axis=(chord*length+edge*(4*sori*(1-2*t))).normalized()
        up=(edge-axis*axis.dot(edge)).normalized()
        return axis,up,axis.cross(up).normalized()
    def outline(t,scale=1,off=0):
        axis,up,cross=frame(t)
        w=(.0204-.0051*max(0,t))
        h=(.0104-.0022*max(0,t))
        cap=1.
        if t>.974:cap=sqrt(max(.001,1-((t-.974)/.027)**2))
        points=[]
        for j in range(40):
            a=tau*j/40
            # A shallow ridge along the mune, with a fuller edge side. The
            # broad flat faces keep the sheath from reading as a round rod.
            x=cos(a);y=sin(a)
            y=copysign(abs(y)**.68,y)
            points.append(at(t)+axis*off+scale*cap*(up*w*x+cross*h*y))
        return points
    ts=(0,.009,.025,.075,.16,.28,.41,.55,.69,.81,.9,.95,.974,.985,.993,.999,1.)
    surface('Saya | curved black sheath',[outline(t) for t in ts],'Sheath',caps=True)
    # Horn koiguchi and kojiri are small protective fittings, with a slim
    # iron accent. There is no ornamental brass cage around the throat.
    for title,t,span in [('koiguchi',.003,.005),('kojiri',.976,.011)]:
        surface('Saya | '+title,[outline(t+q,scale) for q,scale in ((-span,.99),(-span*.8,1.035),(span*.7,1.035),(span,1.))],'Sword horn',caps=True)
    closed_thread('Saya | koiguchi iron line',outline(.009,1.038),.00065,'Sword iron',7)
    axis,up,cross=frame(0)
    handle_length=.218
    def centre(t):
        # The tsuka follows the throat tangent, with a slight waist in its
        # silhouette. It remains aligned with the sheathed blade.
        return throat-axis*(.009+handle_length*(1-t))+up*(.0018*sin(pi*t))
    def grip(t,scale=1):
        waist=1-.10*sin(pi*t)
        return [centre(t)+scale*waist*(up*.0159*cos(tau*j/40)+cross*.0109*copysign(abs(sin(tau*j/40))**.76,sin(tau*j/40))) for j in range(40)]
    surface('Tsuka | ray skin',[grip(t) for t in (0,.025,.09,.23,.4,.58,.77,.93,.985,1)],'Sword same',caps=True)
    # Two flat silk tapes cross over the rayskin. The paired helical runs
    # form the small exposed diamonds on the broad faces of the handle.
    for sign in (-1,1):
        def wrap(t,k):
            a=pi/2+tau*8.5*t*sign;w=1-.10*sin(pi*t)
            c=asin(cos(a))*2/pi
            y=copysign(sqrt(max(0,1-c*c)),sin(a))
            lift=.00025*sign*cos(tau*8.5*t)
            return centre(t)+w*(up*(.01665+lift)*c+cross*(.01165+lift)*copysign(abs(y)**.76,y))+axis*(k*.0048)
        ribbon('Tsuka | crossed silk',[[wrap(j/440,k) for k in (-1,0,1)] for j in range(441)],'Sword silk',.00135,.00035)
    for title,t in [('kashira',.005),('fuchi',.985)]:
        surface('Tsuka | '+title,[grip(t+q,w) for q,w in ((-.024,.95),(-.018,1.055),(.018,1.055),(.024,.98))],'Sword iron',caps=True)
        closed_thread('Tsuka | fine inlay',grip(t+.012,1.06),.00048,'Old brass',6)
    # Flush menuki and mekugi sit between the wraps.
    for t in (.22,.69):
        p=centre(t)+cross*.0114
        pegged('Tsuka | mekugi',p,cross,.0022,.00065,'Old brass',9)
    for t,sign in ((.36,1),(.61,-1)):
        p=centre(t)+cross*sign*.0119
        tube('Tsuka | menuki',[p-axis*.01,p,p+axis*.01],[.0025,.0036,.0025],'Old brass',9)
    # A 4.6 mm iron tsuba, pierced for the auxiliary knife. The small
    # hitsu-ana is distinct from the concealed central nakago-ana.
    loops=[]
    loops.append([V((.0355*cos(tau*j/64),.0308*sin(tau*j/64),0)) for j in range(64)])
    loops.append([V((.0066*cos(-tau*j/24),.018+.0042*sin(-tau*j/24),0)) for j in range(24)])
    loops.append([V((.0058*cos(-tau*j/24),-.0175+.0041*sin(-tau*j/24),0)) for j in range(24)])
    points=[p for loop in loops for p in loop]
    triangles=tessellate_polygon(loops);n=len(points);verts=[];faces=[]
    for depth in (-.0061,-.0015):
        verts.extend(throat+axis*depth+up*p.x+cross*p.y for p in points)
    for tri in triangles:
        a,b,c=tri
        faces.extend(((a,c,b),(a+n,b+n,c+n)))
    k=0
    for loop in loops:
        m=len(loop)
        for j in range(m):
            a=k+j;b=k+(j+1)%m;faces.append((a,b,b+n,a+n))
        k+=m
    mesh('Tsuba | iron pierced guard',verts,faces,'Sword iron',smooth=False,bevel=.0006)
    closed_thread('Tsuba | dark rolled edge',[throat-axis*.0038+up*p.x+cross*p.y for p in loops[0]],.0008,'Sword horn',8)
    # Kurikata on the outward broad face. A flat sageo is tied back to the
    # obi instead of forming repeated doughnut-like collars on the saya.
    t=.115;ax,ex,sx=frame(t);out=RIGHT-ax*RIGHT.dot(ax);out.normalize()
    base=at(t)+out*.011
    rectangle=[base+ax*x+ex*y+out*z for x,y,z in [(-.011,-.005,0),(-.011,-.005,.007),(-.007,.005,.01),(.007,.005,.01),(.011,-.005,.007),(.011,-.005,0)]]
    tube('Saya | kurikata',spline(rectangle,3),.0027,'Sword horn',8)
    anchor=body_point(.872,.184,.006)
    for sign in (-1,1):
        ps=[base+ex*.002*sign+out*.009,base+ax*(.026*sign)+out*.014,anchor+UP*.006*sign,anchor+V((.011,.018*sign,-.014))]
        path=spline(ps,7)
        ribbon('Saya | sageo',[[p+ex*k*.0028 for k in (-1,0,1)] for p in path],'Navy braid',.0012,.0003)
    print('Katana sheath',length,'m, tsuka',handle_length,'m, sori',sori,'m',flush=True)
