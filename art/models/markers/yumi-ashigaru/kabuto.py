"""Plain late-Muromachi inspired zunari. All parts share the portrait frame."""
from kit import *
from upper import HEAD


def build():
    start=len(objects)
    paint('Kabuto lining','585145',.85)
    paint('Kabuto tape','aaa18c',.80)
    paint('Kabuto stitch','756b56',.82)
    # Three simple iron plates. The padded opening clears the ears and brow.
    def rim(a):return .123+.013*max(0,cos(a))-.009*max(0,-cos(a))
    def dome(a,t,pad=0):
        c=cos(t*pi/2);h=sin(t*pi/2)
        return V(((.085+pad)*c*sin(a),.008-(.102+pad)*c*cos(a),
                  rim(a)+(.239+pad-rim(a))*h))
    n=96;ts=[0,.014,.035,.065]+[.1+.85*i/30 for i in range(31)]+[.979,.993]
    shell=surface('Kabuto | three plate bowl',[[dome(tau*j/n,t) for j in range(n)] for t in ts],'lacquer')
    # Close the tiny crown before adding the inward thickness.
    data=shell.data;verts=[v.co[:] for v in data.vertices]+[(0,.008,.239)]
    faces=[tuple(p.vertices) for p in data.polygons]
    apex=len(verts)-1;offset=(len(ts)-1)*n
    faces.extend((offset+j,offset+(j+1)%n,apex) for j in range(n))
    data.clear_geometry();data.from_pydata(verts,[],faces);data.update()
    for p in data.polygons:p.use_smooth=True
    thick=shell.modifiers.new('Iron plate thickness','SOLIDIFY');thick.thickness=.0032;thick.offset=-1
    bevel=shell.modifiers.new('Hand finished rim','BEVEL');bevel.width=.00065;bevel.segments=2
    loop('Kabuto | rolled rim',[dome(tau*j/n,0) for j in range(n)],.0021,'mail',8)
    # Longitudinal joins of the central strip to the two side plates.
    for side in (-1,1):
        line=[]
        for i in range(65):
            b=pi*i/64;x=side*.030
            y=.008-.102*sqrt(1-(x/.085)**2)*cos(b)
            a=atan2(x,-(y-.008))
            h=sqrt(max(0,1-(x/.085)**2-((y-.008)/.102)**2))
            z=rim(a)+(.239-rim(a))*h+.0007
            line.append(V((x,y,z)))
        tube('Kabuto | plate join',line,.0008,'mail',6)
        for i in (7,22,43,57):
            ell('Kabuto | flush rivet',line[i],(.0019,.0019,.0011),'mail',10,6)
    # A low, unadorned mabisashi shelters the brow.
    visor=[]
    for v in (0,.09,.85,1):
        row=[]
        for j in range(41):
            a=-.91+1.82*j/40
            p=dome(a,0);p.y-=.023*v*(.5+.5*cos(a))
            p.x*=1+.065*v;p.z-=.0045*v+.0024*sin(pi*v)
            row.append(p)
        visor.append(row)
    band('Kabuto | plain mabisashi',visor,'lacquer',.0025,.0007)
    tube('Kabuto | peak edge',visor[-1],.0016,'mail',7)
    # Three compact neck lames. Their front opening leaves the draw unobstructed.
    for k in range(3):
        def guard(a,v):
            f=k+v;rad=.001+f*.0066
            return V(((.088+rad)*sin(a),.012-(.107+rad)*cos(a),
                      .121-.0175*f-.006*max(0,-cos(a))))
        angles=[1.13+(tau-2.26)*j/60 for j in range(61)]
        band('Kabuto | shikoro %d'%(k+1),[[guard(a,v) for a in angles] for v in (0,.08,.7,1.08)],'lacquer',.0026,.0007)
        tube('Kabuto | shikoro hem',[guard(a,1.02) for a in angles],.0017,'mail',7)
        for a in (1.38,1.72,2.22,2.72,3.56,4.06,4.56,4.90):
            for d in (-.022,.022):
                p=guard(a+d,.20);q=guard(a+d,.81)
                shift=V((sin(a),-cos(a),0))*.0024
                tube('Kabuto | short lacing',[p,p+shift,q+shift,q],.0016,'Kabuto stitch',6)
    loop('Kabuto | padded lining',[(.076*sin(tau*j/72),.008-.092*cos(tau*j/72),rim(tau*j/72)+.0005) for j in range(72)],.0064,'Kabuto lining',10)
    # Soft textile ties converge below the jaw and remain in the head frame.
    for side in (-1,1):
        path=spline([V((side*x,y,z)) for x,y,z in [(.078,-.009,.124),(.077,-.024,.100),
                   (.072,-.028,.070),(.062,-.031,.039),(.046,-.038,.014),
                   (.025,-.046,-.001),(0,-.051,-.006)]],5)
        # Flat bands have a 7 mm face and 1.3 mm backing.
        band('Kabuto | chin tie',[[p+V((0,-.0035,0)),p+V((0,.0035,0))] for p in path],'Kabuto tape',.0013,.00035)
    ell('Kabuto | underjaw knot',(0,-.051,-.007),(.0065,.007,.0055),'Kabuto stitch',14,9)
    for ob in objects[start:]:ob.data.transform(HEAD)
