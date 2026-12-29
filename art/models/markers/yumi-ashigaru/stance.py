"""Footing, five-splint shin defences and work trousers. Foot patterns in mm."""
from kit import *
from suneate import suneate
from trousers import trouser_rows


def build():
    z_axis = V((0, 0, 1))
    paint('straw', '806344', .88)
    paint('rush', 'bea373', .79)
    paint('tabi', 'b9b2a1', .86)
    paint('Gaiter | ash linen', '948974', .83)
    paint('Gaiter | facing', '726858', .8)
    paint('Gaiter | braid', 'bbab8a', .84)
    paint('Suneate backing', '3c3934', .81)
    paint('Suneate welt', '503b2f', .61)
    paint('Suneate hemp', 'b2a07d', .78)
    paint('Suneate stitch', 'd2bd98', .72)
    paint('Suneate iron', '232528', .374, .32)
    paint('Burnished ridge', '474849', .412, .52)
    paint('Kusari wire', '58554f', .438, .61)
    paint('Trousers | hemp', 'a7a69c', .85)

    def ease(x):
        a = min(1, max(0, x))
        return a*a*(3-2*a)

    def curve(keys, x):
        # Cubic cross sections retain the turn from the back of the calf to the knee.
        for i in range(len(keys)-1):
            if x <= keys[i+1][0]:
                break
        a, b, c, d = [keys[min(len(keys)-1, max(0, i+j))] for j in (-1, 0, 1, 2)]
        dt = c[0]-b[0]
        t = max(0, min(1, (x-b[0])/dt))
        return tuple(b[j] + ease(t)*(c[j]-b[j]) + t*(1-t)*dt*(
            (1-t)*(c[j]-a[j])/(c[0]-a[0]) - t*(d[j]-b[j])/(d[0]-b[0]))
            for j in range(1, len(a)))

    def footwear():
        # Outward-splayed feet. Local Y runs along the arch towards the toes.
        def at(x, y, z):
            return foot + .001*(right*x + front*y + z_axis*(z-143))

        def path(label, pts, radius, mat, n=7):
            tube(tag+label, spline([at(*q) for q in pts], 3), radius*.001, mat, n)

        # A hand-woven sole. Carry the plait round the projecting edge and turn
        # it back on the upper surface, leaving the contact patch perfectly flat.
        sole = [(-69, 2, 0), (-67, 15, 0), (-61, 29, 0), (-51, 37, 0),
                (-30, 41, 0), (-7, 41, 1), (22, 39, 4), (47, 42, 4),
                (79, 48, 2), (97, 50, 0), (119, 50, -1), (139, 46, -4),
                (153, 39, -8), (165, 23, -13), (169, 12, -16), (170, 2, -17)]

        def rocker(y):
            return 55 + 8*max(0, (y-119)/51)**2

        outline = [(s*c-w, y) for y,w,c in sole] + [(s*c+w, y) for y,w,c in reversed(sole)]
        surface(tag+'rice straw sole', [[at(k*x, y, rocker(y)+z) for x,y in outline]
                for k,z in [(.91, 0), (.986, .8), (1, 2.5), (1, 10), (.97, 13)]],
                'straw', caps=True)
        for level in (3.3, 10):
            loop(tag+'rolled selvage', [at(x,y,rocker(y)+level) for x,y in outline],
                 .0024, 'rush', 6)
        for side in (-1, 1):
            for i in range(32):
                y = -62+i*7.17
                pts = []
                for dy, edge, z in [(-3,-3,2.4), (-1.3,1,4), (1,1.6,9.3),
                                    (2.5,-1,12.6), (3.6,-7,13.7)]:
                    w, c = curve(sole, y+dy)
                    pts.append(at(s*c+side*(w+edge), y+dy, rocker(y+dy)+z))
                tube(tag+'braided edge', pts, .00205, 'rush' if i%4 else 'cord', 5)

        # A continuous toe box curves back into the cleft between the hallux and
        # the other toes. The front thong passes through this slot into the sole.
        pattern = [(-66,4,76,91,0), (-64,17,71,113,0), (-54,29,68,130,0),
                   (-42,34,68,151,0), (-26,37,67,163,0), (-7,38,67,170,0),
                   (9,38,67,167,1), (23,38,67,154,2), (38,37,67,136,3),
                   (51,38,67,127,3), (65,41,67,118,3), (81,44,67,112,2),
                   (99,47,67,109,0), (117,47,67,106,-1)]

        def sock(y, a):
            def flat(x):
                return copysign(abs(x)**.71, x)
            w, bottom, top, shift = curve(pattern, min(y,117))
            x = s*shift+w*flat(cos(a))
            z = bottom + (top-bottom)*(.5+.5*flat(sin(a)))
            if y>117:
                t=(y-117)/58
                u=s*flat(cos(a))
                notch=exp(-((u+.314)/.092)**2)
                if u<-.314:
                    tip=128+47*sqrt(max(0,1-((u+.657)/.343)**2))
                else:
                    tip=128+(48-19*u)*sqrt(max(0,1-((u-.343)/.657)**2))
                y=117+t*(tip-117)
                h=1-.33*t*t*notch-.16*t+.04*t*sin(u*16)
                z=86.5+5.1*t*t-3.6*t*notch+(z-86.5)*h*sqrt(1-.992*t**6)
            return at(x,y,z)
        toes = [y for y,*_ in pattern] + [126,137,146,154,161,166,170,173,174.5,175]
        n=64
        sock_pts=[sock(y,tau*i/n) for y in toes for i in range(n)]
        faces=[tuple(reversed(range(n)))]
        for j in range(len(toes)-1):
            for i in range(n):
                a,b=j*n+i,j*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
        end=n*(len(toes)-1)
        for i in range(n//2):
            indices=(i,i+1,n-i-1,(-i)%n)
            faces.append(tuple(dict.fromkeys(end+j for j in indices)))
        mesh(tag+'tabi',sock_pts,faces,'tabi')
        for side in (-1,1):
            tube(tag+'tabi seam', [sock(y,.31 if side>0 else pi-.31) for y in toes[:18]],
                 .0012,'twill',5)
        path('split toe', [(-s*14,115,106), (-s*14,122,105), (-s*14,130,101),
                           (-s*14,134,91), (-s*14,130,81)], 1.3,'clothDark')
        # The front pair of cords thread through the two side loops, around
        # the heel, and return crossed over the instep. Their ends meet outside.
        for d in (-1,1):
            def lace(pts, r=4, mat='rush'):
                path('rice straw ties', [(d*x,y,z) for x,y,z in pts],r,mat)
            lace([(-s*d*14,129,74),(-s*d*14,129,104),(-s*d*10,115,111),
                  (15,88,114),(33,65,111),(41,48,96),(44,39,82),(43,35,67)],5.1)
            lace([(43,30,63),(44,35,84),(42,42,93),(41,48,86),(42,48,64)],3.3,'straw')
            lace([(42,35,66),(45,35,89),(46,19,102),(43,-8,108),
                  (41,-30,110),(37,-46,115),(25,-60,117),(0,-64,115)])
            lace([(38,-47,65),(40,-43,84),(40,-40,104),(39,-36,113),
                  (41,-31,107),(42,-26,94),(42,-25,64)],3.6)
            lace([(37,-45,110),(42,-26,133),(42,-2,145),(37,24,151),
                  (18,38,145),(-8,40,141),(-33,27,138),(-40,10,138),(-41,-14,140)],4)
        path('heel fastening', [(41*s,8,138),(48*s,15,139),(47*s,15,147),
                                  (44*s,3,147),(47*s,2,137),(49*s,14,129),(48*s,21,119)],4.1,'rush')

    def gaiters():
        shin = knee-foot
        # Calf bulk is concentrated behind and above the midpoint of the shin.
        # The flatter inside plane of the tibia shows through the linen.
        sections = [(-.04,36,39,0), (.01,37,42,-2), (.075,34,39,-2),
                    (.153,33,38,-3), (.265,35,41,-4), (.433,43,51,-9),
                    (.55,49,55,-10), (.643,51,56,-9), (.729,50,53,-7),
                    (.805,46,50,-5), (.855,46,50,-4), (.93,49,53,-1)]

        def pt(t, a, pad=0):
            w,h,b = curve(sections,t)
            shin_line = 2.3*exp(-((sin(a+.21*s))/.31)**2)*max(0,cos(a))
            k = 56*t+1.45*sin(2*a+5*t+s)+.55*cos(3*a-8*t)
            wrinkle = (.48*sin(3*a+15*t)+.87*sin(k)+.54*cos(1.76*k+a))
            # The greave presses loose folds down against its cloth foundation.
            pressure=ease((t-.073)/.064)*ease((.824-t)/.066)*ease((cos(a+.18*s)+.19)/.43)
            pad += (shin_line + wrinkle*(.46+1.54*exp(-((t-.18)/.16)**2)))*(1-.67*pressure)
            return foot + t*shin + .001*(right*((w+pad)*sin(a)) + front*(b+(h+pad)*cos(a)))

        def ring(t, offset=0, rake=0):
            return [pt(t+rake*sin(a+.46*s), a, offset) for a in [tau*i/32 for i in range(32)]]
        surface(tag+'kyahan', [ring(-.014+.91*i/46) for i in range(47)],
                'Gaiter | ash linen',caps=True)
        # The outer flap overlaps the side seam. Folded bindings hold it taut.
        flap = []
        for i in range(32):
            t=.026+.81*i/31
            a=s*(1.98+.11*sin(4*t-1.3))
            flap.append([pt(t,a+da,h) for da,h in [(-.17,-.3),(-.15,1.1),(.15,2.4),(.17,-.3)]])
        surface(tag+'kyahan overlap',flap,'Gaiter | facing',close=False)
        tube(tag+'binding edge', [r[2] for r in flap], .00115, 'twill', 5)

        def binding(t, width, offset, mat, rake):
            surface(tag+'calf binding', [ring(t+f*width, offset+pad, rake) for f,pad in
                    [(-.5,-1.9),(-.43,-.2),(.02,0),(.4,.2),(.5,-1.8)]],mat)

        for t,w,pad,rake in [(.037,.04,3,-.009*s),(.079,.043,3,.011*s),
                             (.827,.045,3,-.009*s),(.857,.039,4,.009*s)]:
            binding(t,w,pad,'Gaiter | facing',rake)
        for t,rake in [(.065,.014*s),(.842,-.015*s)]:
            binding(t,.026,5.3,'Gaiter | braid',rake)
            loop(tag+'binding edge',ring(t+.009,5.2,rake),.00095,'cord',5)
        def shell(t,a,pad):
            # Only the fabric follows the wrinkles. The iron follows the long
            # turn of the tibia, with a small twist toward the patella.
            w,h,b=curve(sections,t)
            a-=s*(.103+.129*t)
            return foot+t*shin+.001*(right*((w+pad)*sin(a))+front*(b+(h+pad)*cos(a)))
        suneate(tag,s,shin,shell)

    def trousers():
        rows, seams = trouser_rows(s, hip, knee, foot)
        ob=surface(tag+'gathered work trousers', rows, 'Trousers | hemp', caps=False,sub=1)
        shell=ob.modifiers.new('Thin hemp shell','SOLIDIFY')
        shell.thickness=.00045;shell.offset=-1
        for path in seams:
            tube(tag+'trouser seam', path, .00065, 'twill', 5)

    for s,tag,h,k,a,yaw in [(1,'L | ',(.091,-.005,.875),(.235,-.034,.50),(.319,.019,.143),33),
                            (-1,'R | ',(-.091,.005,.875),(-.221,-.014,.503),(-.305,.035,.143),29)]:
        hip,knee,foot=map(V,(h,k,a))
        front=V((s*sin(radians(yaw)),-cos(radians(yaw)),0))
        right=z_axis.cross(front)
        footwear()
        gaiters()
        trousers()
    waraji_twist(objects.copy())


def waraji_twist(parts):
    # Follow the sandal cords in their transported frames. The two plies turn
    # at constant arc length even on the sharp bends round the heel loops.
    paint('Rush fibre','a38457',.84)
    for ob in parts:
        if not ('rice straw ties' in ob.name or 'heel fastening' in ob.name):continue
        verts=ob.data.vertices
        centers=[sum((verts[j+i].co for i in range(7)),V())/7 for j in range(0,len(verts),7)]
        radius=(verts[0].co-centers[0]).length
        pitch=4.6*radius
        sections=[]; length=0; axis=None
        for a,b in zip(centers,centers[1:]):
            step=(b-a).length
            if step<.0001:continue
            axis,other=basis(b-a,axis)
            n=max(1,ceil(10*step/pitch))
            for j in range(n):
                angle=tau*(length+j*step/n)/pitch
                sections.append((a.lerp(b,j/n),(axis*cos(angle)+other*sin(angle))*.91*radius))
            length+=step
        for direction in (-1,1):
            tube(ob.name[:4]+'waraji ply',[p+direction*d for p,d in sections],radius*.202,
                 'Rush fibre' if direction==1 else 'rush',5)
