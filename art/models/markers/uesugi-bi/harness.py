"""Marching stance and lacquered plates, all in the individual bearer's frame."""
from workshop import *
import legs
from workshop import body_point as P


def stride():
    step=STEP
    for s,tag in ((1,'L'),(-1,'R')):
        swing=step*s
        x=(.109+.019*abs(step))*s
        y=-.248*swing
        hip=V((.095*s,.012+.025*swing,.786))
        knee=V((x-.01*s,-.083-swing*.143,.418+.032*max(0,-swing)))
        turn=(.063+.123*abs(swing))*s
        f=V((sin(turn),-cos(turn),0))
        ankle=V((x,y,.1))
        # At toe-off rotate the whole sandal before setting the lowest point on the deck.
        start=len(objects);legs.waraji(tag,ankle,f,s)
        pitch=max(0,-swing)*.375
        rotate=Matrix.Translation(ankle) @ Matrix.Rotation(pitch,4,UP.cross(f)) @ Matrix.Translation(-ankle)
        for ob in objects[start:]:ob.data.transform(rotate)
        low=min(v.co.z for ob in objects[start:] for v in ob.data.vertices)
        for ob in objects[start:]:ob.data.transform(Matrix.Translation((0,0,-low)))
        ankle.z-=low
        legs.suneate(tag,ankle,knee,f,s)
        breeches(tag,ankle,knee,hip,s)
        # Bring the top of each splint under the gathered hem at the knee.
        for ob in objects:
            if not ob.name.startswith(tag+' | '):continue
            if any(k in ob.name for k in ('suneate iron','ridge','iron tack','kyahan','binding','side knot','side tie')):
                for v in ob.data.vertices:
                    a=(v.co-ankle).dot((knee-ankle).normalized())/(knee-ankle).length
                    v.co+=(knee-ankle)*(.055*min(1,max(0,(a-.52)/.27)))


def breeches(tag,ankle,knee,hip,s):
    # The same gathered work-trouser cut as the spear ashigaru, with a
    # fuller thigh and narrow, hanging folds appropriate to lightweight hemp.
    low=knee.lerp(ankle,.155)
    sections=[(-.082,low.x,low.y,.048,.049),(-.063,low.x,low.y,.063,.062),
              (-.042,low.x,low.y,.087,.083),(-.02,knee.x,knee.y,.106,.104),
              (.012,knee.x,knee.y,.113,.117)]
    for t,w,h in [(.12,.117,.129),(.26,.115,.14),(.41,.118,.148),
                   (.64,.127,.151),(.81,.133,.145),(1,.13,.127)]:
        c=knee.lerp(hip,t);sections.append((c.z-knee.z,c.x,c.y,w,h))
    sections.extend([(.85-knee.z,hip.x*.86,hip.y*.95,.12,.117),(.886-knee.z,hip.x*.83,hip.y*.83,.094,.095)])
    def pt(z,a):
        sample=z+.009*sin(3*a+.9*s)*exp(-((z-.012)/.105)**2)
        x,y,w,h=hands.hermite(sections,sample);t=(z+.075)/(.86-knee.z+.075)
        b=a+.13*s*t+.045*sin(7*t+s)
        # Deep narrow valleys beside long planar fabric folds, with small
        # compression creases only at the gathered knee.
        folds=.0034*(sin(7*b+1.1*t)+.49*cos(11*b-2*t+s))
        for j in range(9):
            q=atan2(sin(b-tau*j/9-.09*sin(4*t+j)),cos(b-tau*j/9-.09*sin(4*t+j)))
            folds-=.0082*exp(-(q/.061)**2)*(.42+.58*sin(pi*min(1,max(0,t))))
        gathers=.0039*sin(40*t+1.6*sin(3*b+8*t))*exp(-((t-.13)/.17)**2)
        diagonal=.0019*sin(16*t+2.4*sin(2*b+5*t)+s*b)
        r=(folds+gathers+diagonal)*min(1,max(0,(z+.081)*32))
        p=V((x+(w+r)*sin(a),y-(h+r)*cos(a),knee.z+z+.0024*sin(2*a+18*t+s)))
        # Keep the concealed upper cloth within the existing articulated skirt.
        k=max(0,min(1,(.871-p.z)/.298));fit=max(0,min(1,(p.z-(.538 if s<0 else .562))/.059))
        if fit:
            xx=p.x+.009*k;yy=p.y+.014
            width=.171+.115*k+(.023*min(k*2.8,1) if xx<0 else 0)
            depth=.137+.079*k if yy>=0 else .134+(.206 if s>0 else .105)*k
            q=sqrt((xx/width)**2+(yy/depth)**2)
            if q>1:p.x=xx*(1+fit*(1/q-1))-.009*k;p.y=yy*(1+fit*(1/q-1))-.014
        return p
    zs=sorted(set([z for z,*_ in sections]+[-.081+j*(.967-knee.z)/78 for j in range(1,78)]))
    surface(tag+' | light hemp trousers',[[pt(z,tau*j/120) for j in range(120)] for z in zs],'Light hemp',caps=True,sub=1)
    for side in (-1,1):
        path=[pt(z,s*(1.61+side*.012)) for z in zs if -.047<z<.81-knee.z]
        tube(tag+' | trouser seam',path,.00085,'clothDark' if side>0 else 'Light hemp',6)
    angles=[tau*j/88 for j in range(88)]
    closed_thread(tag+' | trouser turned hem',[pt(-.065,a) for a in angles],.00125,'Light hemp',7)


def torso():
    def ring_at(z,w,h,n=40):return [P(z,w*sin(j*tau/n),-h*cos(j*tau/n)) for j in range(n)]
    cut=[(.742,.161,.11),(.835,.164,.122),(.979,.153,.116),(1.094,.182,.123),
         (1.186,.212,.133),(1.25,.225,.109),(1.287,.21,.098),(1.319,.158,.086),(1.337,.119,.081),(1.34,.073,.072)]
    surface('Kosode | fitted tunic',[ring_at(*p) for p in cut],'cloth',caps=True,sub=1)
    tube('Neck',[P(1.25),P(1.298,0,-.002),P(1.352,0,-.014),P(1.434,0,-.021)],[.092,.078,.065,.063],'skin',24)
    for s in (-1,1):
        path=[(.001,.088,1.340),(.067,.066,1.345),(.097,.005,1.337),(.092,-.055,1.326),(.066,-.091,1.309),(.037,-.113,1.293),(-.013,-.128,1.254),(-.044,-.123,1.233)]
        def line(t):return spline([P(z+.019*t,(x-.006*t)*s,y+.004*t-.008*(s==1)) for x,y,z in path],3)
        ribbon('Eri | crossed collar',[line(k) for k in (-1,0,1)],'silk' if s>0 else 'twill',.009,.002)
        tube('Eri | silver grey lining',line(.98),.0035,'Smoke braid',7)
        tube('Eri | small fold',line(.72),.00115,'clothDark',6)
    # Smooth hotoke-style front and back plates. Only the flank opening
    # interrupts the forged surface, with no horizontal bands across the chest.
    profile=[(.868,.181,.146),(.913,.179,.147),(.969,.177,.151),
             (1.035,.187,.16),(1.101,.203,.17),(1.164,.215,.174),
             (1.218,.218,.165),(1.268,.214,.146),(1.325,.209,.135)]
    def axes(z):
        return hands.hermite(profile,z)
    def crown(a):
        q=abs(sin(a))
        return 1.253+.061*exp(-((q-.605)/.235)**2)-.065*q**8+.012*max(0,-cos(a))
    def shell(a,t,h=0):
        z=.874+(crown(a)-.874)*t;w,d=axes(z)
        taper=sin(pi*t)**1.3
        forged=(.00035*sin(9*a+17*t)+.00022*cos(17*a-11*t)+.00015*sin(31*a+26*t))*taper
        pressing=.0038*exp(-(sin(a)/.29)**2)*sin(pi*t)
        # A very shallow forged centre and uneven planishing break the
        # mechanical ellipsoid without introducing separate chest plates.
        r=h+forged+pressing
        return P(z,(w+r)*sin(a),-(d+r)*cos(a))
    ts=[j/66 for j in range(67)]
    for back in (False,True):
        angles=[(-pi/2+.008 if not back else pi/2+.008)+j*(pi-.016)/104 for j in range(105)]
        name='Hotoke dō | '+('back plate' if back else 'continuous breastplate')
        ob=ribbon(name,[[shell(a,t) for a in angles] for t in ts],'Forged lacquer',.007,.0014)
        uv=ob.data.uv_layers.new(name='Lacquer unwrap')
        for loop in ob.data.loops:
            row,col=divmod(loop.vertex_index,len(angles));uv.data[loop.index].uv=(col/(len(angles)-1),ts[row])
        for t in (0,1):
            tube('Hotoke dō | rolled lip',[shell(a,t,.0013) for a in angles],.0032,'Urushi rim',9)
        for a in (angles[0],angles[-1]):
            tube('Hotoke dō | flank return',[shell(a,t,.0008) for t in ts],.0024,'Raven',8)
        ribbon('Hotoke dō | leather neck binding',[[shell(a,t,.0043) for a in angles] for t in (.978,.987,1.)],'leather',.0018,.00045)
        tube('Hotoke dō | burnished neck wire',[shell(a,.978,.0051) for a in angles],.0008,'Old brass',7)
        for j in range(2,76,2):
            a=angles[0]+(angles[-1]-angles[0])*j/77
            tube('Hotoke dō | binding stitch',[shell(a-.002,.985,.0055),shell(a+.002,.998,.0057)],.0005,'Smoke braid',5)
        for a in ([pi-.99,pi+.99] if back else [-.99,.99]):
            for t in (.12,.78):
                p=shell(a,t,.0035);n=(shell(a,t,.012)-p).normalized()
                pegged('Hotoke dō | edge rivet',p,n,.0032,.0017,'Old brass',9)
        # Restrained fittings leave a broad uninterrupted lacquer reflection.
        for a in ([pi-.72,pi+.72] if back else [-.72,.72]):
            p=shell(a,.89,.002);n=(shell(a,.89,.012)-p).normalized()
            pegged('Hotoke dō | suspension rivet',p,n,.0041,.0024,'Old brass',9)
    # A narrow hinge at the left flank and tied closure at the right.
    for z in (.961,1.047,1.135):
        w,d=axes(z)
        for k in (-1,0,1):
            tube('Hotoke dō | side hinge',[P(z+k*.009-.0038,w+.002,0),P(z+k*.009+.0038,w+.002,0)],.0038,'Old brass',9)
        for sign in (-1,1):
            p=P(z,-w-.002,.019*sign)
            pegged('Hotoke dō | closure eyelet',p,V((-1,0,0)),.005,.002,'Old brass',9)
        tube('Hotoke dō | closure lace',spline([P(z,-w-.004,-.02),P(z+.008,-w-.012,-.006),P(z-.006,-w-.013,.008),P(z,-w-.004,.02)],5),.0027,'Navy braid',7)
    def badge(x,y):
        z=1.187+.033*y;w,d=axes(z);x=.033*x
        a=asin(x/w);return shell(a,(z-.874)/(crown(a)-.874),.0061)
    crest('Hotoke dō',badge,'Electrum')
    for s in (-1,1):
        def bridge(k,x):return P(1.277+.065*sin(k*pi)-.008*x,(.137+.024*x)*s,-.117*cos(pi*k))
        ks=[j/18 for j in range(19)]
        ribbon('Watagami | shoulder strap',[[bridge(k,x) for x in (-1,0,1)] for k in ks],'Raven',.013,.002)
        for x in (-1,1):tube('Watagami | rim',[bridge(k,x) for k in ks],.004,'Urushi rim',7)
        at=P(1.263,.121*s,-.166)
        for dx in (-.013,.013):
            pts=[P(1.314,.138*s+dx,-.12),P(1.289,.133*s+dx,-.15),P(1.259,.121*s+dx,-.169),P(1.242,.117*s,-.155)]
            tube('Kohaze | shoulder tie',spline(pts,4),.005,'Pale silk',7)
            for p in (pts[0],pts[-1]):pegged('Kohaze | eyelet',p,FRONT,.007,.003,'Old brass')
        tube('Kohaze | horn toggle',[at+V((-.029,-.008,.001)),at+V((.029,-.008,-.001))],.0062,'Brass',10)
    # Three turns of the obi, knotted off-centre so the hand and pole remain clear.
    surface('Obi | cloth body',[ring_at(z,w,d) for z,w,d in [(.835,.182,.147),(.845,.195,.154),(.88,.192,.152),(.905,.189,.15),(.908,.18,.14)]],'Obi charcoal',caps=True)
    for j in range(4):
        row=[P(.847+.015*j+.005*sin(2*a+1.5*j),.196*sin(a),-.156*cos(a)) for a in [tau*k/64 for k in range(64)]]
        closed_thread('Obi | turn',row,.00819,('Navy braid','Smoke braid','Navy braid','Sash knot')[j],8)
    cx=.034
    for s in [-1,1]:
        q=[P(z,cx+x*s,y) for x,y,z in [(.023,-.157,.883),(-.013,-.185,.892),(-.034,-.191,.863),(-.042,-.174,.855),(-.069,-.196,.812),(-.078,-.22,.766+.018*s)]]
        tube('Obi | hanging cord',spline(q,4),.009,'Pale silk',8)
        tube('Obi | silk knot',[q[-1]+UP*.016,q[-1]+UP*.005,q[-1]],[.011,.013,.012],'Navy braid',9)
        for j in range(9):
            offset=V((cos(tau*j/9),sin(tau*j/9),0))
            tube('Obi | silk tassel',[q[-1]+offset*.006,q[-1]+offset*.009+V((-.002*s,-.009,-.027)),q[-1]+offset*.012+V((-.003*s,-.016,-.039+.003*cos(j*5)))],[.0032,.0038,.0032],'Pale silk',5)
    for h in (-.011,0,.011):
        tube('Obi | hitch',spline([P(.857,cx+h,-.164),P(.874,cx+h,-.194),P(.894,cx+h,-.181),P(.895,cx+h,-.155)],4),.008,'Sash knot',7)
    tube('Obi | square knot',spline([P(.875,cx-.032,-.177),P(.88,cx,-.198),P(.866,cx+.032,-.18)],4),.012,'Navy braid',9)



def tassets():
    # Eight tassets pivot about the waist. The leading thigh picks up its two front panels.
    step=STEP
    for j in range(8):
        phi=(j+.5)*tau/8
        swing=max(0,cos(phi-copysign(.55,step)))**4*abs(step)
        takeup=.05*swing+.0135*(1-cos(phi)**2)
        def pt(u,t,h=0):
            a=phi+.368*u; c=cos(a);s=sin(a)
            x=(.188+.113*t+h)*s+.01*t*step
            y=-(.154+.091*t+h)*c-.012*t-.096*t*swing
            z=.854-(.301-takeup)*t+.008*(u**4)*t+.004*sin(j*2.6)*t
            return P(z,x,y)
        # An upper strip of dark rawhide is visible through the lacing.
        for sign in (-1,1):
            ribbon('Kusazuri | leather hanger',[[pt(.52*sign+.13*u,t,-.004) for u in (-1,1)] for t in (-.05,.2,.5,.8,.95)],'leather',.003,0)
        for k in range(5):
            def slat(u,v,r=0):return pt(u,(k+1.137-1.137*v)/5,.015-.012*v+r)
            span=[a/5 for a in range(-5,6)]
            ribbon('Kusazuri | %d.%d'%(j+1,k+1),[[slat(u,v) for u in span] for v in (0,.12,.6,.93,1)],'Raven' if k%2 else 'lacquer',.005,.00144)
            tube('Kusazuri | returned hem',[slat(u,.025,.001) for u in span],.0028,'Urushi rim',6)
            for u in (-.826,.826):
                q=slat(u,.406,.002)
                pegged('Kusazuri | tack',q,(slat(u,.406,.01)-q).normalized(),.00395,.0026,'Brass',7)
            # Paired silk tapes enter separate eyelets, cross the gap and pass underneath the next row.
            for sign in (-1,1):
                for d in (-.057,.057):
                    a=.505*sign+d
                    if k<4:
                        ps=[pt(a,(k+v)/5,r) for v,r in ((.687,.007),(.77,.016),(.96,.020),(1.128,.020),(1.229,.014),(1.297,.006))]
                        tube('Odoshi | double braid',ps,.00362,'Sash knot',6)
                    else:
                        ps=[slat(a+dx,.52+q,r) for dx,q,r in ((-.11,-.2,.0),(-.085,-.17,.004),(0,.0,.006),(.083,.14,.004),(.099,.159,.0))]
                        tube('Odoshi | end knot',ps,.00341,'Smoke braid',6)
            if k==4:
                tube('Kusazuri | brass hem',[slat(u,.084,.0022) for u in span],.00144,'Old brass',5)


def sidearm():
    from katana import build
    build()
