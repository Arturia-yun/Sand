"""Low, ridged bowl and a flexible, four-course nape guard. Chin at the origin."""
from workshop import *
from workshop import body_point as P
import portrait


def head():
    pos=P(1.378,0,-.033)
    frame=Matrix.Translation(pos) @ Matrix.Rotation(radians(6),4,'Z') @ Matrix.Rotation(radians(-3),4,'X') @ Matrix.Diagonal((.892,.9,.929,1))
    first=len(objects)
    portrait.build()
    # A dark brow band, visible only where the brim lifts over the temples.
    def layer(z,w,d):
        return [V((w*sin(a),-.001-d*cos(a),z-.011*sin(a)**2+.002*sin(a*5))) for a in [j*tau/64 for j in range(64)]]
    surface('Hachimaki | lining',[layer(z,w,d) for z,w,d in ((.153,.092,.102),(.16,.095,.105),(.186,.096,.108),(.194,.089,.102))],'linen',caps=True)
    closed_thread('Hachimaki | edge',layer(.155,.0925,.1025),.0016,'Smoke braid')
    # Sculpt the left and right, rear and front cords individually under the chin.
    for s in (-1,1):
        pts=[(.102*s,-.051,.164),(.092*s,-.05,.126),(.084*s,-.048,.084),(.072*s,-.043,.044),(.054*s,-.049,.018),(.032*s,-.063,.002),(.002*s,-.068,-.006)]
        tube('Shinobi-no-o | front lace',spline(pts,4),.0063,'Navy braid',9)
        tube('Shinobi-no-o | edge',[v+FRONT*.0056 for v in spline(pts,4)],.00115,'Smoke braid',6)
        tube('Shinobi-no-o | ear loop',spline([(.125*s,.045,.162),(.106*s,.04,.104),(.098*s,.021,.065),(.071*s,-.01,.039),(.028*s,-.058,.004)],4),.005,'Navy braid',8)
        end=[(0,-.069,-.005),(-s*.012,-.081,-.012),(-s*.021,-.078,-.023),(-s*.027,-.074,-.047),(-s*.031,-.083,-.064+.013*s)]
        tube('Shinobi-no-o | end',spline(end,4),.0042,'Navy braid',7)
        pegged('Shinobi-no-o | end bead',end[-1],-UP,.0056,.006,'Old brass')
    ell('Shinobi-no-o | chin knot',(0,-.073,-.005),(.017,.012,.011),'Smoke braid',14,8)
    for ob in objects[first:]:ob.data.transform(frame)
    return frame


def bowl():
    # 24 narrow ribs gather under a modest tehen fitting. The crown leans backwards.
    def cap(a,k,d=0):
        angle=k*pi*.49
        r=cos(angle)**.82
        return V(((.115*r+d)*sin(a),.007+.017*k-(.134*r+d)*cos(a),.148+.149*sin(angle)+.02*cos(a)*(1-k)**1.8+d*sin(angle)))
    az=[j*tau/120 for j in range(120)]
    ks=(0,.026,.085,.164,.258,.35,.46,.55,.64,.74,.83,.9,.96,.993)
    rows=[[cap(a,k) for a in az] for k in ks]
    surface('Hachi | black lacquered bowl',rows,'Raven',caps=True)
    # Rim, band and pins at the base of each forged panel.
    for j in range(24):
        a=tau*(j+.5)/24
        tube('Hachi | suji %02d'%(j+1),[cap(a,k,.00058) for k in ks[1:-1]],
             [.00176+.00063*sin(pi*k) for k in ks[1:-1]],'Urushi rim',7)
        p=cap(a,.09,.0018); n=(p-cap(a,.09)).normalized()
        pegged('Hachi | fastening',p,n,.00263,.0023,'Old brass',8)
    ribbon('Koshimaki | brow band',[[cap(a,k,.002) for a in az+[tau]] for k in (0,.011,.042,.059)],'Raised iron',.004,.0008)
    for k,mat in ((.005,'Urushi rim'),(.064,'Old brass')):closed_thread('Hachi | binding',[cap(a,k,.0034) for a in az],.00165,mat,6)
    pos=V((0,.023,0))
    for z,r,th,mat in [(.294,.034,.005,'Raised iron'),(.298,.030,.005,'Old brass'),(.301,.024,.005,'Raven'),(.305,.017,.006,'Brass')]:
        surface('Tehen | layered flower',[[pos+V(((r+d)*sin(a)*(1+.062*cos(12*a)),-(r+d)*cos(a)*(1+.062*cos(12*a)),z+h)) for a in az] for h,d in ((-.001,0),(.002,.001),(th,-.001))],mat,caps=True)
    for r,w,mat in ((.014,.0023,'Electrum'),(.009,.002,'Raven')):closed_thread('Tehen | lip',ring(r,.312,48,pos),w,mat,7)
    tube('Tehen | dark recess',[pos+UP*.31,pos+UP*.312],.009,'Ink',20)
    # Rear kasajirushi-no-kan, with a short dark silk knot.
    q=cap(pi,.225,.004)
    pegged('Hachi | ring stud',q,-FRONT,.010,.006,'Brass',14)
    closed_thread('Hachi | ring',[q+.007*(-FRONT)+V((.014*sin(tau*i/32),0,-.014+.014*cos(tau*i/32))) for i in range(32)],.0024,'Brass',8)
    for s in (-1,1):
        p=q+V((0,.008,-.027))
        tube('Hachi | tied ends',spline([p,p+V((s*.009,.009,-.007)),p+V((s*.019,.013,-.013)),p+V((s*.011,.007,-.021)),p+V((0,0,-.003)),p+V((s*.005,.003,-.018)),p+V((s*.022,.01,-.076))],4),.0037,'Navy braid',7)


def visor():
    # A shallow crescent peak with a slightly up-turned centre.
    def at(u,t,h=0):
        a=u*1.09; tip=(1-abs(u)**1.57)
        h0=.176-.023*u*u
        return V(((.106+.014*t)*sin(a),-.128*cos(a)-t*(.012+.048*tip),h0-(.026-.002*tip)*t+.013*t**3*tip+.009*(1-abs(u)**.63)*t+h))
    xs=[j/26 for j in range(-26,27)]
    ribbon('Mabisashi | peaked visor',[[at(u,t) for u in xs] for t in (-.02,.03,.18,.47,.69,.87,.96,1)],'lacquer',.005,.001)
    tube('Mabisashi | turned outer lip',[at(u,1) for u in xs],.0031,'Urushi rim',8)
    tube('Mabisashi | fine brass line',[at(u,.923,.0024) for u in xs],.0013,'Old brass',6)
    for s in (-1,1):
        tube('Mabisashi | edge',[at(s,j/8) for j in range(9)],.00269,'Urushi rim',7)
    for j in range(-4,5):
        u=j*.205
        pegged('Mabisashi | stud',at(u,.224,.0025),V((0,-.47,.9)),.0037,.00268,'Brass',9)
    # Brass mounting bracket. A small round crest takes the place of a general's large maedate.
    p=V((0,-.136,.218))
    ribbon('Haraidate | standing mount',[[V((x,y,z)) for x in (-.010,.01)] for y,z in ((-.15,.17),(-.137,.184),(-.132,.218),(-.113,.229))],'Old brass',.004,.001)
    n=V((0,-.973,.23)).normalized(); up=n.cross(RIGHT)
    tube('Haraidate | lacquer ground',[p+n*h for h in (-.006,-.002,0,.001)],[.033,.036,.036,.035],'Raven',56)
    closed_thread('Haraidate | rolled frame',[p+.0018*n+.0346*(RIGHT*cos(j*tau/64)+up*sin(j*tau/64)) for j in range(64)],.00168,'Brass',7)
    crest('Haraidate',lambda x,y:p+n*.0025+.030*(RIGHT*x+up*y),'Electrum')


def shikoro():
    # Lapped plates have independent bottom returns and paired silk suspension braids.
    def edge(t,a,h=0):
        phi=pi+a*(2.03-.131*t)
        return V(((.119+.045*t+h)*sin(phi),.009-(.141+.039*t+h)*cos(phi),.15-.148*t+.013*cos(phi)+.009*a**4+.011*t*a**4))
    span=[i/38 for i in range(-38,39)]
    for j in range(4):
        def pt(a,v,h=0):return edge((j+v*1.16)/4,a,.001+.009*v+h)
        ribbon('Shikoro | course %d'%(j+1),[[pt(a,v) for a in span] for v in (0,.18,.66,.94,1)],'lacquer' if j%2==0 else 'Raven',.004,.001)
        tube('Shikoro | hem',[pt(a,1,.001) for a in span],.0023,'Urushi rim',6)
        if j==3:tube('Shikoro | lower wire',[pt(a,.93,.0018) for a in span],.00142,'Old brass',6)
        for s in (-1,1):tube('Shikoro | return',[pt(s,v,.001) for v in (0,.31,.67,1)],.0025,'Urushi rim',7)
        for n in range(-5,6):
            a=.182*n
            if j<3:
                for sign in (-1,1):
                    ps=[edge((j+v)/4,a+sign*.014,h) for v,h in ((.49,.004),(.57,.011),(.778,.014),(1.08,.015),(1.21,.01),(1.39,.004))]
                    tube('Shikoro | sugake braid',ps,.0027,'Navy braid' if sign==1 else 'Smoke braid',6)
            else:
                for sign in (-1,1):
                    tube('Shikoro | cross knot',[pt(a+sign*dx,v,h) for dx,v,h in ((-.02,.336,0),(-.016,.385,.004),(.0,.488,.005+sign*.0014),(.016,.604,.004),(.021,.655,0))],.0022,'Smoke braid',6)
            if n<5:
                b=a+.091; p=pt(b,.42,.0016);normal=(pt(b,.42,.005)-p).normalized()
                pegged('Shikoro | hoshi',p,normal,.0031,.0025,'Old brass',7)
    # Small fukigaeshi on either side, rolled forward from the first plate.
    for s in (-1,1):
        def wing(u,v):
            x=.098+.055*u+.004*v-.008*v**4*u**3
            return V((x*s,-.056-.02*sin(pi*.87*u)-.008*v,.101+.021*u+.071*v+.005*sin(pi*u)-.009*u**4*v**4))
        ts=[j/15 for j in range(16)]
        ribbon('Fukigaeshi | turned cheek',[[wing(u,v) for u in ts] for v in (0,.1,.37,.63,.92,1)],'Raised iron',.005,.0012)
        for v in (0,1):
            tube('Fukigaeshi | rim',[wing(u,v) for u in ts],.0029,'Urushi rim',7)
            tube('Fukigaeshi | end',[wing(v,u) for u in ts],.0027,'Urushi rim',7)
        for u in (.15,.79):
            for v in (.16,.8):pegged('Fukigaeshi | rivet',wing(u,v)+FRONT*.002,FRONT,.0031,.0026,'Brass',8)


def helmet(frame):
    first=len(objects);bowl();visor();shikoro()
    for ob in objects[first:]:ob.data.transform(frame)

