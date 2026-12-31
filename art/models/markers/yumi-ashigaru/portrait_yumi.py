"""Yumi ashigaru. Local portrait in mm, chin at origin, facing -Y."""
from kit import *


def build():
    for key,color in [('ivoryEye','c1aa95'),('iris','482818'),('pupil','100f0c'),('glint','f8e4bd'),
                      ('lash','35211e'),('tear','925139'),('crease','804332'),('upperLip','8e4a37'),
                      ('lowerLip','a95e46'),('lipSeam','492724'),('nostril','47271f'),('earWell','945138'),
                      ('strand','3b2f26'),('brow','332722'),('browLit','533628'),('umber','724830')]:
        paint(key,color,.39 if key in ('pupil','iris','ivoryEye') else .63)
        if key in ('pupil','iris','ivoryEye'):
            bs=next(n for n in mats[key].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Specular IOR Level'].default_value=.14

    # elevation, radius, anterior plane, posterior plane
    outline=[(0,4,61,-53),(2,17,70,-34),(6,30,77,-21),(11,36,80,-13),
             (18,45,80,-6),(29,53,79.6,10),(37,56.5,79,19),(48,59,80,34),
             (64,62.5,80,54),(76,66.5,80,67),(85,69,80,77),(94,70,80,84),
             (108,70,80,89),(116,69.5,81,91),(126,70,83,92),(137,71.5,83,92),
             (153,72,80,91),(170,69,73,87),(182,63,66,81),(194,54,54,71),
             (204,42,41,60),(212,29,23,46),(216,15,8,31),(217,2,-9,15)]
    def interp(rows,t):
        j=0
        while j+2<len(rows) and t>rows[j+1][0]:j+=1
        a,b,c,d=rows[max(j-1,0)],rows[j],rows[j+1],rows[min(j+2,len(rows)-1)]
        span=c[0]-b[0]; u=min(1,max(0,(t-b[0])/span))
        return tuple(b[k]+(c[k]-b[k])*u*u*(3-2*u)+span*u*(1-u)*(
            (1-u)*(c[k]-a[k])/(c[0]-a[0])-u*(d[k]-b[k])/(d[0]-b[0])) for k in range(1,len(a)))
    def g(x,w):return exp(-(x/w)**2)
    def p(x,y,z):return (x*.001,y*.001,z*.001)
    def lipline(x):
        return 40.6-1.48*(x/25)**2+.34*g(abs(x)-5.4,3)-.47*g(x,3.5)-.018*x-.14*sin(x*.35)
    def field(x,z):
        a=abs(x); s=1 if x>0 else -1
        # Distinct zygomatic arch, hollow beneath the cheek and the taut masseter.
        q=4.25*g(a-46,19)*g(z-85-.19*(a-43)-s,11)-4.9*g(a-47,17)*g(z-59-s,18)
        q+=2*g(a-57,12)*g(z-40,14)+4.1*g(a-25,18)*g(z-76,12)
        q+=3.6*g(x+1,23)*g(z-14,10)-2.35*g(a,19)*g(z-25,4.3)
        q-=1.5*g(a-24,4)*g(z-37,4)+1.2*g(a-29,8)*g(z-21,9)
        # Supratrochlear contraction under the inner brow. Tiny difference in lid height.
        q+=5.5*g(a-23,22)*g(z-119-.18*(a-26)-s*.45,7.1)+3.8*g(a,9)*g(z-121,11)
        q-=1.5*g(a-4-.12*(z-128),1.6)*g(z-127,6)+.6*g(a-11,4)*g(z-134,5)
        q-=7.24*g(a-31,20)*g(z-105-.11*(a-31),10)-1.1*g(a-31,17)*g(z-96-.09*(a-28),3.8)
        q-=1.05*g(a-11,5)*g(z-99,8)+1.3*g(a-29,13)*g(z-90+.36*(a-28),2.4)
        q-=1.9*g(a-53,13)*g(z-110,14)
        # Nasal bridge, tip, alar wings, nostril vaults, nasolabial folds.
        q+=14.25*g(x+.45,10.1)*g(z-87,25)+1.7*g(a,10)*g(z-110,17)
        q+=11.2*g(x+.4,10.7)*g(z-75.4,8.5)+6.1*g(a,4.3)*g(z-66.4,4.4)
        q+=8.6*g(a-12.2,5.9)*g(z-71,5.9)-1.6*g(a-17.5,2.1)*g(z-70,5.5)
        q-=4.7*g(a-8.7,3.5)*g(z-66.3-.14*(a-9),2)-1.3*g(a-17,11)*g(z-58,9)
        q-=1.9*g(a-16.8-(68-z)*.412,2.4)*g(z-57-s,12)
        q+=1.4*g(a-21-(67-z)*.42,5.1)*g(z-56,12)
        q+=1.4*g(a-4,2.3)*g(z-55,7)-1.1*g(a,2)*g(z-55,7)
        q+=2.6*g(a,21)*g(z-46,14)-1.8*g(a-24.5,3.6)*g(z-39,4.8)
        h=z-lipline(x)
        q+=(2.3*g(h-2.5,3.7)+3.2*g(h+3.5,4.3)-1.51*g(h,1.1))*g(a,18)
        return q
    def plane(x,z,sec=None):
        w,f,b=sec or interp(outline,z); u=min(1,abs(x)/w); v=sqrt(max(0,1-u*u))
        return -f+(b+f)*.5*(1-v)*(1-.45*v*g(z-90,88))-field(x,z)*min(1,v*2.6)
    def on(x,z,lift=0):return p(x,plane(x,z)-lift,z)
    def patch(name,rows,mat,flip=False,loop=False,close=False):
        return surface(name,[list(reversed(row)) for row in rows] if flip else rows,mat,close=loop,caps=close)
    def cranial_point(t,z,d=0,sec=None):
        w,f,b=sec=sec or interp(outline,z)
        x=w*sin(t)
        y=plane(x,z,sec) if cos(t)>0 else .5*(b-f-(b+f)*cos(t))
        return p(x+d*sin(t),y-d*cos(t),z+d*max(0,(z-172)/45))
    zs=[0,1,2,4,6,9,12,16,19,21,23,25,27,29,31]+list(range(33,51))+list(range(51,64,2))
    zs+=list(range(64,81))+list(range(81,132,2))+list(range(132,207,5))+[207,211,214,216,217]
    angles=[i*.022 for i in range(-36,37)]
    rim=[.83,.88,.94,1.01,1.09,1.18,1.28,1.38,1.48,pi/2]
    angles=[-t for t in reversed(rim)]+angles+rim+[pi*(.5+i/24) for i in range(1,24)]
    from neckline import join_neck
    join_neck([[cranial_point(t,z,0,sec) for t in angles]
               for z in zs for sec in [interp(outline,z)]], zs, angles)

    def eye(s):
        # Eyeball rotates ten degrees toward +X. Pupil offset is shared across eyes.
        gaze=2.56*s-.53
        def bounds(u):
            arc=max(0,1-u*u)**.77
            z=103.5+1.32*u+s*.32
            return z-(2.9+.09*s)*arc*(1+.14*u),z+(4.05-.13*s)*arc*(1-.24*u)
        def cornea(u,z,offset=0):
            x=31.5+14.85*u
            dx=x-31.5
            cap=-74.1+.397*dx+.0170*dx*dx+.025*(z-104)**2
            rim=plane(x,z)-.68
            f=max(0,min(1,(abs(u)-.60)/.40)); f=f*f*(3-2*f)
            return p(s*x,min(rim,cap*(1-f)+rim*f)-offset,z)
        us=[i/16 for i in range(-16,17)]
        patch('Eyes • sclera',[[cornea(u,lo+(hi-lo)*j/5) for u in us for lo,hi in [bounds(u)]] for j in range(6)],'ivoryEye',s<0)
        for r,c,off in [(6.35,'hair',.22),(5.52,'iris',.4),(3.27,'pupil',.54)]:
            rows=[]
            for j in range(7):
                row=[]
                for i in range(21):
                    dx=(i/10-1)*r; u=(dx+gaze)/14.85; h=sqrt(max(.01,r*r-dx*dx))
                    lo,hi=bounds(u); center=104.1+s*.32
                    low=max(lo-.18,center-h); high=min(hi+.13,center+h)
                    row.append(cornea(u,low+(high-low)*j/6,off))
                rows.append(row)
            patch('Eyes • '+c,rows,c,s<0)
        pt=cornea((gaze-1.6*s)/14.85,105.4+.32*s,.76)
        ell('Eyes • pin light',pt,(.00065,.00047,.0006),'glint',8,5)
        for k in (1,-1):
            rows=[]
            for delta,lift in [(0,0),(.74,1.02),(1.81,.8),(3.15,-.42),(4.76,-.65),(6.52,-.48),(8.5,-.24)]:
                row=[]
                for u in us:
                    z0=bounds(u)[int(k>0)]; edge=cornea(u,z0,.56)
                    amp=1-.76*abs(u)**3; z=z0+k*delta*amp; x=31.5+u*(14.85+delta*.54)
                    f=min(1,delta/(8.5*amp)); weight=(1-f)**2*(1+2*f)
                    offset=(plane(31.5+14.85*u,z0)-edge[1]*1000)*weight+lift*amp
                    y=plane(x,z)-offset+.42*abs(u)**5*min(1,delta*2)
                    row.append(p(s*x,y,z))
                rows.append(row)
            patch('Eyes • folded lids',rows,'skin',s*k<0)
            tube('Eyes • lash margin',rows[0],[.00009+(.00076 if k>0 else .00028)*(1-u*u)**.52 for u in us], 'lash' if k>0 else 'tear',6)
            if k>0:
                tube('Eyes • lid crease',rows[3],[.00008+.00032*(1-u*u) for u in us],'crease',5)
        # Staggered brow hairs break the edge of the dark arch.
        brow=[(9,114.9,.18),(13,115.4,2.35),(19,116.4,2.68),(29,118.7,2.91),
              (41,121,2.45),(47,121.35,2.15),(52,119.5,1.32),(58,116.5,.08)]
        def arch(x,v,lift=0):
            z,h=interp(brow,x); z+=s*.54+.23*sin(1.8*x+s)+.11*sin(2.9*x)
            return on(s*x,z+h*v,.47+1.05*(1-v*v)+lift)
        patch('Brows • brush',[[arch(9+49*i/42,j/2-1) for i in range(43)] for j in range(5)],'brow',s<0)
        for i in range(34):
            x=9.5+1.30*i+.32*sin(i*6.1); y=min(57.9,x+1.1+i*.22)
            side=1 if i%3 else -1
            pts=[arch(x+(y-x)*t,side*(-.62+1.78*t+.19*cos(i)),.13+.32*t) for t in (0,.26,.65,1)]
            tube('Brows • inner taper',pts,[.00009,.00023,.00016,.00004],'hair' if i%4 else 'browLit',4)

    def mouth():
        xs=[i*.965 for i in range(-25,26)]
        for k,c in [(1,'upperLip'),(-1,'lowerLip')]:
            rows=[]
            for j in range(6):
                row=[]
                for x in xs:
                    w=max(.025,1-(x/24.125)**2); h=(4.25+1.62*g(abs(x)-6.5,4)) if k>0 else 5.7*w
                    row.append(on(x,lipline(x)+k*j*h*w/5,.32+.44*w*sin(pi*j/5)))
                rows.append(row)
            patch('Mouth • vermilion',rows,c,k<0)
        tube('Mouth • seam',[on(x,lipline(x),.79) for x in xs],[.00018+.00061*(1-abs(x/25)**4) for x in xs],'lipSeam',6)
        for s in (-1,1):
            rows=[]
            for j in range(5):
                row=[]
                for i in range(-9,10):
                    t=i/9; a=8.9+t*3.83; h=1.4*sqrt(max(.001,1-t*t))
                    row.append(on(s*a,65.57+.72*t+h*(j/2-.42),.43))
                rows.append(row)
            patch('Nose • nostril',rows,'nostril',s<0)

    def ear(s):
        def shell(t,r,lift):
            z=88+29*r*sin(t); y=1+14*r*cos(t)*(1+.20*sin(t))+.18*(z-88)
            return p(s*(70.5+.12*(z-88)+.183*(y-1)+lift),y,z)
        ts=[2*pi*i/32 for i in range(32)]
        prof=[(.02,2),(.28,2),(.46,4),(.61,7),(.72,4.9),(.81,5.9),(.88,8),(.96,7),(1,3),(.90,-8),(.68,-16),(.02,-16)]
        patch('Ear • helix',[[shell(t,r,l) for t in ts] for r,l in prof],'skin',s>0,True,True)
        patch('Ear • concha',[[shell(t,r,l) for t in ts] for r,l in [(.001,2.2),(.27,2.28),(.46,4.32)]],'earWell',s>0,True)
        ell('Ear • tragus',p(s*74.5,-9,83),(.0047,.0044,.007),'skin',12,8)
    def hair():
        hairline=[(0,154),(.33,158),(.71,153),(.87,146),(.99,127),(1.12,116),
                  (1.18,88),(1.28,82),(1.39,110),(1.56,116),(1.77,107),(1.86,73),
                  (2.03,61),(2.44,50),(pi,50)]
        def root(t):return interp(hairline,abs(t))[0]+.89*sin(t*17)
        ts=[pi*i/52 for i in range(-52,52)]
        rows=[]
        for j in range(-1,21):
            row=[]
            for t in ts:
                z0=root(t); u=max(0,j/20); z=z0+(217-z0)*sin(u*pi/2)
                d=[-2.5,.94][j+1] if j<1 else 2+.45*sin(t*40-u*9)*sin(pi*u)
                row.append(cranial_point(t,z,d))
            rows.append(row)
        rows.append([p(.02*sin(t),12-.02*cos(t),219) for t in ts])
        patch('Hair • swept back',rows,'hair',loop=True)
        for s in (1,-1):
            for i in range(17):
                t=1.137+.013*i if i<12 else 1.975+(i-12)*.044; z0=root(t*s)
                pts=[cranial_point(s*(t+.072*u*u),z0-3+(144-z0)*u+2.2*cos(i),1.57) for u in [j/10 for j in range(11)]]
                tube('Hair • side locks',pts,[.00019+.00102*sin(pi*k/10) for k in range(11)],'hair' if i%3 else 'strand',5)
    for side in (-1,1):
        eye(side)
        ear(side)
    mouth()
    hair()
