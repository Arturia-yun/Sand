"""Loan armour. The archer's left side (+X) is hinged, the right side tied."""
from kit import *


def build():
    paint('Aged copper', '937459', .45, .53)
    paint('Braided hemp', 'b3a17b', .77)
    paint('Indigo tape', '353c42', .74)
    paint('Shoulder binding', 'd3c6a9', .76)

    def frame(x, y, z):
        # A small spinal rotation carries the left shoulder forward.
        t = min(1, max(0, (z - .972) / .381))
        b = -.117 * t
        # Keep the raised lead shoulder and its toggle clear of the string.
        lead = .006*max(0,min(1,(x-.025)/.061))*max(0,min(1,(z-1.232)/.077))
        return V((x*cos(b)-y*sin(b), y*cos(b)+x*sin(b)-.016*t+lead, z))

    def ring(z, w, h):
        return [frame(w*sin(tau*j/48), -h*cos(tau*j/48), z) for j in range(48)]

    # Linen tucked into the waist under the skirt, ribcage and shoulder line.
    body = [(.803,.143,.107),(.84,.156,.115),(.91,.154,.116),(.98,.142,.102),
            (1.076,.139,.098),(1.171,.158,.109),(1.237,.166,.112),
            (1.279,.167,.111),(1.32,.186,.099),(1.351,.182,.093),
            (1.372,.159,.082),(1.39,.126,.074),(1.403,.078,.068),(1.407,.064,.065)]
    surface('Kosode | quilted core', [ring(*p) for p in body], 'cloth', caps=True, sub=1)
    # One folded band from the lower lapel around the nape to the upper lapel.
    # Use a continuous tangent at the back of the neck and tuck both ends in.
    collar = [(0,.051,1.415),(.033,.042,1.413),(.055,.022,1.409),
              (.068,-.010,1.403),(.066,-.049,1.392),(.054,-.079,1.379),
              (.023,-.097,1.357),(-.009,-.105,1.335),
              (-.046,-.109,1.308),(-.065,-.099,1.293)]
    def eri(v):
        path=[]
        for j in range(1-len(collar),len(collar)):
            side = 1 if j>=0 else -1
            n = abs(j)
            x,y,z = collar[n]
            f=min(1,n/5)
            roll=.0013*(1-v*v)
            dx=(roll-.008*v)*min(1,n/3)
            dy=(-.008+.011*f)*v-.004*side*f*(n/9)
            path.append(frame((x+dx)*side, y+dy+roll*(1-2*f), z+(.019-.002*f)*v))
        return spline(path,5)
    band('Eri | crossed collar', [eri(k) for k in (-1,-.7,0,.7,1)], 'twill',.006,.0014)
    tube('Eri | piping', eri(.96), .0025, 'linen', 7)
    tube('Eri | piping', eri(-.94), .0022, 'clothDark', 7)

    # Each side of the yokohagi dō has six overlapping, cambered lames.
    # There is a slight hollow above the obi, with broadening over the ribs.
    widths = (.155,.155,.153,.16,.172,.182,.185)
    depths = (.119,.117,.115,.118,.124,.128,.129)

    def plate(i, a, v):
        f = i+v
        w = widths[i] + (widths[i+1]-widths[i])*v
        h = depths[i] + (depths[i+1]-depths[i])*v
        roll = .0053*(1-v)+.0011*sin(pi*v)
        z = .955 + .055*f + .005*(f/6)*cos(2*a) - .036*(max(f-4,0)/2)**1.23*sin(a)**4
        return frame((w+roll)*sin(a), -(h+roll)*cos(a), z)

    for i in range(6):
        for back in (False,True):
            start = pi/2 if back else -pi/2
            angles = [start+.005 + (pi-.01)*j/32 for j in range(33)]
            def row(v):
                return [plate(i,a,v) for a in angles]
            band('Dō | plate %d %s'%(i+1,'rear' if back else 'front'),
                 [row(v) for v in (0,.1,.65,1.06)],'lacquer',.0048,.0012)
            if i:
                tube('Dō | edge',row(.022),.0027,'edge',6)
            for b in (-1.21,-.62,.62,1.21):
                a = start+pi/2+b
                p = plate(i,a,.215 if i else .812)
                p += V((sin(a),-cos(a),0))*.002
                ell('Hoshi | peened iron',p,(.0037,)*3,'iron',8,5)
            if i==5:
                tube('Dō | collar roll',row(1.05),.0034,'mail',9)

    # Hinged on the left, closed with cords on the right. These narrow facings
    # sit over the real split between the front and back sections.
    for s in (-1,1):
        def side(i,t,b=0,dr=0):
            return plate(i,s*pi/2+b,t) + V((s*(.0045+dr),0,0))
        band('Dō | lateral facing',[[side(i,t,b) for b in (-.072,0,.072)]
                                      for i in range(6) for t in (.05,.94)],'mail',.003,.0009)
        for i in range(1,6):
            if s>0:
                for lo,hi in [(.055,.46),(.5,.94)]:
                    tube('Dō | hinge',[side(i,lo),side(i,hi)],.0047,'iron',10)
                for b in (-.061,.061):
                    ell('Hoshi | hinge',side(i,.23,b,.0017),(.0028,)*3,'Aged copper',8,4)
            elif i in (2,4):
                for b in (-.148,.148):
                    tube('Dō | fastening loop',spline([side(i,.28,b),side(i,.43,b,.006),
                         side(i,.67,b,.006),side(i,.79,b)]),.0037,'iron',7)
                for k in (-1,1):
                    tube('Dō | side lacing',spline([side(i,.5+k*.1,-.18),side(i,.5+k*.13,-.14,.002),
                         side(i,.52+k*.08,0,.008),side(i,.5+k*.1,.145,.003),side(i,.5+k*.11,.18)]),
                         .003,'Braided hemp',7)
                origin = side(i,.5,0,.011)
                ell('Dō | closure',origin,(.008,.009,.007),'Braided hemp',10,6)
                for k in (-1,1):
                    tube('Dō | side tie',spline([origin,origin+V((-.005,k*.008,-.009)),
                         origin+V((0,k*.015,-.035)),origin+V((.001,k*.017,-.053-k*.009))]),
                         .0032,'Braided hemp',7)

    # Upper breast and back: the edge rises at both shoulder buckles.
    def bib(s,u,v):
        top = (1.339 if s<0 else 1.36)+.022*u*u
        bot = 1.28-.031*u*u
        h = .136-.049*u*u-.016*v+.012*v*u*u-.015*u**6*(1-v)
        if s>0:
            h -= .006*v
        return frame((.16-.036*v)*u,s*h,bot+(top-bot)*v)

    us = [i/14 for i in range(-14,15)]
    for s in (-1,1):
        band('Mune-ita | upper plate',[[bib(s,u,v) for u in us] for v in (0,.31,.72,.93,1)],
             'lacquer',.006,.0018)
        for k in (0,1):
            tube('Mune-ita | rolled welt',[bib(s,u,k) for u in us],.0035,'edge',9)
        for u in (-1,1):
            tube('Mune-ita | armhole',[bib(s,u,t/8) for t in range(9)],.003,'mail',8)
        for u in (-.79,-.31,.31,.79):
            p = bib(s,u,.32)+V((.002*u,.0025*s,0))
            ell('Rivet | mune',p,(.0042,)*3,'iron',9,6)

    for s in (-1,1):
        # The scalloped shoulder bridge follows the trapezius rather than
        # ending on top of the sleeve.
        path = [(.106,-.112,1.33),(.107,-.101,1.357),(.108,-.078,1.383),
                (.109,-.05,1.404),(.109,-.019,1.414),(.11,.017,1.413),
                (.111,.054,1.399),(.11,.079,1.38),(.108,.094,1.353),(.108,.098,1.333)]
        def bridge(u):
            return spline([frame(s*(x+.019*u),y*(1-.12*u),z-.007*u-.0017*u*u) for x,y,z in path],3)
        band('Watagami | shoulder bridge',[bridge(u) for u in (-1,-.5,0,.5,1)],'lacquer',.009,.0017)
        for u in (-1,1):
            tube('Watagami | rim',bridge(u),.0036,'edge',8)
        # Bronze eyelets and bone toggle secured with a doubled hemp loop.
        for k in (-1,1):
            p = frame(s*(.102+k*.009),-.106+k*.003,1.363)
            ell('Kohaze | eyelet',p,(.006,.0045,.0065),'Aged copper',12,7)
            tube('Kohaze | doubled loop',spline([p,frame(s*(.102+k*.009),-.116+k*.003,1.352),
                 frame(s*(.104+.009*k),-.126+k*.004,1.327),frame(s*.104,-.126,1.317),
                 frame(s*.104,-.116,1.321)]),.0036,'Shoulder binding',8)
        tube('Kohaze | toggle',[frame(s*(.104+u*.024),-.12+.009*u,1.329+.002*u)
              for u in (-1,-.9,-.62,.62,.9,1)],[.004,.006,.005,.005,.006,.004],'iron',12)
        for u in (-.78,.78):
            p = frame(s*(.104+u*.024),-.12+.009*u,1.329+.002*u)
            ell('Kohaze | collar',p,(.003,.0065,.0065),'Aged copper',10,7)

    # Two folded turns of hemp and a cord tied off just off centre.
    surface('Obi | foundation',[ring(z,w,h) for z,w,h in [(.932,.158,.121),(.937,.166,.13),
           (.953,.166,.13),(.981,.165,.13),(.992,.159,.125)]],'twill',caps=True)
    for j in range(3):
        pts = [frame(.166*sin(a),-.131*cos(a),.945+j*.017+.003*sin(2*a+j)+.0018*cos(a*5))
               for a in [tau*k/72 for k in range(72)]]
        loop('Obi | wrap',pts,.0078,'linen' if j!=1 else 'Braided hemp',9)
    def knot(x,y,z):
        return V((-.027+x,-.136+y,.961+z))
    for s in (-1,1):
        tube('Obi | wrapped knot',spline([knot(-.032*s,.003,.006*s),knot(-.017*s,-.006,.01*s),
             knot(.006*s,-.009,.009*s),knot(.019*s,-.007,0),knot(.018*s,-.01,-.009*s),
             knot(.006*s,-.014,-.011*s),knot(-.004*s,-.015,0),knot(-.009*s,-.011,.012*s)]),
             .0069,'linen',9)
        tail = [knot(.005*s,-.011,-.003),knot(.02*s,-.012,-.014),knot(.029*s,-.01,-.038),
                knot(.031*s,-.015,-.059),knot(.04*s,-.022,-.087+.01*s)]
        tube('Obi | tie',spline(tail,4),.0062,'linen',9)
        tip=tail[-1]
        tube('Obi | end knot',[tip+V((0,0,.006)),tip,tip+V((0,0,-.006))],
             [.0067,.0088,.0068],'Braided hemp',10)
        tube('Obi | fringe',[tip+V((0,0,-.006)),tip+V((.004*s,-.007,-.028))],
             [.005,.012],'linen',10)

    # The six independently suspended tassets have four overlapping rows.
    # The centre sections flare less, leaving room beside each bent thigh.
    for i in range(6):
        phi = tau*i/6
        def panel(u,t,off=0):
            unit = max(0,min(1,t))
            v = .19 + .81*t
            half = .485 - (.057+.039*abs(cos(phi))) * unit
            a = phi + half*u + .021*sin(phi*2+.4)*unit
            z = .885-.218*t + (.014*sin(phi)**2+.004*u*u+.0035*sin(phi))*unit
            width = .162+.113*v+.009*sin(v*pi)
            depth = .123+.053*v+.008*sin(v*pi)
            return V(((width+off)*sin(a),-(depth+off)*cos(a)-.005*unit,z))

        for u in (-.64,.64):
            for dx in (-.055,.055):
                a=u+dx
                pts=[panel(a,t,r) for t,r in [(-.28,.007),(-.22,.006),(-.13,.005),
                     (-.04,.004),(.008,.007),(.041,.008),(.074,.0)]]
                tube('Odoshi | suspension',spline(pts,2),.0038,'Braided hemp',7)
                ell('Tack | suspension eye',panel(a,.069,.003),(.005,)*3,'mail',8,5)

        for j in range(4):
            def slat(u,h):
                t=(j+(1-h)*(1.14 if j<3 else 1))/4
                return panel(u,t,.002+.0072*(1-h)+.0012*sin(pi*h))
            us = [k/6 for k in range(-6,7)]
            band('Kusazuri | %d.%d'%(i+1,j+1),[[slat(u,h) for u in us]
                 for h in (0,.16,.76,1)],'lacquer',.0046,.0014)
            tube('Kusazuri | edge',[slat(u,.017) for u in us],.0026,'edge',6)
            if j == 0:
                tube('Kusazuri | header',[slat(u,.994) for u in us],.0026,'mail',6)
            if j == 3:
                tube('Kusazuri | bound hem',[slat(u,.05) for u in us],.004,'Indigo tape',7)
                for u in (-.82,-.59,0,.59,.82):
                    ell('Tack | skirt bottom',slat(u,.22),(.0037,)*3,'Aged copper',8,5)
            else:
                for u in (-.64,.64):
                    for dx in (-.052,.052):
                        a = u+dx
                        pts = [panel(a,(j+t)/4,r) for t,r in [(.65,.004),(.709,.012),
                               (.84,.015),(1.05,.016),(1.15,.014),(1.26,.01),(1.32,.004)]]
                        tube('Odoshi | braid',pts,.00355,'Braided hemp',7)
                        ell('Tack | lacing hole',pts[0],(.0048,)*3,'mail',8,5)
