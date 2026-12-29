"""Chestnut su-yari and a short, sheathed uchigatana."""
from kit import *

def yari():
    from pose import A as a,D as d,RADIUS
    u,v=basis(d,(.2,0,1))
    def p(t):return a+d*t
    def cylinder(label,t1,t2,r,material,n=24):return tube(label,[p(t1),p(t2)],r,material,n)
    cylinder('Kashi | chestnut',-1.021,2.285,RADIUS,'wood',64)
    for j in range(9):
        pts=[]
        for k in range(70):
            t=k/69; w=tau*j/9+.019*sin(16*t+j)+.08*t
            length=-.97+3.08*t
            # A shallow burnished strip at each grip. The relief dies away
            # under the palm, leaving the actual hardwood surface tangent.
            worn=max(exp(-((length-center)/.126)**4) for center in (.042,.659))
            pts.append(p(length)+(.01808-.00028*worn)*(u*cos(w)+v*sin(w)))
        tube('Grain',pts,.00053,'grain',4)
    for t1,t2 in [(-1.013,-.92),(2.024,2.228)]:
        cylinder('Maki | binding',t1,t2,.0208,'wrap')
        for j in range(int((t2-t1)/.005)):
            t=t1+.005*j
            cylinder('Maki | winding',t,t+.0041,.02145,'black' if j%6 else 'mail',16)
        for t in [t1,t2]:cylinder('Maki | ring',t-.004,t+.004,.022,'iron')
    tube('Ishizuki | butt',[p(t) for t in [-1.06,-1.051,-1.035,-1.013]],[.012,.019,.022,.021],'iron',24)
    cylinder('Ferrule',2.226,2.271,[.021,.017],'iron')
    cylinder('Ferrule | band',2.266,2.277,.022,'steel')
    cylinder('Kubi',2.277,2.308,.012,'steel')
    # Central ridge, bevels and cutting edges are separate planes.
    prof=[(2.30,.013,.009),(2.324,.032,.012),(2.357,.034,.012),(2.478,.025,.009),(2.531,.014,.006),(2.57,.00012,.00008)]
    edges=[(1,0),(.72,.41),(0,1),(-.72,.41),(-1,0),(-.72,-.41),(0,-1),(.72,-.41)]
    for j,mat in enumerate(('blade','steel','iron','blade','blade','iron','steel','blade')):
        surface('Ho | forged bevel',[[p(t)+u*x*w+v*y*h for x,y in (edges[j],edges[(j+1)%8])] for t,w,h in prof],mat,False,smooth=False)
    for s in (-1,1):
        tube('Shinogi',[p(t)+v*h*s for t,w,h in prof],[.0013]*5+[.00004],'blade',6)

def sword():
    a=V((.195,-.082,.905)); d=V((.41,.85,-.33)).normalized(); u,v=basis(d)
    def pt(t):return a+d*t-u*.028*sin(3.7*t)+v*.046*t*t
    def profile(label,keys,mat,n=24):
        rows=[[pt(t)+cos(b*tau/n)*u*h+sin(b*tau/n)*v*w for b in range(n)] for t,h,w in keys]
        return surface(label,rows,mat,caps=True,bevel=.001)
    profile('Saya | black lacquer',[(-.066,.026,.018),(.087,.026,.017),(.236,.025,.016),(.368,.024,.016),(.512,.022,.015),(.642,.019,.014),(.68,.018,.013)],'lacquer')
    for t in [-.065,.645]:
        m=.026 if t<0 else .020
        profile('Saya | furniture',[(t,m+.002,.019),(t+.008,m+.002,.019),(t+.012,m,.018),(t+.029,m,.017)],'mail')
    profile('Kojiri',[(.671,.020,.016),(.68,.019,.015),(.685,.015,.012)],'iron')
    profile('Tsuba | dark iron',[(-.083,.049,.043),(-.075,.05,.044)],'mail',32)
    loop('Tsuba | rim',[pt(-.079)+u*.049*cos(i*tau/32)+v*.043*sin(i*tau/32) for i in range(32)],.0038,'iron')
    profile('Habaki',[(-.094,.025,.019),(-.06,.026,.019)],'iron')
    profile('Tsuka | rayskin',[(-.309,.020,.013),(-.20,.019,.013),(-.087,.021,.014)],'black')
    for s in (-1,1):
        for i in range(9):
            def wrap(j,k):
                b=j*tau/20; t=-.1-.023*i+s*.010*sin(b)+k*.0057
                return pt(t)+(.021+.001*s)*u*cos(b)+(.0149+.0008*s)*v*sin(b)
            band('Tsuka-ito | woven hemp',[[wrap(j,k) for j in range(20)] for k in (-1,1)],'linen' if s==1 else 'cord',.002,.00065,True)
    profile('Kashira | cap',[(-.321,.018,.011),(-.316,.023,.016),(-.301,.023,.016)],'mail')
    for i in range(4):
        t=.027+i*.011
        loop('Sageo | knot',[pt(t)+u*.029*cos(j*tau/16)+v*.02*sin(j*tau/16) for j in range(16)],.0055,'leather')
    for i in (-1,1):
        tube('Sageo | ties',spline([pt(.061),pt(.038)+v*.024, (.163,-.101,.89),(.137,-.155,.886),(.168+.035*i,-.18,.855),(.192+.045*i,-.192,.76)]),.0053,'cord')
