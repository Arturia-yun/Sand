"""A levy's portrait, bound hair and thin iron hachigane. Chin at the origin."""
from math import sin, cos, pi, tau
import random

from kit import V, band, ell, loop, mesh, objects, paint, spline, surface, tube
import portrait as face
from portrait import g, on, p


def stubble():
    # Discrete tapered marks in a single mesh. Their roots sit inside the skin.
    rng = random.Random(611)
    verts, faces = [], []
    for region, count in [('chin', 405), ('lip', 280), ('jaw', 370)]:
        for _ in range(count):
            s = rng.choice((-1, 1))
            if region == 'lip':
                a = rng.uniform(2.6, 30)
                z = 63 - .014*a*a + rng.uniform(-4.4, 5.8)
                dx, dz = s*rng.uniform(.3, 1.8), -rng.uniform(1.3, 3.6)
            elif region == 'chin':
                a = rng.uniform(0, 42)
                z = rng.uniform(3.5+.004*a*a, 22+.002*a*a)
                if a < 12 and rng.random() < .45:
                    z += 8
                dx, dz = -s*rng.uniform(-.2, .9), -rng.uniform(1.2, 2.7)
            else:
                a = rng.uniform(25, 70)
                z = rng.uniform(8+.74*(a-30), 34+.022*(a-30)**2+rng.uniform(-4,6))
                dx, dz = -s*rng.uniform(.3, 1.3), -rng.uniform(.8, 2.1)
            x = s*a
            if a+1 > face.interp(face._SECTIONS, z)[0]:
                continue
            k = len(verts)
            w = rng.uniform(.17, .44)
            h = rng.uniform(.55, 1.1)
            verts.extend([on(x-w, z, -.35), on(x+w, z, -.35), on(x, z, h),
                          on(x+dx, z+dz, h+.6)])
            faces.extend((k+i, k+(i+1)%3, k+3) for i in range(3))
    mesh('Stubble | three days', verts, faces, 'Hair shadow')


def portrait():
    start = len(objects)
    face.build()
    stubble()
    for s in (-1, 1):
        # Slight folds beneath the lids and short, irregular lines at the temples.
        for x1, x2, z1, z2, dip in [(18, 52, 113, 115, 4.4), (55, 67, 122, 120, 1),
                                    (55, 64, 120, 115, .7), (19, 34, 76, 46, -2)]:
            ts = [i/12 for i in range(13)]
            pts = [on(s*(x1+(x2-x1)*t), z1+(z2-z1)*t-dip*sin(pi*t), .18) for t in ts]
            tube('Sun crease', pts, [.00005+.00042*sin(pi*t) for t in ts], 'Seam ash', 5)
    # Sculpt all surfaces together to keep the eyelids, ears and facial hair seated.
    for ob in objects[start:]:
        for v in ob.data.vertices:
            x, y, z = v.co*1000
            a = abs(x)
            front = min(1, max(0, -y/45))
            xx = x*(1+.050*g(z-25, 29)-.007*g(z-72, 23)+.005*g(z-98, 15))
            if front > 0:
                yy = 1.3*g(a-55, 18)*g(z-75, 17) - .9*g(a-53, 15)*g(z-99, 11)
                yy -= 2.1*g(a-12, 10)*g(z-83, 8) + 2*g(a, 30)*g(z-15, 11)
                yy += 1.7*g(a-21-(77-z)*.48, 3.3)*g(z-61, 15)
                yy += 1.6*g(a-33, 19)*g(z-108, 3.3)
                yy += 1.25*g(a-5, 2.7)*g(z-143, 7)
                # Lift the inner brow and open the eyes, leaving a tense mouth.
                zz = (4.4*g(a-16, 15)-1.7*g(a-49, 20)+1.6*x/48)*g(z-137, 8)
                zz += .24*(z-120)*g(z-120, 8)*g(a-36, 24)
                zz -= 1.35*g(a-29, 9)*g(z-46, 12)
                xx += .035*x*g(z-49, 12)*g(a, 37)
                y += front*yy
                z += front*zz
            v.co = p(xx, y, z)
        ob.data.update()


def scalp(a, z, offset):
    w, f, b = sec = face.interp(face._SECTIONS, z)
    x = w*sin(a)
    y = face.plane(x, z, sec) if cos(a) > 0 else .5*(b-f-(b+f)*cos(a))
    return V(p(x+offset*sin(a), y-offset*cos(a), z))


def mage():
    # The gathered hair sweeps back to the tie, then doubles forward over the crown.
    curve = spline([p(0, 44, 224), p(0, 53, 245), p(-2, 59, 264), p(-4, 49, 273),
                    p(-5, 27, 274), p(-5, 6, 271), p(-6, -2, 271)], 4)
    def lock(j, a, lift=0):
        f = j/(len(curve)-1)
        r = .014+.014*g(f, .22)+.006*g(f-.79, .2)-.013*g(f-1, .057)
        r += lift+.00065*cos(a*11+f)
        d = (curve[min(j+1,len(curve)-1)]-curve[max(j-1, 0)]).normalized()
        x = V((1, 0, 0))
        return curve[j]+x*(r*cos(a)*1.15)+d.cross(x).normalized()*(r*sin(a)*.82)
    surface('Hair • folded mage', [[lock(j, tau*i/32) for i in range(32)]
                                    for j in range(len(curve))], 'hair', caps=True)
    for i in range(11):
        tube('Hair • fine ridge', [lock(j,tau*i/11-j*.005,.00008) for j in range(len(curve)-1)],
             .00052, 'strand' if i%3 else 'hair', 5)
    for j in [4, 5, 6]:
        loop('Hair • tie', [lock(j,tau*i/22,.0013) for i in range(22)], .00265, 'leather', 6)
    rng = random.Random(271)
    for i in range(35):
        a = tau*i/35+rng.uniform(-.073,.073)
        turn = rng.uniform(.04,.38)
        start = rng.uniform(174,204)
        width = rng.uniform(.00019,.00056)
        pts = []
        for j in range(13):
            f = j/12
            t = a+turn*f+.07*sin(f*4+a*3)+.65*sin(a)*f*f
            z = start+(252-start)*sin(1.5*f)
            q = scalp(t,z,2.7+.32*cos(t*40-7*f))
            q.z += .0026*f
            pts.append(q)
        tube('Hair • fine sweep', pts, [.00009+width*sin(pi*j/12) for j in range(13)],
             'strand' if i%3 else 'hair', 5)


def wrap():
    def cloth(a, u):
        height = 165+17*cos(a)+1.1*sin(2*a)+.95*sin(3*a)
        width = 25+1.7*cos(a)-8*g(abs(a)-pi,.58)
        z = height+u*width+1.3*sin(3*a+u)
        lift = 5.4+1.1*sin(u*9+3*a)+.8*sin(6*a-3*u)+1.15*cos(u*4+2*sin(a))
        # The cloth flattens under the iron and wrinkles freely outside it.
        pressure=max(0,min(1,(.99-abs(a))/.23))*max(0,min(1,(23-abs(z-180+7*a*a))/10))
        lift+=(5.65-lift)*pressure
        lift+=.24*sin(u*17+sin(7*a)+3*a)*(1-pressure)
        return scalp(a,z,lift)
    angles = [-pi+tau*i/84 for i in range(84)]
    band('Wrap | folded linen', [[cloth(a,j/8) for a in angles] for j in range(-8,9)],
         'linen', .004, .0008, True)
    for u in (-.96,.95):
        loop('Wrap | rolled selvage', [cloth(a,u) for a in angles], .0019, 'linen')
    for s in (-1,1):
        section = [s*(1.02+i*2.12/32) for i in range(33)]
        tube('Wrap | diagonal fold', [cloth(a,s*(.4*cos(2*a)+.13*sin(5*a))) for a in section],
             [.001+.0027*sin(pi*i/32) for i in range(33)], 'linen', 7)
    for i in (-1,1):
        pts = [p(-17*i,112,136), p(-18*i,124,137), p(-11*i,136,149),
               p(5*i,136,156), p(14*i,120,159), p(15*i,114,158)]
        tube('Wrap | binding knot', spline(pts), .011, 'linen', 12)
        def tail(t, v):
            h = (9+10*t)*v
            x = i*(12+(65+i*20)*t+9*sin(pi*t)) + h*cos(t*2.5)
            y = 124+61*t+9*sin(t*5)+h*sin(t*2.5)+3*sin(5*v+4*t)
            z = 149-(84-i*19)*t*t+5*sin(6*t)+h*(.46-.63*t)
            return V(p(x,y,z))
        band('Wrap | tie ends', [[tail(j/16, i/4) for i in range(-4,5)] for j in range(17)],
             'linen', .003,.0006)


def hachigane():
    # Keep the guard over the brows. A broad strip of folded linen is visible
    # above and below it, and the temple knots still lie on bare cloth.
    span = .820
    def plate(t,u):
        a = t*(span-.053*abs(u)**6)
        low = 166.6 + 3.6*g(abs(t)-.46,.33) - 4.1*t*t
        high = 193.5 - 6.8*t*t
        z = .5*(low+high+u*(high-low))+.84*sin(3*t)+.32*sin(8*t)
        lift = 9.94+.76*(1-u*u)+.15*sin(13*t+1.4*u)+.10*cos(22*t-3*u)
        return scalp(a,z,lift)
    ts = [i/32 for i in range(-32,33)]
    us = [i/8 for i in range(-8,9)]
    band('Hachigane | beaten iron', [[plate(t,u) for t in ts] for u in us],
         'Iron band', .0028,.00067)
    for s in (-1,1):
        tube('Hachigane | worn edge', [plate(t,s) for t in ts], .00082, 'edge', 7)
        for u in (-.46,.46):
            # Low domed pins set into dark compression rings. Orient each pin
            # on the tangent plane rather than flattening it in world space.
            t=s*.884
            center=plate(t,u)
            x=(plate(t+.01,u)-plate(t-.01,u)).normalized()
            n=x.cross(plate(t,u+.01)-plate(t,u-.01)).normalized()
            y=n.cross(x)
            def ring(r,h):
                return [center+.001*(h*n+r*(x*cos(a)+y*sin(a))) for a in (tau*j/16 for j in range(16))]
            surface('Hachigane | rivet seat', [ring(r,h) for r,h in [(4.1,1.2),(4.0,1.7),(3.0,1.85)]], 'Iron shade')
            surface('Hachigane | rivet', [ring(r,h) for r,h in [(3.4,1.35),(3.5,1.85),(3.3,2.7),(2.55,3.5),(1.4,3.94),(.5,4.0)]], 'iron', caps=True)
    for i, (t,u,d) in enumerate([(-.69,-.9,.042), (-.32,.94,.061), (.19,-.94,.079),
                                (.42,.95,.033), (.62,-.93,.111), (-.13,-.46,.043)]):
        pts=[]
        for j in range(4):
            a=t+d*j/3
            pts.append(plate(a,u-.018*sin(j+i))+.00143*V((sin(a*span),-cos(a*span),.18)))
        tube('Wear | abraded iron', pts, [.00004,.00029,.00026,.00004], 'iron', 5)


def build():
    paint('Hair shadow','594236',.78)
    paint('Seam ash','82482f',.72)
    paint('Iron band','545458',.372,.86)
    paint('Iron shade','2b2625',.56,.19)
    portrait()
    mage()
    wrap()
    hachigane()
