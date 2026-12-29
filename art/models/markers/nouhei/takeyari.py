"""A single tapered cane, including the hollow cut, diaphragm and node scars."""
from kit import *

TRAIL=V((-.300,-.145,.832))
LEAD=V((.152,-.654,1.277))
AX=(LEAD-TRAIL).normalized()

def bamboo():
    for key,h,r in [('Culm','888148',.51), ('Culm tip','9a9551',.51),('Rind','7e773d',.61),
                    ('Node','65602f',.63),('Husk','aea062',.61),('Fibres','d5bf80',.59),
                    ('Pith','f1dca2',.68), ('Lumen','66502c',.78),('Septum','463521',.74)]:paint(key,h,r)
    # A transverse vector in the plane of the cut, and the direction of the opening.
    u,v=basis(AX,(.15,-1,.48))
    def ctr(t):return TRAIL+AX*t+(.002*sin(8*t)*sin(3.84*t))*v
    def rad(t):return .01925-.00119*(t+.50)+.00027*cos(16*t+.24)
    def pt(t,a,delta=0):
        r=rad(t)*(1+.012*cos(a*2+.6)+.004*cos(11*a)) + delta
        return ctr(t)+r*(u*cos(a)+v*sin(a))
    def row(t,dr=0):return [pt(t,tau*j/32,dr) for j in range(32)]
    # The visible blade is sliced right through one internode, with a real inner wall.
    heel=-.659; end=1.770; mid=1.914; span=.139
    def cut(a,s=1):
        t=mid-span*cos(a)*s
        return pt(t,a,(s-1)*rad(t))
    def rim(s):return [cut(tau*j/32,s) for j in range(32)]
    nodes=[-.598,-.388,-.159,.108,.382,.688,.996,1.292,1.593]
    divisions=[heel]+nodes+[end]
    for i,(a,b) in enumerate(zip(divisions,divisions[1:])):
        rows=[row(a+(b-a)*f,dr) for f,dr in [(0,.00095),(.055,.0006),(.2,.00016),(.48,0),(.82,.00023),(.96,.0006),(1,.00097)]]
        if b==end:rows[-2:]=[row(b-.016),row(b),rim(1)]
        surface('Takeyari | internode %02d'%i,rows,'Culm' if i<6 else 'Culm tip')
    surface('Bamboo | oblique cut',[rim(1),rim(.96),rim(.79),rim(.713)],'Pith',smooth=False)
    surface('Bamboo | inner wall',[rim(.713),row(end,-.0046),row(1.639,-.0049),row(1.601,-.0052)],'Lumen')
    tube('Bamboo | node wall',[ctr(1.596),ctr(1.604)],.015,'Septum',24)
    surface('Bamboo | heel cut',[row(heel,-.005),row(heel,.00093)],'Fibres',smooth=False)
    surface('Bamboo | heel wall',[row(-.599,-.005),row(heel,-.005)],'Lumen')
    tube('Bamboo | heel stop',[ctr(-.603),ctr(-.595)],.016,'Septum',24)
    for i,t in enumerate(nodes):
        def collar(h,r):
            return [pt(t+h+.0015*sin(2*a+1.67*i)+.0009*cos(a),a,r) for a in (tau*j/28 for j in range(28))]
        surface('Take | node', [collar(h,r) for h,r in ((-.007,.00067),(-.003,.0024),(-.001,.0029),(.002,.0018),(.004,.0026),(.008,.00055))],'Node')
        loop('Take | sheath scar',collar(.003,.00265),.00095,'Husk',6)
        loop('Take | nodal ridge',collar(-.002,.00288),.00065,'Rind',5)
        angle=1.18+i*pi+.2*sin(2*i)
        tube('Take | pruned bud',[pt(t+.003,angle,.0001),pt(t+.009,angle,.002),pt(t+.017,angle,.0005)],[.0028,.0033,.0014],'Husk',7)
    for j in range(18):
        a=tau*j/18+.16*sin(j*8)
        start=heel+.007+.062*(1+sin(j*4))
        stop=mid-span*cos(a)-.006
        points=[pt(t,a+.03*sin(t*9+j)+.013*cos(t*15),.000015) for t in (start+(stop-start)*i/96 for i in range(97))]
        tube('Bamboo | longitudinal grain',points,[.00028+.00013*cos(i*1.7+j) for i in range(len(points))],['Rind','Husk','Husk','Culm tip'][j%4],4)
    for j in range(23):
        a=tau*j/23+.03*cos(j)
        tube('Bamboo | cut fibre',[cut(a,s)+.00012*u for s in (.73,.84,.96)],[.00013,.00030,.00005],'Fibres',5)
    # Narrow hemp serving just above the grip arrests splitting.
    for k in range(9):
        t=.915+.00455*k
        ps=[pt(t+j/28*.00455,tau*j/28,.0023) for j in range(29)]
        tube('Take | hemp serving',ps,.00242,'cord' if k%3 else 'rush',7)
    tube('Take | tuck',[pt(t,-1.4+s,.004) for t,s in [(.918,0),(.936,.1),(.954,.1),(.964,.36)]],[.002,.0026,.0024,.0012],'cord',7)
