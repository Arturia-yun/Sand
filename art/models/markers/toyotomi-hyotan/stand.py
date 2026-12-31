"""Circular game base, independent socket and staff. Metres."""
from atelier import O,X,Y,Z,V,ray,side,mesh,turn,ring,wire,inlay,shell
from math import cos,sin,tau,pi

DECK=.104

def base(far):
    n=56 if far else 192
    body=[(0,.673),(.003,.684),(.008,.696),(.013,.706),(.022,.712),(.028,.714),
          (.081,.714),(.087,.713),(.093,.707),(.097,.699),(.099,.685)]
    if far:body=[body[i] for i in [0,3,5,6,10]]
    turn('Plinth | black lacquer',body,'Charcoal lacquer',n)
    foot=[(.011,.700),(.013,.712),(.016,.718),(.020,.720),(.022,.720),(.025,.717),(.026,.711),(.025,.701)]
    crown=[(.083,.710),(.084,.715),(.086,.718),(.089,.719),(.092,.718),(.096,.714),(.100,.705),(.102,.698),(.102,.692),(.100,.686),(.096,.687)]
    if far:
        foot=[foot[i] for i in [0,3,5,7]];crown=[crown[i] for i in [0,3,7,10]]
    turn('Plinth | gold foot',foot,'Gilt',n,cyclic=True)
    turn('Plinth | gold rim',crown,'Gilt',n,cyclic=True)
    turn('Plinth | inkstone deck',[(.095,.687),(.099,.695),(.102,.692),(.1036,.684),(DECK,.675)],'Stone ground',n)
    if not far:
        for j,z in enumerate([.029,.080]):ring('Plinth | hairline %d'%(j+1),z,.7138,.00083,'Antique brass',n,6)
        ring('Plinth | rim highlight',.0973,.711,.00105,'Rolled edge',n,6)
        ring('Plinth | incised border',DECK-.0009,.652,.00178,'Antique brass',n,8)
        ring('Plinth | twin border',DECK-.00038,.642,.0008,'Gilt',n,6)
        ring('Plinth | bottom shadow',.010,.698,.0015,'Iron',n,8)
    inlay('Kiri | gilt lacquer on top',.258,DECK,False,far)
    inlay('Kiri | gold front inlay',.046,.0547,True,far)
    socket(far)

def socket(far):
    n=28 if far else 96
    # A seated, fluted bronze fitting surrounds the staff. The mouth is open
    # so removing the staff leaves an actual socket instead of a filled disc.
    p=[(.102,.172),(.1045,.184),(.108,.191),(.113,.193),(.119,.192),(.122,.188),(.123,.171),
       (.125,.153),(.131,.140),(.137,.129),(.139,.104),(.135,.039),(.102,.039)]
    if far:p=[p[i] for i in [0,3,5,9,11,12]]
    turn('Socket | seat',p,'Iron',n,cyclic=True)
    if not far:
        ring('Socket | rolled bronze foot',.113,.192,.0021,'Gilt',n,8)
        ring('Socket | flange bead',.1264,.150,.0022,'Antique brass',n,8)
        for j in range(8):
            loc=ray((j+.5)*tau/8)*.166+Z*.123
            turn('Socket | rosette %02d'%j,[(-.001,.011),(.0005,.012),(.0016,.010),(.002,.007)],'Patina',20,center=loc)
            turn('Socket | tack %02d'%j,[(.0004,.006),(.002,.0078),(.004,.007),(.006,.0045),(.0064,.001)],'Gilt',16,center=loc)
    p=[(.132,.134,0),(.136,.136,.001),(.140,.134,.002),(.146,.126,.003),(.153,.113,.0048),
       (.164,.096,.006),(.177,.083,.0059),(.192,.074,.0046),(.208,.068,.0027),
       (.224,.066,0),(.232,.066,0),(.238,.063,0),(.240,.042,0),(.132,.042,0)]
    if far:p=[p[i] for i in [0,4,6,9,11,12,13]]
    rows=[]
    for z,r,k in p:
        rows.append([ray(tau*j/n)*(r+k*cos(8*tau*j/n))+Z*z for j in range(n)])
    shell('Socket | eight flutes',rows,'Sumi',cyclic=True,origin=Z*.184)
    if not far:
        for j in range(8):
            ps=[Z*z+ray(tau*j/8)*(r+k-.00026) for z,r,k in p[2:10]]
            wire('Socket | gilt rib %02d'%j,ps,.00193,'Antique brass',8)
        ring('Socket | lower collar',.138,.1354,.0031,'Gilt',n)
    p=[(.217,.058),(.222,.067),(.227,.068),(.232,.064),(.235,.059),(.247,.057),
       (.260,.0546),(.304,.0528),(.315,.054),(.321,.055),(.327,.052),(.330,.048),(.331,.036),(.217,.036)]
    if far:p=[p[i] for i in [0,2,5,7,9,11,12,13]]
    turn('Socket | tapered ferrule',p,'Antique brass',n,cyclic=True)
    turn('Socket | black sleeve',[(.246,.055),(.249,.057),(.253,.0572),(.301,.0551),(.305,.052),(.247,.051)],'Urushi',n,cyclic=True)
    ring('Socket | polished mouth',.320,.053,.003,'Gilt',n,4 if far else 9)
    if not far:
        for j,z in enumerate((.228,.242,.252,.300,.308,.325)):
            r=(.067,.057,.057,.055,.054,.053)[j]
            ring('Socket | chasing',z,r,.00115,'Rolled edge' if j%2==1 else 'Gilt',n,7)
        for j in range(4):
            a=tau*j/4;d=ray(a);center=Z*.276+d*.056
            turn('Socket | sleeve rivet',[(-.001,.006),(.001,.006),(.0027,.0045),(.0034,.0012)],'Gilt',20,d,center)

def staff(far):
    n=14 if far else 56
    def rad(z):return .0372-.0058*(z-.1)/2.8
    turn('Pole | black lacquer',[(z,rad(z)) for z in (.104,.339,1.35,2.2,2.908)],'Urushi',n)
    # Interrupted gilded bands are left visible on the dark shaft, as in the scroll.
    for i,z in enumerate((.390,1.156,1.945,2.711)):
        r=rad(z);dz=.029 if i!=3 else .022
        p=[(-1,.987),(-.9,1.067),(-.77,1.087),(-.64,1.072),(-.50,1.063),(.50,1.065),(.64,1.074),(.77,1.087),(.9,1.068),(1,.987)]
        if far:p=[p[0],p[2],p[7],p[-1]]
        turn('Pole | gold band %d'%(i+1),[(z+k*dz,r*a) for k,a in p],'Gilt',n)
        if not far:
            for s in (-1,1):
                ring('Pole | incised seam',z+s*.54*dz,r*1.061,.00075,'Patina',n,6)
                ring('Pole | turned lip',z+s*.778*dz,r*1.082,.00081,'Rolled edge',n,6)
                ring('Pole | lacquer bead',z+s*(dz+.006),r,.00115,'Sumi',n,6)
            center=Z*z-ray(.42)*r*1.065
            turn('Pole | rear pin',[(-.0006,.0035),(.00088,.0036),(.0014,.0025),(.00151,.0004)],'Antique brass',14,-ray(.42),center)
    if not far:
        for j,z in enumerate((.427,1.082,1.193,1.871,1.982,2.637)):
            r=rad(z);ps=[]
            for i in range(12*28+1):
                t=i/(12*28);a=t*tau*12
                ps.append(ray(a)*(r+.00069)+Z*(z+t*.036))
            wire('Pole | black silk binding %02d'%j,ps,.00153,'Braided silk',6)
            for d in (-.0015,.0375):ring('Pole | cord stop',z+d,r+.0005,.00172,'Plum lacquer',n,6)
    # A metal neck emerges over the suspension ring and disappears into the mouth.
    turn('Pole | upper spigot',[(2.709,.029),(2.722,.041),(2.754,.041),(2.784,.036),(2.862,.036),(2.877,.042),(2.917,.043)],'Sumi',n)
    for z in (2.777,2.865):
        turn('Pole | spigot ring',[(z-.008,.035),(z-.005,.040),(z+.005,.040),(z+.008,.035)],'Gilt',n)
        if not far:ring('Pole | spigot edging',z,.039,.0015,'Rolled edge',n,7)
