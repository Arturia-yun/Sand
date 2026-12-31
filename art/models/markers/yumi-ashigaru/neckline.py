"""A continuous jaw, throat and nape with the sleeve-side shoulder under tension."""
from math import atan2, sin, cos, exp, pi, radians
from kit import V, mesh
from upper import HEAD


def ease(t):
    u = max(0., min(1., t))
    return u*u*(3.-2.*u)


def bell(x):
    return exp(-x*x)


def join_neck(rows, elevations, angles):
    """Remove the underside of the cranial grid and extend its rim to the shirt.

    The ring is in head coordinates. The root and the muscular relief are
    defined from the shoulder line in figure space, in millimetres. There is
    no second cap, hidden socket or intersecting skin behind the mandible.
    """
    count = len(angles)
    lo, hi = elevations.index(6), elevations.index(76)
    back = min(range(count), key=lambda i: abs(angles[i]-pi))
    left, right = back-8, back+8
    idx = lambda j,i: j*count+i%count
    points = [V(p) for row in rows for p in row]
    faces = []
    for j in range(len(rows)-1):
        for i in range(count):
            if lo <= j < hi and left <= i < right:
                continue
            faces.append((idx(j,i), idx(j,i+1), idx(j+1,i+1), idx(j+1,i)))
    faces += [tuple(reversed(range(count))),
              tuple(idx(len(rows)-1,i) for i in range(count))]
    # One boundary around the jaw, turning behind each ear to the hairline.
    border = ([idx(lo,i) for i in range(right,left,-1)] +
              [idx(j,left) for j in range(lo,hi)] +
              [idx(hi,i) for i in range(left,right)] +
              [idx(j,right) for j in range(hi,lo,-1)])
    base = 1356.
    inverse = HEAD.inverted()
    rim = [points[i] for i in border]
    theta = [atan2(p.x,.010-p.y) for p in rim]
    from math import tau
    # Smooth the sampling distribution away from the four grid corners.
    phase = [theta[0]]
    for x in theta[1:]:
        phase.append(x+tau*round((phase[-1]-x)/tau))
    softened = phase.copy()
    for _ in range(30):
        an = [softened[-1]-tau]+softened+[softened[0]+tau]
        softened = [(an[k]+2*an[k+1]+an[k+2])*.25 for k in range(len(rim))]

    def arc(q, centre, w):
        a = q-centre
        return bell(atan2(sin(a),cos(a))/w)

    def skin(j, u):
        p = HEAD @ rim[j] * 1000
        z = p.z-(p.z-base)*u
        q = phase[j]+(softened[j]-phase[j])*ease(u*4)
        phi = q+radians(73)
        height = ease((z-1385)/101)
        root = bell((z-1371)/42)
        # Centre the neck over the ribcage, then bring the upper spine a
        # little forward on the draw. The nape flares down into the trapezius.
        cx = -3.5-4.5*height
        cy = -26.-18.*height
        across = 43.4 + 15.5*root + 5.6*height
        depth = 43.2 + 5.2*root + 5.7*height
        # Muscles run from the mastoids to the top of the sternum. They
        # converge on the front, while the back rises to the occipital ridge.
        tone = bell((z-1443)/42)
        radius = 0.
        for side, strength in [(-1, 5.4), (1, 3.8)]:
            centre = (.35*side+.30)*(1-height) + (radians(73)+1.85*side)*height
            radius += tone*strength*(arc(phi,centre,.32)-.50*arc(phi,centre+side*.43,.26))
        radius += root*(5.2*arc(phi,pi,.86)+3.6*arc(phi,-1.82,.6))
        radius += 5.5*bell((z-1397)/37)*arc(phi,-1.97,.66)
        radius -= 6.9*bell((z-1432)/31)*arc(q,.0,.93)
        # A hollow beneath either jaw and a soft turn into the strap muscle.
        # The jaw ascends from the chin to the ear on the side of the face.
        for sign in (-1, 1):
            side_angle = atan2(sin(q*sign),cos(q*sign))
            jaw = 1429. + 16.*(side_angle-.9)
            radius -= 6.1*bell((z-jaw)/15.)*arc(q,sign*1.18,.66)
            radius += 1.8*bell((z-jaw-19.)/14.)*arc(q,sign*1.33,.54)
        radius -= 2.2*bell((z-1451)/33.)*arc(q,pi,.81)
        radius += 2.5*bell((z-1417)/12)*arc(phi,.63,.36)
        radius -= 1.7*bell((z-1443)/35)*arc(phi,pi+.54,.22)
        x = cx+(across+radius)*sin(phi)
        y = cy-(depth+radius)*cos(phi)
        # Preserve the angle of the jaw. Ease the transition farther up at
        # the back, where the occipital plane turns down into the nape.
        fall = 11+10*(1-cos(q))
        t = ease((p.z-z)/fall)
        x += (p.x-x)*(1-t)
        y += (p.y-y)*(1-t)
        return inverse @ (V((x,y,z))*.001)

    upper = border
    for j in range(1,33):
        lower = list(range(len(points),len(points)+len(rim)))
        points.extend(skin(k,j/32) for k in range(len(rim)))
        for k in range(len(rim)):
            i = (k+1)%len(rim)
            faces.append((lower[k], lower[i], upper[i], upper[k]))
        upper = lower
    faces.append(tuple(reversed(upper)))
    # Fair the boundary in a narrow strip. Interior facial landmarks, the
    # outline of the chin and all facial accessories retain their coordinates.
    from collections import defaultdict
    adjacent = defaultdict(set)
    for f in faces:
        for i,a in enumerate(f):
            adjacent[a].update([f[i-1],f[(i+1)%len(f)]])
    active = set(border)
    weight = dict.fromkeys(border, .57)
    for strength in (.51,.45,.36,.26,.17,.12,.06):
        active = {v for i in active for v in adjacent[i] if v not in weight}
        for v in active:
            if v<count*len(rows) and (v%count<left-3 or v%count>right+3):
                continue
            weight[v] = strength
    for _ in range(18):
        updated = {i:points[i].lerp(sum((points[v] for v in adjacent[i]),V())/len(adjacent[i]),w)
                   for i,w in weight.items()}
        for i,p in updated.items():points[i]=p
    # Compact the old posterior grid, keeping the portrait a closed surface.
    keep = sorted(adjacent)
    ids = {v:i for i,v in enumerate(keep)}
    head = mesh('Portrait • facial planes',[points[i] for i in keep],
                [tuple(ids[i] for i in face) for face in faces],'skin')
    group = head.vertex_groups.new(name='Neck | turned')
    group.add([ids[i] for i in keep if i>=count*len(rows) or i in weight],1.,'REPLACE')
    return head
