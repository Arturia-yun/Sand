"""Meridian for the inverted gourd. Coordinates are (radius, height) in metres."""
from math import hypot
# Bezier tangents give a single, continuous skin across the waist and both lobes.
MERIDIAN = [
    ((.059, 2.898), (.060, 2.929), (.064, 2.940), (.101, 2.950)),
    ((.101, 2.950), (.202, 2.977), (.266, 3.052), (.266, 3.158)),
    ((.266, 3.158), (.266, 3.273), (.165, 3.320), (.165, 3.404)),
    ((.165, 3.404), (.165, 3.507), (.276, 3.549), (.353, 3.642)),
    ((.353, 3.642), (.422, 3.725), (.463, 3.813), (.463, 3.927)),
    ((.463, 3.927), (.463, 4.084), (.380, 4.204), (.269, 4.271)),
    ((.269, 4.271), (.186, 4.321), (.086, 4.330), (.0, 4.330)),
]

def sections(far):
    counts=(3,7,7,7,7,8,5) if far else (9,23,22,26,26,29,23)
    rows=[]
    for p,m in zip(MERIDIAN,counts):
        for i in range(m):
            t=i/m; u=1-t
            rows.append(tuple(u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d for a,b,c,d in zip(*p)))
    rows.append(MERIDIAN[-1][-1])
    arc=[0.0]
    for (r,z),(s,h) in zip(rows,rows[1:]):arc.append(arc[-1]+hypot(r-s,z-h))
    return [(r,z,l/arc[-1]) for (r,z),l in zip(rows,arc)],arc[-1]
