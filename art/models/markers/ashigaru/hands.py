"""Anatomical grip, modelled as one continuous control cage per hand.
Local dimensions are mm. The arm and the wrap share the wrist ellipse in pose.py.
"""
from kit import *
from pose import LEAD, TRAIL, RADIUS


def gauss(a, b): return exp(-(a/b)**2)
def smooth_raise(x,r):return .5*(sqrt(x*x+r*r)+x)
def sat(x): return min(1., max(0., x))
def ease(x):
    x=sat(x)
    return x*x*(3-2*x)

def signed(x, n): return copysign(abs(x)**n,x)

def hermite(keys, t):
    k=next((i for i in range(len(keys)-1) if t <= keys[i+1][0]),len(keys)-2)
    a,b,c,d=keys[max(0,k-1)],keys[k],keys[k+1],keys[min(k+2,len(keys)-1)]
    h=c[0]-b[0]; u=sat((t-b[0])/h)
    return tuple(y+(z-y)*ease(u)+h*u*(1-u)*((1-u)*(z-x)/(c[0]-a[0])-u*(w-y)/(d[0]-b[0]))
                 for x,y,z,w in zip(a[1:],b[1:],c[1:],d[1:]))


def handshake_materials():
    paint('Wrist cloth','b8ab8e',.75)
    paint('Grip | nail','b07863',.405)
    paint('Leather lace','947d60',.68)
    paint('Grip | palm','a46a4b',.57)
    paint('Grip | binding','705239',.61)
    paint('Grip | margin','3a2d26',.62)

    for key in ('Grip | palm','Grip | nail'):
        m=mats[key]
        nodes=m.node_tree.nodes
        bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        colour=nodes.new('ShaderNodeVertexColor');colour.layer_name='Complexion';colour.location=(-550,225)
        m.node_tree.links.new(colour.outputs[0],bs.inputs['Base Color'])
        if key.endswith('palm'):
            bs.inputs['Subsurface Weight'].default_value=.046
            bs.inputs['Subsurface Scale'].default_value=.0056
            tex=nodes.new('ShaderNodeTexNoise'); tex.location=(-765,-75)
            coord=nodes.new('ShaderNodeTexCoord');coord.location=(-1020,-75)
            tex.inputs['Scale'].default_value=415
            tex.inputs['Detail'].default_value=2.8
            bump=nodes.new('ShaderNodeBump');bump.location=(-330,-60)
            bump.inputs['Distance'].default_value=.00015; bump.inputs['Strength'].default_value=.24
            m.node_tree.links.new(coord.outputs['Object'],tex.inputs['Vector'])
            m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height'])
            m.node_tree.links.new(bump.outputs[0],bs.inputs['Normal'])


def colour_surface(ob,colors):
    data=ob.data
    colorslot=data.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT')
    base=data.materials[0].diffuse_color
    for v,tones in zip(colorslot.data,colors):
        v.color=tuple(max(.001,min(1,k*t)) for k,t in zip(base[:3],tones))+(1,)


class Hand:
    # Six edges shared by each adjacent pair at the crotch of the fingers.
    # Each phalanx has 24 vertices per ring, the palm has 60.
    def __init__(self,g):
        self.g=g; self.label=g.name
        self.L=g is LEAD
        self.v=[];self.c=[];self.f=[];self.nails=[]
        self.bounds=[42.0,20.5,-1.55,-22.1,-40.0]
        self.centres=[(x+y)*.5 for x,y in zip(self.bounds,self.bounds[1:])]
        self.knuckle_y=[-3,0,-.6,-4.7] if self.L else [-6.,-.5,1.6,-.8]
        self.knuckle_z=[33.,35.,33.6,30.4]
        self.shift=0 if self.L else -1.7

    def add(self,xyz,shade=1.,warm=0.):
        p=V(xyz)
        # Compression against a hard pole flattens the pad, including the web
        # between thumb and index, without moving any of the knuckles.
        r=hypot(p.y,p.z)
        if r<20.6:
            delta=RADIUS*1000+.11-r
            k=.5*(sqrt(delta*delta+.105)+delta)
            p.y*=1+k/r;p.z*=1+k/r
            shade*=1-.135*sat((20.6-r)/3.5)
        self.v.append(p)
        self.c.append((shade*(1+.095*warm),shade*(1-.105*warm),shade*(1-.065*warm)))
        return len(self.v)-1

    def link(self,a,b,omit=()):
        assert len(a)==len(b)
        for j in range(len(a)):
            if j in omit:continue
            k=(j+1)%len(a)
            self.f.append((a[j],b[j],b[k],a[k]))

    def palm(self):
        # Sections swept from the distal forearm, across the two carpal pads,
        # into a slightly staggered row of metacarpal heads.
        g=self.g
        self.rings=[]
        for along in (-18,-9,0,5,10,16,22,28,34,40,46,52,58,63,67):
            ring=[]
            for j in range(60):
                if j<=24 or 30<=j<=54:
                    k=j if j<=24 else 54-j
                    side=1 if j<=24 else -1
                    t=k/24; x=1-2*t
                    az=1.045*x+.075*x**5
                    u=sin(az); v=cos(az)*side
                    b=az if side==1 else pi-az
                else:
                    m=(j-24 if j<30 else 60-j)/6
                    az=1.12+m*(pi-2.24)
                    u=sin(az)*(-1 if j<30 else 1);v=cos(az)
                    b=az if j>54 else -az
                    side=0; x=copysign(1,u)
                p=g.cuff(along,b,-1.0)
                root=g.w+g.d*along
                t=max(0,along)/74
                # The palm widens on the thumb side. Revolve the transverse
                # arch gradually around the shaft instead of shearing the wrist.
                skew=(.13 if self.L else .29)*(1-ease((t-.34)/.7))
                width=41.3+1.4*sin(t*pi)
                xx=x*.863 if side else copysign(.863+.137*sin(m*pi),u)
                X=root.x+(width*xx)*cos(skew)
                Y=root.y-width*xx*sin(skew)+(2.2*x if self.L else .34*x)
                shaft=exp(-((Y+3.)/15.)**2)
                thenar=gauss(x-.42,.53)*gauss(t-.43,.33)
                hypoth=gauss(x+.56,.4)*gauss(t-.49,.32)
                ztop=49.1-4.7*x*x+1.65*x+1.2*gauss(t-.15,.24)
                zlow=12.2-12.3*thenar-7.9*hypoth+6.45*shaft+4*x*x
                zlow=min(zlow,ztop-18)
                # Metacarpal tendons and dimples disappear at the wrist crease.
                bump=sum(gauss(X-c+.4*(1-t)*abs(g.w.x),5) for c in self.centres)
                ztop+=.97*bump*gauss(t-.72,.32)
                if side==1: Z=ztop-4.2*x**8
                elif side==-1: Z=zlow+4.8*x**8
                else: Z=(ztop-4.2)*(1-m)+(zlow+4.8)*m
                blend=ease((along+1)/46)
                # Side-specific knuckle positions come directly from the four
                # finger roots. No overlap or extra palm cap between them.
                p=p.lerp(V((X,Y,Z)),blend)
                if along>28:
                    anchor=V((g.w.x*(1-t),g.w.y*(1-t),0))
                    p.x+=(anchor.x-root.x)*ease((t-.39)/.54)
                    p.y+=(anchor.y-root.y)*ease((t-.39)/.54)
                if along>=46:
                    q=self.v[self.rim[j]]
                    k=ease((along-43)/31)
                    p.x+=k*(q.x-p.x)
                    p.y+=k*((q.y-(74-along))-p.y)
                    p.z+=k*(q.z-p.z)
                shade=.93+.046*v+.036*bump
                shade-=.12*gauss(along-9,2.1)*max(0,-v)
                ring.append(self.add(p,shade,.45*thenar))
            self.rings.append(ring)
        # Leave an actual opening for the first metacarpal. The rest of the
        # thenar muscle is built on the hand, not a sphere on the palm.
        self.rings.append(self.rim)
        self.f.append(tuple(self.rings[0]))
        for k,(a,b) in enumerate(zip(self.rings,self.rings[1:])):
            self.link(a,b,range(47,57) if 5<=k<11 else ())
        self.base=([self.rings[5][i] for i in range(47,57)]+
                   [self.rings[j][57] for j in range(5,11)]+
                   [self.rings[11][i] for i in range(57,47,-1)]+
                   [self.rings[j][47] for j in range(11,5,-1)])

    def finger_roots(self):
        self.roots=[]
        for i,x in enumerate(self.centres):
            ring=[]
            for k in range(24):
                if i and (k<=3 or k>=21):
                    ring.append(self.roots[i-1][(12-k)%24]);continue
                a=k*tau/24
                width=(self.bounds[i]-self.bounds[i+1])*.5
                top=sin(a)>=0
                depth=(13.9,14.35,13.8,12.25)[i] if top else (14.1,15.2,14.5,12.)[i]
                if (i<3 and 9<=k<=15) or (i>0 and (k<=3 or k>=21)):
                    f=(k-9)/6
                    X=self.bounds[i+1]
                    Y=(self.knuckle_y[i]+self.knuckle_y[i+1])*.5+3.6+2.8*sin(pi*f)
                    Z=(self.knuckle_z[i]+self.knuckle_z[i+1])*.5+(1-2*f)*depth*.73
                    shadow=.91-.31*sin(pi*f)
                else:
                    X=x+width*max(-1,min(1,signed(cos(a),.94)*(1.285 if cos(a)<0 and i<3 or cos(a)>0 and i>0 else 1.)))
                    Y=self.knuckle_y[i]+4.+(.7 if top else .25)*sin(a)
                    Z=self.knuckle_z[i]+depth*signed(sin(a),.77)
                    shadow=1.015-.105*abs(cos(a))
                ring.append(self.add((X+self.shift,Y,Z),shadow,.52*max(0,sin(a))))
            self.roots.append(ring)
        self.rim=([self.roots[i][k] for i in range(4) for k in range(3,9)]+
                  self.roots[-1][9:15]+
                  [self.roots[i][k] for i in reversed(range(4)) for k in range(15,21)]+
                  self.roots[0][21:]+self.roots[0][:3])
        assert len(self.rim)==60 and len(set(self.rim))==60


    def finger(self,i):
        # The proximal phalanges are straighter than the rolled fingertips.
        # Each tips over the cylinder at a different point; the little finger
        # barely reaches the underside. The rear hand closes more firmly.
        x=self.centres[i]+self.shift
        y=self.knuckle_y[i]
        z=self.knuckle_z[i]
        w=(10.0,10.45,9.64,8.47)[i]
        h=(10.05,10.45,9.8,8.8)[i]
        reach=(0,5.0,1.9,-7.7)[i]+(-.6 if self.L else 1.3)
        spread=(1.36,.58,.12,-.54)[i]+(0 if self.L else 1.30)
        kn=(-.44,1.2,-.22,-2.9)[i]
        rise=(1.3,.45,-.9,-3)[i];short=(.2,.4,-.13,-1.)[i]
        a=(0 if self.L else .8)+(.86,.34,.26,-1.25)[i]
        # Stations in approximate millimetres of arc length, from the MCP.
        path=[(-6,-1.8,y-4,z+.3,1.07,1.16),(3,0,y+3.9,z,1.04,1.145),
              (11,spread*.4,y+11.5,z-1.1,1.006,1.05),
              (22,spread*.78,18.3+.31*y,26.55+kn,.93,.971),
              (30,spread*.92,24.45+.18*y,21.+kn,.986,1.),
              (38,spread,29.05+short,13.4+kn,1.068,1.082),
              (42,spread,29.67+short,9.2+kn,1.021,1.0),
              (52,spread-.27,27.78+short,-1.85-.22*reach,.893,.907),
              (59,spread-.55,26.37+short,-10.8-.37*reach,.914,.92),
              (64,spread-.88,24.04+short,-16.6-.44*reach,.985,.969),
              (68,spread-1.08,20.78-.14*reach,-20.36-.47*reach,.945,.903),
              (74,spread-1.42,14.4-.44*reach,-23.5-.44*reach,.884,.89),
              (80,spread-1.89,7.45-.72*reach,-26.32-.28*reach+.3*(-a),.879,.88),
              (84,spread-2.19,3.4-.84*reach,-27.02-.20*reach-.36*a,.852,.835),
              (87,spread-2.32,.2-.93*reach,-27.17-.19*reach-.42*a,.746,.71),
              (89,spread-2.43,-2.06-.99*reach,-27.19-.134*reach-.38*a,.562,.52),
              (90.5,spread-2.46,-3.68-reach,-26.91-.13*reach-.37*a,.295,.301),
              (91,spread-2.49,-4.19-reach,-26.85-.13*reach-.37*a,.088,.101)]
        def frame(t):
            dx,Y,Z,rx,ry=hermite(path,t)
            cen=V((x+dx,Y,Z))
            f=(V(hermite(path,t+.38)[:3])-V(hermite(path,t-.38)[:3])).normalized()
            f=f.lerp(V((0,Z,-Y)).normalized(),.68*ease((t-1)/11)*ease((85-t)/12)).normalized()
            twist=radians((2.4,1.8,-3.7,-8.6)[i])*ease((t-10)/57)
            u=(V((1,0,0))-f*f.x).normalized()
            n=u.cross(f)
            return cen,u*cos(twist)+n*sin(twist),n*cos(twist)-u*sin(twist),w*rx,h*ry
        stations=[9.5,13.,17.,23.,28.,31.,33,34.4,35.6,36.5,37.45,38.6,39.7,40.6,41.8,43.5,45,48,52,56,59,60.8,61.9,62.8,63.7,64.6,65.65,67.2,69,71,73,75,78,81,83,85,86.8,88.3,89.5,90.5,91]
        self.phalanges(('Index','Middle','Ring','Little')[i],frame,self.roots[i],stations,
                       ((37.9+.6*rise,1.0),(63.5-.21*reach,.72)),(72.3+.15*i,86.8),i)

    def phalanges(self,name,frame,start,stations,joints,bed,id):
        is_thumb=id==4
        count=len(start)
        prev=start
        if is_thumb:self.thumb_rows=[start]
        def shape(t,angle):
            p,u,v,w,h=frame(t)
            dx=cos(angle); nz=sin(angle)
            x=signed(dx,.858)
            z=signed(nz,.845 if nz>0 else .921)
            upper=max(0,nz);lower=max(0,-nz)
            # Extensor folds break up at the sides of the joints. Use both
            # surface relief and vertex colour, no dark rings around the digits.
            wrinkle=warmth=flexion=swelling=0.
            for j,(where,strength) in enumerate(joints):
                centre=where+.67*sin(1.6*id+j)+.31*sin(5.33*x+.93*id)+1.7*x*x+.4*x
                d=t-centre
                roll=.83*gauss(d-.42,.92)+.44*gauss(d-2.91-.8*x,.94)+.44*gauss(d+2.73+.82*x,.99)
                roll*=.91+.15*cos(4.9*x+.82*id)
                wrinkle+=strength*roll*upper**1.57
                flexion+=strength*lower**2*gauss(d-1.1*x,.96)
                warmth+=strength*gauss(d,7.)
                swelling+=strength*(.42*gauss(d,4.1)+.65*gauss(d+4.1,6.1))
            tip=ease((t-bed[0]+5)/10.)
            cut=gauss(t-bed[0]-.96*x*x,1.27)*upper**5
            rim=gauss(abs(x)-.68,.12)*upper*tip*ease((bed[1]+2.-t)/3)
            pad=gauss(t-bed[0]-5,6.2)
            z_mm=z*h-wrinkle+.63*flexion+.48*swelling*upper-.49*cut+.45*rim
            # Raised knuckles, lateral tendon grooves, and two shallow folds
            # emerging as the proximal phalanx leaves the metacarpal head.
            if not is_thumb:
                z_mm+=(.95*gauss(t-11,5.3)-.46*gauss(t-19,4))*upper**2
                z_mm-=.38*gauss(abs(x)-.56,.2)*upper*gauss(t-22,14)
                z_mm-=.23*gauss(t-10-3.35*x*x,2.)*upper
            z_mm+=(-.64*pad*lower+.27*gauss(x,.32)*upper*gauss(t-joints[-1][0]+9,7))
            x_mm=x*(w+.32*swelling+.29*lower-.12*upper)
            pos=p+u*x_mm+v*z_mm
            if not is_thumb:
                # Soft-tissue compression flattens the touching sides, leaving
                # a narrow gap at the tips. Do not change the finger spacing.
                drift=(0 if self.L else 1.26)*ease(t/34.)-.9*ease((t-50)/18.)
                lo=self.bounds[id+1]+self.shift+drift+.16
                hi=self.bounds[id]+self.shift+drift-.16
                if id<3:pos.x+=smooth_raise(lo-pos.x,.42)
                if id>0:pos.x-=smooth_raise(pos.x-hi,.42)
                if t<27 and lower>0:
                    pos.y+=1.18*ease((27-t)/13.)*lower
            elif t>29 and nz<.32:
                self.oppose(pos,t)
            shade=.974-.194*dx*dx-.135*lower-.53*wrinkle-.169*flexion-.192*cut-.15*rim
            shade+=.059*gauss(t-14,7.4)*upper-.072*gauss(t-22.,4.9)
            shade+=.068*gauss(x,.52)*upper+.039*pad
            tint=1.18*warmth+.89*pad+.23*lower+.215*cos(t*.21+id+x)+.34*gauss(t-11,6.)
            return pos,shade,tint
        for t in stations:
            row=[self.add(*shape(t,tau*k/count)) for k in range(count)]
            if is_thumb:self.thumb_rows.append(row)
            self.link(prev,row);prev=row
        self.f.append(tuple(reversed(prev)))
        self.nails.append((name,shape,frame,bed,id))

    def nail(self,name,shape,frame,bed,id):
        # The nail is a curved insert. The cuticle, two lateral grooves and
        # rounded free edge follow the skin on the distal phalanx.
        lo,hi=bed
        if id==3:lo-=.12;hi-=1.42
        sections=[(0,.29),(.036,.58),(.077,.797),(.14,.927),(.25,.991),(.43,1),(.605,.977),(.78,.968),(.88,.958),(.933,.914),(.975,.756),(1.,.488)]
        rows=[];inside=[];tones=[]
        for j,(k,w) in enumerate(sections):
            row=[];under=[]
            for m in range(-6,7):
                f=m/6;x=f*w
                t=lo+(hi-lo)*k+1.36*x*x*(1-1.79*k)+.16*x*id
                a=acos(signed(x*(.65 if id!=4 else .644),1/.858))
                pt,_,_=shape(t,a)
                _,u,n,_,_=frame(t)
                # Register the insert to the *evaluated* skin. The very short
                # little fingernail can twist if a section changes direction
                # abruptly, so its arc uses the average of nearby tangents.
                if id==3:
                    p0=shape(t-1.35,a)[0];p1=shape(t+1.35,a)[0]
                    pt=pt.lerp((p0+p1)*.5,.61)
                world=self.g.at(pt)
                projected,normal,_,offset=self.skin.find_nearest(world)
                if normal.dot(self.g.at(n)-self.g.origin)<0 or offset>.00165:
                    raise ValueError('Check nail registration on '+name)
                # The edges embed into the surrounding skin. High centre stays
                # proud by just a fraction of a millimetre.
                lift=.354+.105*(1-x*x)-.46*f**8-.34*(1-ease(k/.13))-.073*ease((k-.92)/.08)
                if j==0:lift-=.27
                if j==len(sections)-1:lift-=.086
                direction=(self.g.at(n)-self.g.origin).normalized()
                row.append(projected+direction*(lift*.001))
                under.append(projected-direction*.00041)
                shine=.96+.075*(1-x*x)-.11*f**6-.095*gauss(k,.125)+.053*gauss(k-.16,.09)
                tip=ease((k-.812-.062*abs(x))/.111)
                moon=gauss(k-.075+.094*x*x,.054)*gauss(x,.76)
                tones.append((shine+.31*tip+.088*moon,shine+.69*tip+.18*moon,shine+.68*tip+.19*moon))
            rows.append(row);inside.append(under)
        if not self.L:
            rows.reverse();inside.reverse(); tones=[c for r in reversed([tones[k:k+13] for k in range(0,len(tones),13)]) for c in r]
        ob=closed_patch(self.label+name+' | nail',rows,inside,'Grip | nail',sub=1)
        colour_surface(ob,tones*2)


    def oppose(self,p,t):
        # A rounded support envelope of the two opposing fingertips limits
        # the thumb pad. Contact is evaluated in the common grip frame.
        a=p.dot(self.across); bump=0
        h=p.dot(self.push)
        for x,l,y in self.tips:
            bump=max(bump,y-h-.046*((x-p.x)**2+(a-l)**2)+.58)
        if bump>0:p+=self.push*(bump*ease((t-29.)/11.))

    def thumb(self):
        # The thenar eminence lies on the palm, with a saddle that fans out
        # around the first metacarpal. The two thumbs oppose different fingers.
        self.push=V((0,-.56,-.83)).normalized()
        self.across=V((0,-self.push.z,self.push.y))
        self.tips=[(p.x,p.dot(self.across),p.dot(self.push)) for p in self.v if -3<p.x and p.z<-22 and p.y<11]
        L=self.L
        a=(2.9 if L else -1.2)
        b=(-1.15 if L else -1.9)
        path=[(-16,8+self.shift,-47.,15.4,20.1,18.2),
              (0,21.7+self.shift,-38.,11.1,18.1,16.5),
              (10,28.0+self.shift,-33.35,5.45,15.58,14.35),
              (20,33.12+self.shift,-30.69,-2.5,13.91,13.7),
              (27,35.46+self.shift,-28.93,-9.,13.28,12.78),
              (31,36.1+self.shift,-27.67,-12.85,12.93,12.4),
              (41,35.98+self.shift,-23.74,-22.8,11.52,11.611),
              (49,34.34+self.shift,-19.97+b,-30.1,11.66,11.1),
              (57,30.45+.35*a,-14.06+b,-37.65,12.305,11.74),
              (61,27.73+.48*a,-10.91+b,-40.51,12.0,11.26),
              (66,24.02+.65*a,-6.96+b,-42.99,11.26,10.4),
              (73,18.77+.87*a,-1+b,-45.63,10.97,9.62),
              (79,14.09+a,3.34+b,-46.6,10.49,9.31),
              (83,11.52+a,6.1+b,-47.1,9.27,8.16),
              (86,9.17+a,8.2+b,-47.27,7.,6.3),
              (88,7.4+a,9.58+b,-47.2,4.2,3.6),
              (89,6.5+a,10.1+b,-47.14,1.2,1.08)]
        def frame(t):
            x,y,z,w,h=hermite(path,t)
            span=2.4+6.4*gauss(t-57,14)
            f=(V(hermite(path,t+span)[:3])-V(hermite(path,t-span)[:3])).normalized()
            q=ease((t-18)/65)
            n=V((.86-.77*q,-.69+.47*q,.115-1.12*q))
            u=f.cross(n).normalized()
            return V((x,y,z)),u,u.cross(f).normalized(),w,h
        ctr,u,n,w,h=frame(6.)
        old=self.base
        def cost(k):
            return sum((self.v[old[(i+k)%32]]-ctr-u*(w*cos(i*tau/32))-n*(h*sin(i*tau/32))).length_squared for i in range(32))
        k=min(range(32),key=cost)
        start=old[k:]+old[:k]
        # Bridge the slightly squared, oblique opening into the thumb. A lifted
        # web below the index, and volume on the palm side, soften the transition.
        row=[]
        for i,v in enumerate(start):
            p=self.v[v]; angle=tau*i/32
            pt=ctr+u*(w*cos(angle))+n*(h*sin(angle))
            dx=pt-ctr
            pos=p.lerp(pt,.55)+1.7*dx.normalized()
            row.append(self.add(pos,.974,.34))
        self.link(start,row)
        self.phalanges('Thumb',frame,row,[6.,11.,16.,20.,23.,25.,26.7,28,29.2,30.7,32,33.6,35.,37,40.,44.,48.,51.,53.,54.7,56,57.1,58.4,59.4,60.8,62.4,64.,66.,68.,70.,73.,76.,79.,81.,83.,85.,86.,87.2,88.2,89.],
                       ((29.,.86),(57.6,1.)),(65.6,83.65),4)
        self.relax_web(row)

    def relax_web(self,row):
        links={}
        for face in self.f:
            for v,q in zip(face,face[1:]+face[:1]):
                links.setdefault(v,set()).add(q);links.setdefault(q,set()).add(v)
        field=set(self.base)|set(range(row[0],row[0]+3*32))
        for step in range(15):
            if step in (0,3):field.update(q for i in list(field) for q in links[i])
            out={}
            for i in field:
                pt=self.v[i].lerp(sum((self.v[j] for j in links[i]),V())/len(links[i]),.51)
                r=hypot(pt.y,pt.z)
                if r<19.:
                    pt.y*=19/r;pt.z*=19/r
                out[i]=pt
            for i,p in out.items():self.v[i]=p

    def model(self):
        self.finger_roots()
        self.palm()
        for i in range(4):self.finger(i)
        self.thumb()
        # Remove the unused sample points inside the thumb opening.
        used=sorted(set(k for face in self.f for k in face))
        mapping={k:i for i,k in enumerate(used)}
        faces=[tuple(mapping[k] for k in (face if self.L else reversed(face))) for face in self.f]
        obj=mesh(self.label+'Palm | sculpted grip',[self.g.at(self.v[i]) for i in used],faces,'Grip | palm',sub=1)
        colour_surface(obj,[self.c[i] for i in used])
        obj['grip_side']='lead' if self.L else 'rear'
        from mathutils.bvhtree import BVHTree
        bpy.context.view_layer.update()
        self.skin=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get())
        for nail in self.nails:self.nail(*nail)
        return obj


def build():
    handshake_materials()
    for grip in [LEAD,TRAIL]:
        h=Hand(grip);h.model()
        from tekko import Tekko
        Tekko(h).build()
