"""Five-splint shino-suneate on an open-backed textile foundation.

The five iron strips and mail without a standing knee extension follow the
construction in Akita City's record for 鉄地革包錆色漆塗三枚仏胴具足.
Profile, colours and ties are fitted to the Sand foot soldier series.
"""
from kit import *


def suneate(tag,s,shin,pt):
    prefix=tag+'Suneate | '
    pitch=.574
    up=shin.normalized()
    def lo(a):return .092+.057*(a/1.5)**2
    def hi(a):return .812-.056*(a/1.5)**2
    def cut(a,u):return lo(a)*(1-u)+hi(a)*u
    def pad(u,a,h):return pt(cut(a,u),a,h)
    # Leather-edged backing. The top and lower edges are cut away at the
    # corners to clear the knee flexors and the malleoli.
    def facing(u,x,h):
        a=x*1.526
        a*=1-.045*max(0,1-min(u,1-u)/.04)**2
        return pad(u,a,h)
    us=[0,.009,.023,.04]+[j/20 for j in range(1,20)]+[.96,.977,.991,1]
    xs=[j/16 for j in range(-16,17)]
    band(prefix+'padded foundation',[[facing(u,x,3.65) for x in xs] for u in us],
         'Suneate backing',.0037,.00055)
    for side in (-1,1):
        tube(prefix+'welt',[facing(u,side,4.25) for u in us],.00295,'Suneate welt',8)
        tube(prefix+'welt stitch',[facing(u,side*.956,5.52) for u in us],.00067,'Gaiter | braid',5)
        tube(prefix+'welt',[facing((1+side)/2,x,4.25) for x in xs],.00295,'Suneate welt',8)
        tube(prefix+'welt stitch',[facing(.5+side*.483,x,5.65) for x in xs],.00067,'Gaiter | braid',5)

    # Broad centre plate and shorter lateral splints. A rounded arris catches
    # the light, two return flanges fold into the padded foundation.
    profile=[(-1,5.1),(-1,6.55),(-.96,7.45),(-.87,7.92),(-.63,8.47),
             (-.12,10.31),(0,10.64),(.12,10.31),(.63,8.47),(.87,7.92),
             (.96,7.45),(1,6.55),(1,5.1),(.86,4.54),(0,4.15),(-.86,4.54)]
    steps=[0,.004,.012,.024,.045,.108,.18,.26,.34,.43,.52,.61,.70,.78,.87,.94,.976,.988,.996,1]
    for i in range(-2,3):
        center=i*pitch
        def plate(u,v,h):
            corner=max(0,1-min(u,1-u)/.024)
            width=(.224 if i else .24)-.012*cos(pi*u)
            a=center+width*v*(1-.27*corner**2)
            end=(.038+.012*abs(i)+.009*v*v)
            t=cut(a,end+(1-2*end)*u)
            return pt(t,a,h-.94*max(0,1-min(u,1-u)/.004))
        surface(prefix+'iron splint %02d'%(i+3),[[plate(u,v,h) for v,h in profile]
                for u in steps],'Suneate iron',caps=True)
        tube(prefix+'ridge',[plate(u,0,10.34) for u in steps[2:-2]],.00076,'Burnished ridge',6)
        for u in (.04,.96):
            origin=plate(u,0,10.15)
            normal=(plate(u,0,11)-origin).normalized()
            tube(prefix+'iron tack',[origin+.001*d*normal for d in (-.34,.6,1.7,2.1)],
                 [.00305,.003,.00215,.0011],'iron',10)
        # Broken, narrow areas of rubbed lacquer kept off the broad faces.
        for k in range(6):
            side=(-1)**(i+k)
            u=.075+.805*((.618*k+.135*i+.097*s)%1)
            length=.008+.024*(.5+.5*sin(6*i+11*k+s))
            tube(prefix+'Friction',[plate(u+length*f,side*(.90+.036*sin(k+6*f)),7.82)
                 for f in (0,.23,.69,1)], [.00012,.00053,.00048,.00009],'iron',5)

    # Round links joined by edge-on oval links. Keep all links of one leg in
    # one mesh for editing and omit them together in the low-detail export.
    vs=[]; faces=[]
    def link(c,x,y,a,b,r):
        z=x.cross(y).normalized(); base=len(vs)
        for j in range(9):
            t=tau*j/9; d=x*cos(t)+y*sin(t)
            for k in range(4):
                q=tau*k/4
                vs.append(c+a*x*cos(t)+b*y*sin(t)+r*(d*cos(q)+z*sin(q)))
                m=base+4*j; n=base+4*((j+1)%9)
                faces.append((m+k,n+k,n+(k+1)%4,m+(k+1)%4))
    for j in range(-2,2):
        angle=(j+.5)*pitch
        start=.071+.012*abs(j+.5); stop=1-start
        count=round((pad(stop,angle,7)-pad(start,angle,7)).length/.0083)
        for k in range(2*count+1):
            u=start+(stop-start)*k/(2*count)
            c=pad(u,angle,7.35)
            vertical=(pad(u+.002,angle,7.35)-c).normalized()
            n=(pad(u,angle,8.35)-c).normalized()
            tangent=vertical.cross(n).normalized()
            radial=tangent.cross(vertical)
            if k%2:
                link(c,(radial+.27*tangent).normalized(),vertical,.00213,.00345,.00064)
            else:
                link(c,tangent,vertical,.00345,.00347,.00074)
    mesh(prefix+'kusari',vs,faces,'Kusari wire')

    # Two independent flattened woven tapes, carrying their tension over the
    # crowns and then dropping to follow the bare linen at the back of the calf.
    for k,(level,rake,width) in enumerate([(.247,.018,.035),(.642,-.016,.039)]):
        def strap(a,dy=0,lift=0):
            f=max(0,min(1,(cos(a)+.56)/.88))
            t=level+dy*width+s*rake*sin(a+.12*s)+.003*sin(a*3+k+2*s)
            h=4.25+8.27*f*f*(3-2*f)-.68*f*sin(pi*a/pitch)**2
            return pt(t,a,h+lift)
        angles=[tau*j/72 for j in range(72)]
        surface(prefix+'hemp tape',[[strap(a,y,h) for a in angles] for y,h in
                [(-.51,-1.41),(-.52,-.44),(-.43,.71),(-.23,.69),(0,.47),(.23,.69),(.43,.71),(.52,-.44),(.51,-1.41)]],
                'Suneate hemp')
        for side in (-1,1):
            loop(prefix+'binding edge',[strap(a,side*.394,.68) for a in angles],.00092,'Suneate stitch',6)
        loop(prefix+'binding edge',[strap(a,0,.47) for a in angles],.00066,'Gaiter | facing',5)
        # Knots clear the facing on the outside. Let the two tails sit at
        # different lengths, with a slightly frayed finish at the cut.
        a=s*(1.913+.104*k)
        origin=strap(a)
        out=(strap(a,0,1)-origin).normalized()
        fwd=out.cross(up)*s
        def tie(coords):
            return [origin+.001*(fwd*x+out*y+up*z) for x,y,z in coords]
        tube(prefix+'knot',spline(tie([(-12,-.6,-2),(-4,3,-2),(-5,7,4),(1,8,6),
             (5,5,4),(4,5,-3),(-2,7,-5),(-5,3,2),(9,0,4)]),3),.0039,'Suneate hemp',8)
        for side in (-1,1):
            tip=22+12*k+side*5+s*2
            tail=tie([(1,5,2),(10*side,5,4),(14*side,4,0),(12*side,5,-5),
                      (5*side,5,-4),(6*side,6,-12),(side*10,7,-tip)])
            tube(prefix+'side tie',spline(tail,3),.00268,'Suneate hemp',7)
            tube(prefix+'side tie',tail[-2:],[.0026,.0034],'Gaiter | braid',7)
            for j in range(-1,2):
                tube(prefix+'side tie',[tail[-1]+fwd*j*.00145,tail[-1]+fwd*j*.0024-up*(.0036+.0008*j)],
                     [.00128,.00055],'Suneate stitch',5)

