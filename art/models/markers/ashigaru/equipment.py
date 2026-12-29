from kit import *

def jingasa():
    # The lifted lip clears the brow. The inside carries a leather suspension ring.
    def hat(r,t,z):
        return V((r*.9*sin(t),-r*.914*cos(t),z+.068*r*cos(t)-.01*r*sin(t)))
    def brim(r,z):return [hat(r,tau*i/96,z) for i in range(96)]
    profile=[(.008,.287),(.052,.271),(.12,.226),(.206,.178),(.248,.158),(.25,.156),(.249,.152),(.245,.151),(.196,.173),(.11,.221),(.034,.266),(.008,.275)]
    surface('Jingasa | lacquer shell',[brim(r,z) for r,z in reversed(profile)],'lacquer',caps=True)
    loop('Jingasa | rolled iron lip',brim(.249,.1545),.0039,'edge',8)
    loop('Jingasa | fine line',brim(.238,.1634),.0013,'iron',6)
    loop('Jingasa | inner hem',brim(.218,.162),.003,'leather',7)
    for i in range(12):
        a=tau*i/12
        tube('Jingasa | plate seam',[hat(r,a,z) for r,z in profile[:5]],.0017,'mail',6)
        ell('Jingasa | small stud',hat(.225,a,.169),(.004,)*3,'iron',9,6)
    for z,h,r,mat in [(.277,.008,.039,'mail'),(.285,.006,.023,'iron'),(.29,.008,.016,'lacquer')]:
        tube('Jingasa | crown',[(0,0,z),(0,0,z+h)],[r,r*.83],mat,32)
    ell('Jingasa | cap',(0,0,.297),(.013,.013,.006),'iron')
    loop('Headband',[V((.095*sin(i*tau/40),-.114*cos(i*tau/40),.182)) for i in range(40)],.010,'clothDark',10)
    for s in [-1,1]:
        pts=[(.122*s,-.049,.214),(.101*s,-.044,.153),(.087*s,-.046,.097),(.080*s,-.048,.064),(.058*s,-.055,.027),(.03*s,-.059,.005),(0,-.061,-.006)]
        tube('Shinobi-no-o | chin strap',spline(pts,4),.0058,'linen',9)
        tube('Shinobi-no-o | rear cord',spline([(.129*s,.058,.196),(.103*s,.046,.115),(.099*s,.018,.061),(.073*s,-.012,.039),(.028*s,-.054,.005)]),.005,'cord',8)
    ell('Jingasa | knot',(0,-.065,0),(.017,.01,.01),'cord',14,8)

def plinth():
    def turn(label,rz,mat):
        surface(label,[[(r*cos(j*tau/128),r*sin(j*tau/128),z) for j in range(128)] for r,z in rz],mat,caps=(mat=='plinth'))
    turn('Plinth | ink',[(.50,0),(.515,.003),(.521,.009),(.523,.013),(.523,.042),(.519,.049),(.514,.053),(.509,.055),(.487,.055)],'plinth')
    turn('Plinth | old silver',[(.522,.012),(.525,.014),(.525,.02),(.522,.022)],'pewter')
    turn('Plinth | top fillet',[(.521,.043),(.524,.044),(.524,.048),(.521,.051),(.514,.0543),(.506,.0554),(.503,.0554),(.502,.0545)],'pewter')
    loop('Plinth | hairline',[(.523*cos(j*tau/128),.523*sin(j*tau/128),.026) for j in range(128)],.0008,'edge')

def pole(z):return V((.087+.031*(z-.94),.137+.147*(z-.94),z))

def socket():
    tube('Uke-zutsu | socket',[pole(.887),pole(1.295)],[.025,.021],'lacquer',16)
    for z in (.90,1.04,1.218,1.284):
        tube('Uke-zutsu | ferrule',[pole(z-.006),pole(z+.006)],.027,'iron',16)
        tube('Uke-zutsu | back mount',[pole(z),(.05,.016,z)],[.017,.023],'leather',12)
    for x in (-.1,.165):
        tube('Gattachi | support',[pole(1.24),(x,.032,1.228)],.013,'mail')

def banner():
    tube('Sashimono | mast',[pole(.912),pole(2.252)],[.0135,.0095],'wood',16)
    h=V((-.736,.677,0)); n=V((-.677,-.736,0))
    tube('Sashimono | yard',[pole(2.221)-.032*h,pole(2.221)+.381*h],.0085,'wood',14)
    for z in (1.313,1.336,2.20,2.239):tube('Sashimono | binding',[pole(z),pole(z+.011)],.014,'wrap',12)
    ell('Sashimono | finial',pole(2.255),(.014,.014,.016),'iron',14,8)
    def cloth(u,t):
        z=2.196-t*.867
        wave=.023*sin(7.5*u+4*t+.6)+.016*cos(13*u-8*t)+.008*sin(20*u+3*t)
        z-=t*(.032*sin(2.8*u)+.011*sin(7*u))+.01*u*sin(6*t)
        return pole(z)+h*(.023+.329*u+.018*sin(4*t)*u)+n*(u**.74*(.26+.74*sin(.5*pi*t))*wave+.034*t*u)
    band('Sashimono | white field',[[cloth(i/28,j/46) for i in range(29)] for j in range(47)],'white',.002,0)
    for i in (0,1):
        tube('Sashimono | hem',[cloth(i,j/46) for j in range(47)],.0026,'hem',6)
        tube('Sashimono | hem',[cloth(j/28,i) for j in range(29)],.0023,'hem',6)
    for j in range(7):
        t=j/6; q=cloth(0,t); a=pole(q.z)
        band('Sashimono | hoist loops',[[q+V((0,0,k)),a+V((0,0,k))+.014*n,a+V((0,0,k))-.016*h,a+V((0,0,k))-.014*n,q+V((0,0,k))] for k in [-.012,.012]],'white',.002,0)
    for j in range(6):
        u=.03+.94*j/5; q=cloth(u,0); a=pole(2.221)+h*(.023+.329*u)
        band('Sashimono | top loops',[[q+h*k,a+h*k+.011*n,a+h*k+V((0,0,.013)),a+h*k-.011*n,q+h*k] for k in [-.017,.017]],'white',.002,0)
