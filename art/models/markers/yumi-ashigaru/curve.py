"""Side elevation of the user's braced bow. Points are (pixel row, stave centre).
Flex each limb in its own plane while conserving strip length and braced string length.
"""
from math import sin,cos,pi,hypot

PROFILE=[(26,34),(44,32),(65,32.5),(100,37.5),(140,45),(180,56.5),(220,72),
         (260,89.5),(280,97.5),(300,103),(320,107),(340,109.5),(360,110),(380,110),
         (420,108),(460,105),(500,103),(540,102),(580,101.5),(605,102),(640,102.5),
         (660,103),(700,102),(720,100),(740,97),(760,92.5),(780,87),(800,80.5),
         (840,64.5),(880,49.5),(920,37),(940,32.5),(957,31)]

def drawn(draw=.798):
    g=PROFILE.index((605,102))
    def subdivide(rows):
        result=[]
        for i in range(len(rows)-1):
            a,b,c,d=[rows[max(0,min(i+j,len(rows)-1))] for j in (-1,0,1,2)]
            n=4
            for j in range(n):
                t=j/n; z=b[0]+t*(c[0]-b[0])
                x=b[1]+(c[1]-b[1])*t*t*(3-2*t)+(c[0]-b[0])*t*(1-t)*((1-t)*(c[1]-a[1])/(c[0]-a[0])-t*(d[1]-b[1])/(d[0]-b[0]))
                result.append((x-102,605-z))
        return result+[(rows[-1][1]-102,605-rows[-1][0])]
    upper=subdivide(PROFILE[g::-1]); lower=subdivide(PROFILE[g:])
    def arc(pts):return sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(pts,pts[1:]))
    scale=2.25/(arc(upper)+arc(lower))
    def flex(raw,s):
        length=arc(raw); target=abs(raw[-1][1]*scale-s*.0525)
        def bent(theta):
            path=[(0,0)]; dist=0
            for a,b in zip(raw,raw[1:]):
                dx=(b[0]-a[0])*scale;dz=(b[1]-a[1])*scale
                step=hypot(dx,dz);t=(dist+step*.5)/(length*scale);dist+=step
                k=max(0,min(1,(t-.08)/.88))
                angle=s*theta*(k-.19*sin(2*pi*k)/(2*pi))
                x,z=path[-1];path.append((x+dx*cos(angle)-dz*sin(angle),z+dz*cos(angle)+dx*sin(angle)))
            return path
        lo,hi=0,1.6
        for j in range(26):
            mid=(lo+hi)*.5; x,z=bent(mid)[-1]
            if hypot(x+draw,z-.055)>target:lo=mid
            else:hi=mid
        return bent((lo+hi)*.5)
    return flex(lower,-1)[:0:-1]+flex(upper,1),arc(lower)*scale,arc(upper)*scale
