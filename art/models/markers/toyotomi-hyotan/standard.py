"""Gilt hyotan, suspension wheel and gold kirisaki. Static rest pose under a light breeze."""
from math import cos,sin,exp,sqrt,tau,pi
from atelier import O,X,Y,Z,V,ray,side,smooth,mesh,turn,wire,shell,ring
from meridian import sections

COUNT=24
MOUNT=2.729
RADIUS=.411

def hyotan(far):
    path,total=sections(far);n=48 if far else 160
    vs=[];faces=[];uv=[]
    for r,z,t in path[:-1]:
        ratio=(z-2.898)/1.432
        # Very low, non-repeating lobes. The axis stays centred at the mouth.
        drift=V((.007*sin(2*pi*ratio)-.0032*sin(4*pi*ratio),.004*sin(3*pi*ratio),0))
        for i in range(n):
            a=tau*i/n-pi
            swell=(.0056*sin(3*a+3.77*t)+.0026*cos(5*a-4*t)+.0027*sin(2*a-8.2*t)
                    +.00096*sin(8*a+44*t)*cos(13*a-18*t)+.00065*cos(12*a+22*t))
            rr=r*(1+swell*smooth(r/.15))
            h=z+min(r/.3,1)*smooth(t/.12)*(.0015*cos(4*a+5*t)+.0011*sin(2*a-4*t))
            vs.append(drift+rr*ray(a)+h*Z)
    top=len(vs);vs.append(Z*path[-1][1]);last=top-n
    for j in range(len(path)-2):
        t=path[j][2];s=path[j+1][2]
        for i in range(n):
            b=j*n+i;c=j*n+(i+1)%n
            faces.append((b,c,c+n,b+n))
            uv.extend([(i/n,t),((i+1)/n,t),((i+1)/n,s),(i/n,s)])
    for i in range(n):
        faces.append((last+i,last+(i+1)%n,top));uv.extend([(i/n,path[-2][2]),((i+1)/n,path[-2][2]),((i+.5)/n,1)])
    bottom=len(vs);vs.append(Z*path[0][1])
    for i in range(n):
        faces.append(((i+1)%n,i,bottom))
        uv.extend([(.5+.018*cos(tau*k/n),.5+.018*sin(tau*k/n)) for k in (i+1,i)]+[(.5,.5)])
    body=mesh('Hyotan | continuous gilt shell',vs,faces,'Gilded gourd',uv,origin=Z*3.404)
    for f in body.data.polygons[-n:]:f.use_smooth=False
    for e in body.data.edges:
        a,b=e.vertices
        if a<n and b<n:e.use_edge_sharp=True
        if a%n==b%n==0:e.use_seam=True
    body['surface']='Fine gilt on a single inverted gourd';body['meridian_m']=total
    m=24 if far else 96
    turn('Hyotan | mouth',[(2.874,.039),(2.878,.047),(2.887,.056),(2.899,.061),(2.906,.061),(2.916,.058)],'Antique brass',m)
    turn('Hyotan | rolled lip',[(2.880,.045),(2.883,.057),(2.888,.063),(2.898,.064),(2.903,.060)],'Gilt',m)
    if not far:
        for z in (2.888,2.898,2.911):ring('Hyotan | lip edge',z,.063 if z<2.9 else .0597,.00158,'Rolled edge',m)
        ring('Hyotan | inner line',2.893,.0637,.00081,'Patina',m,6)

def suspension(far):
    n=60 if far else 168
    # Annular bent-wood carrier. Keep the interior open to reveal its spokes.
    p=[(2.706,.402),(2.710,.412),(2.718,.414),(2.739,.414),(2.744,.411),
       (2.746,.406),(2.746,.395),(2.743,.391),(2.714,.391),(2.707,.394)]
    if far:p=[p[j] for j in [0,1,3,5,7,8]]
    turn('Wheel | bent rim',p,'Plum lacquer',n,cyclic=True)
    turn('Wheel | gilt band',[(2.713,.409),(2.715,.416),(2.741,.416),(2.745,.409),(2.744,.406),(2.713,.405)],'Gilt',n,cyclic=True)
    if not far:
        for z,r in [(2.714,.415),(2.742,.415),(2.746,.397)]:ring('Wheel | binding',z,r,.00245,'Rolled edge',n,8)
        ring('Wheel | incised line',2.738,.416,.00069,'Antique brass',n,6)
        ring('Wheel | undercut',2.709,.400,.0041,'Antique brass',n,8)
    turn('Wheel | hub',[(2.755,.034),(2.767,.053),(2.792,.058),(2.810,.060),(2.828,.052),(2.837,.035)],'Iron',28 if far else 72)
    for z,r in [(2.771,.053),(2.819,.055)]:ring('Wheel | hub rings',z,r,.0045,'Gilt',28 if far else 72,5 if far else 10)
    for j in range(8):
        a=(j+.167)*tau/8;D=ray(a);T=side(a)
        ps=[(.041,2.812,.012,.012),(.071,2.805,.014,.010),(.176,2.780,.010,.007),(.325,2.747,.009,.0065),(.388,2.732,.011,.008),(.399,2.730,.011,.008)]
        if far:ps=[ps[k] for k in [0,2,5]]
        profile=[(-1,-.71),(-.79,-1),(.79,-1),(1,-.71),(1,.71),(.79,1),(-.79,1),(-1,.71)]
        if far:profile=[(-1,-1),(1,-1),(1,1),(-1,1)]
        rows=[[D*r+Z*z+T*(w*u)+Z*(h*v) for u,v in profile] for r,z,w,h in ps]
        shell('Wheel | spoke %02d'%(1+j),rows,'Plum lacquer',origin=Z*2.731+D*.21)
        if not far:
            for z,r,w in [(2.806,.066,.0174),(2.734,.38,.0146)]:
                center=D*r+Z*z
                turn('Wheel | bronze tenon',[(-.011,w*.83),(-.009,w),(.009,w),(.011,w*.89)],'Antique brass',24,(D-Z*.226).normalized(),center)
                turn('Wheel | tenon pin',[(w*.77,.0031),(w,.0036),(w+.0017,.0024),(w+.002,.0007)],'Rolled edge',12,Z,center)
    if not far:
        for j in range(COUNT):
            d=ray((j+.5)*tau/COUNT)
            turn('Wheel | silk tack %02d'%(1+j),[(-.001,.0044),(0,.0053),(.0018,.0047),(.0028,.003),(.0031,.001)],'Rolled edge',16,d,d*.416+Z*2.728)

# Use a shared macroscopic airflow for all ribbons, with separate bias, fold,
# slack and torsion along each. Each strip lands on one sector of the wheel.
def strip(j,u,t):
    ang=(j+.5)*tau/COUNT;phase=j*2.39996323
    s=u-.5
    width=tau*RADIUS/COUNT*(.943+.016*sin(phase))
    length=.667+.012*sin(ang*4+.45)+.016*cos(phase*1.54)+.017*sin(ang*2-.3)
    fall=smooth(t*.97);drag=t*t*(2-t)
    twist=.05*sin(phase)+(.29*sin(phase+.28)+.38*cos(ang*3+.7)+.12)*fall+.127*t*sin(t*7+phase)
    twist+=.08*sin(t*pi)*sin(ang*4-9*t+.7)
    sweep=.099*drag-.023*sin(t*pi*1.81)*sin(t*2.14)+.010*sin(ang*3+.2)*drag
    # Bending across the width gives even quiet strips a soft, moving highlight.
    p=pi*u
    curve=(.0037*sin(phase+1.27+.45*sin(6.5*t))+.0032)*sin(p)
    fold=.0033*cos(2*p+.34*sin(4*t)+phase)*(.39+.62*exp(-5*t))
    fold+=.00145*sin(3*p+phase+1.5*t)*(.67+.43*cos(5*t+phase))
    fold+=.00039*cos(p*5+phase+1.1*t)*exp(-3*t)
    flutter=(.0065*sin(ang*3+phase+6*t)+.0026*sin(phase+13*t)+.016*cos(phase+4*t))*t
    r=RADIUS-.002+.024*(1-exp(-5*t))+.010*t+flutter
    r+=.010*sin(t*pi*2+ang*4)*t+.015*drag*cos(2*ang-2.4)
    r+=(curve+fold)*(.2+.8*smooth(t*8))+s*width*sin(twist)
    a=ang+s*width*cos(twist)/r+.015*drag*sin(ang*2+t*3)
    tip=.0067*cos(phase+.51)*s+.0037*sin(ang*3+1+5*u)+.0011*cos(3*pi*u+phase)
    z=MOUNT-.002-length*t+tip*t*t+.0025*sin(4*p+phase+3*t)*t*t+.0075*s*sin(phase+4*t)*t
    return ray(a)*r+Z*z+X*sweep+Y*(.032*drag+.009*t*sin(5*t+ang*2))

def streamers(far):
    us=[0,.333,.667,1.] if far else [0,.022,.047,.09,.17,.26,.36,.45,.55,.64,.74,.83,.91,.953,.978,1]
    ts=[.0,.1,.24,.4,.56,.73,.865,1.] if far else sorted([i/48 for i in range(49)]+[.011,.033,.971,.991,.996])
    for j in range(COUNT):
        def p(u,t):return strip(j,u,t)
        label='Kirisaki %02d'%(j+1)
        vs=[];quads=[];uv=[];w=len(us)
        tex=[(.217*u+j*.289,.75-t*1.416+j*.129) for t in ts for u in us]
        for k,t in enumerate(ts):
            for i,u in enumerate(us):
                vs.append(p(u,t))
                if k and i:
                    l=k*w+i;face=(l-w-1,l-1,l,l-w)
                    quads.append(face);uv.extend(tex[a] for a in face)
        o=mesh(label+' | gilded silk',vs,quads,'Gold silk',uv,origin=p(.5,0))
        o['order']=j+1;o['attachment']='Beneath the gilt retaining band'
        if far:continue
        # Fine warp-coloured edges, dark inset and the folded foot of each strip.
        for edge in (0,1):
            steps=ts[1:]
            wire(label+' | rolled edge',[p(edge,t) for t in steps],.00108,'Selvedge',6)
            inset=.038 if edge==0 else .962
            d=ray((j+.5)*tau/COUNT)
            wire(label+' | thread',[p(inset,t)+d*.00025 for t in steps],.00041,'Ochre thread',5)
        for t,r,m in ((.9995,.00127,'Selvedge'),(.988,.00069,'Silk fold'),(.984,.00039,'Selvedge')):
            wire(label+' | hem',[p(u,t) for u in us],r,m,6)
