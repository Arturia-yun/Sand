"""Open-backed haraate. Four body courses and three independently hung tassets."""
from kit import *
from uniform import frame, torso_coords, lerp_dims

def cuirass():
    paint('Brown urushi','372420',.42,.22);paint('Dry lacquer','463023',.45,.19)
    paint('Oxhide','523728',.63);paint('Raw edge','906b48',.62);paint('Worn rim','826148',.47,.25)
    paint('Madder','733125',.78);paint('Faded red','904735',.77);paint('Old tack','93806a',.43,.63)
    paint('Iron shade','2b2625',.56,.19)
    # The plate edge reaches the flank below the arm, dropping away at the armpit.
    def shell(a,k,dr=0):
        w,h=lerp_dims([(0,.192,.151),(1,.187,.145),(2,.19,.144),(3,.211,.151),(4,.222,.161),(4.4,.231,.165)],k)
        z=.925+.067*k-.045*(max(0,k-2)*.5)**1.5*sin(a)**2-.008*cos(1.8*a)
        return frame(z,(w+dr)*sin(a),-(h+dr)*cos(a))
    for j in range(4):
        width=[1.75,1.765,1.766,1.19][j]
        def piece(a,t,dr=0):
            return shell(a,j+t,.009-.010*t+dr)
        def rim(t,dr=0):return [piece(width*i/22,t,dr) for i in range(-22,23)]
        band('Haraate | course %d'%(j+1),[rim(t) for t in (0,.1,.63,1,1.16)],'Brown urushi' if j in (1,2) else 'Dry lacquer',.008,.0021)
        tube('Haraate | rubbed lip',rim(.03,.0033),.0021,'Worn rim',7)
        if j>=2:tube('Haraate | binding',rim(1.13,.002),.004,'Oxhide',7)
        for s in (-1,1):
            tube('Haraate | leather piping',[piece(s*width,t) for t in (0,.24,.75,1.13)],.0039,'Oxhide',8)
            for a in (.20,.62,1.02,1.51):
                if a>width:continue
                for d in (-.029,.029):
                    b=(a+d)*s
                    # Tuck the uppermost laces into the course *below* the
                    # breast board. No cut ends poking through its lacquer.
                    stop=.49 if j==3 else 1.09
                    pts=[piece(b,t,r) for t,r in [(.14,-.001),(.185,.005),(.245,.008),
                         (.15+(stop-.15)*.56,.009), (stop-.106,.009),(stop-.056,.006),(stop,-.002)]]
                    tube('Odoshi | paired lacing',pts,.0038,'Madder' if d>0 else 'Faded red',8)
                    for t in (.19,stop-.055):ell('Odoshi | punched hole',piece(b,t,.004),(.0056,.0046,.0056),'Iron shade',10,6)
            for a in (.41,width-.07):ell('Hoshi | side rivet',piece(s*a,.3,.004),(.005,)*3,'Old tack',10,6)
        for m in range(5):
            az=-width+.117+((m*.72+j*.288)%(width*2-.29))
            tube('Wear | worn lacquer',[piece(az+k*.022,.03,.0054) for k in (0,.35,1.15,2.5)],[.0001,.001,.00145,.00005],'Raw edge',5)
    # Shallow scooped breast board. Turn the front toggles through leather eyes.
    def breast(a,t,dr=0):
        x=(.168-.03*t)*a
        y=-.180+.043*a*a+.017*t-dr
        z=1.157-.016*a*a+t*(.064+.022*a*a)
        return frame(z,x,y)
    def row(t,dr=0):return [breast(i/16,t,dr) for i in range(-16,17)]
    band('Haraate | chest board',[row(t) for t in (0,.3,.84,1)],'Brown urushi',.009,.0016)
    for t in (0,1):tube('Haraate | rawhide roll',row(t,.004),.0058,'Oxhide',8)
    tube('Haraate | rubbed lip',row(.95,.009),.0017,'Worn rim',6)
    for s in (-1,1):
        tube('Haraate | binding',[breast(s,t) for t in (0,.46,1)],.004,'Oxhide',8)
        for a in (.23,.53,.875):ell('Hoshi | fastening',breast(s*a,.36,.006),(.006,)*3,'Old tack',10,6)
        # Back harness is tied to the opposite flank, leaving the spine unarmoured.
        def strap(k):
            pts=[frame(z,(x+k*.015)*s,y) for x,y,z in [(.111,-.148,1.213),(.124,-.133,1.257),(.134,-.098,1.300),(.133,-.057,1.331),(.126,.006,1.341),(.109,.061,1.332),(.092,.095,1.305)]]
            for i in range(14):
                a=i/13
                z=1.292-.242*a-.013*k*a
                ang=pi+s*(-.427+1.802*a-.083*k*(1-a))
                pts.append(torso_coords(z,ang,.009+.009*(s==1)*exp(-((a-.25)/.21)**2)))
            pts.append(shell(-s*1.68,1.8-.18*k,.008))
            return spline(pts,3)
        band('Tasuki | crossed harness',[strap(k) for k in (-1,0,1)],'Oxhide',.008,.0015)
        for k in (-.91,.91):tube('Tasuki | rolled edge',strap(k),.0025,'Raw edge',6)
        for d in (-.009,.009):
            pts=[frame(z,x*s+d,y) for x,y,z in [(.102,-.144,1.191),(.109,-.164,1.204),(.111,-.167,1.233),(.122,-.149,1.253),(.123,-.129,1.262)]]
            tube('Takahimo | loop',spline(pts,3),.0046,'cord',10)
        tube('Kohaze | old metal toggle',[frame(1.222+.005*k,s*.111+k*.028,-.172-.002*cos(1.6*k)) for k in [-1,-.88,0,.87,1]],[.004,.0068,.006,.007,.004],'Old tack',14)
    # Three short kusazuri. The longer central piece has a second course.
    for side in [-1,0,1]:
        central=side==0
        def flap(a,t,dr=0):
            angle=side*1.032+a*(.529 if central else .456)
            z=.864-t*(.186 if central else .118)+.007*a*a+.013*sin(angle)*t
            flare=t if central else t*.69
            return frame(z,(.207+.085*flare+dr)*sin(angle),-(.164+.097*flare+dr)*cos(angle))
        for a in (-.71,.71):
            for d in (-.051,.051):
                az=side*1.032+(a+d)*(.529 if central else .456)
                tube('Kusazuri | suspension',spline([shell(az,.28,.006),shell(az,.09,.015),frame(.89,.208*sin(az),-.164*cos(az)),flap(a+d,.054,.015),flap(a+d,.198,.005)],3),.0048,'Bast',8)
        count=2 if central else 1
        for j in range(count):
            def piece(a,t,r=0):return flap(a,(j+1-t*1.1)/count,r+.005+.008*t)
            def strip(t,r=0):return [piece(i/12,t,r) for i in range(-12,13)]
            band('Kusazuri | pendant', [strip(t) for t in (0,.09,.56,1)],'Brown urushi' if central else 'Dry lacquer',.008,.002)
            for t in (0,1):tube('Kusazuri | leather edge',strip(t,.003),.0045,'Oxhide',7)
            tube('Kusazuri | rubbed lip',strip(.05,.007),.0018,'Worn rim',6)
            for a in (-1,1):tube('Kusazuri | binding',[piece(a,t) for t in (0,.35,.68,1)],.0038,'Oxhide',6)
            for a in (-.70,0,.70):
                for d in (-.048,.048):
                    tube('Odoshi | tasset lacing',[piece(a+d,t,r) for t,r in ((.16,0),(.205,.006),(.52,.007),(.8,.006),(.87,-.002))],.0036,'Madder' if d>0 else 'Faded red',6)
            for a in (-.89,.89):ell('Hoshi | tasset rivet',piece(a,.25,.005),(.005,)*3,'Old tack',9,5)
