"""Single foot standard. The crosspiece and tabs use the proportions of a chichitsuki-hata."""
from workshop import *

TOP=4.253
WIDTH=1.12
HEIGHT=2.30
ANGLE=radians(39)
H=V((cos(ANGLE),sin(ANGLE),0)); N=H.cross(UP)
HEAD=TOP+.045
SHAFT=.0185


def base():
    # The same turned profile as the Takeda marker, fitted to a single stride.
    start=len(objects)
    turned('Plinth | stepped lacquer',[(1.057,0),(1.080,.004),(1.095,.016),(1.099,.028),(1.099,.092),(1.093,.102),(1.080,.113),(1.062,.115)],'Lacquered rim',144)
    turned('Plinth | slate deck',[(1.057,.110),(1.064,.113),(1.061,.116),(1.046,.117)],'Slate',144)
    for label,mat,rings in [('foot moulding','Base silver',[(1.091,.021),(1.102,.026),(1.106,.032),(1.106,.039),(1.101,.045),(1.097,.047)]),
         ('turned lip','Base silver',[(1.097,.082),(1.105,.088),(1.105,.095),(1.101,.103),(1.087,.113),(1.067,.117),(1.057,.117)]),
         ('recess','Pewter',[(1.099,.054),(1.100,.055),(1.100,.061),(1.099,.062)]),
         ('silver line','Base silver',[(1.031,.1168),(1.034,.11719),(1.038,.11719),(1.040,.1168)]),
         ('hairline','Old brass',[(1.013,.1169),(1.014,.1172),(1.017,.1172),(1.018,.1169)])]:
        turned('Plinth | '+label,rings,mat,144,False)
    p=V((0,-1.099,.062));d=FRONT
    tube('Plinth | badge mount',[p+d*r for r in (-.011,.003,.009,.011,.012)],[.046,.058,.058,.056,.052],'Raven',64)
    for r,w,mat in [(.056,.0023,'Old brass'),(.051,.001,'Brass')]:
        closed_thread('Plinth | badge beading',[p+d*.011+V((r*cos(tau*j/64),0,r*sin(tau*j/64))) for j in range(64)],w,mat)
    crest('Plinth',lambda x,y:p+d*.0128+.047*(RIGHT*x+UP*y),'Electrum')
    for ob in objects[start:]:ob.data.transform(Matrix.Scale(DECK/.117,4))


def mast(z):
    return V((-.173-.104*(z-1.22),-.386+.164*(z-1.22),z))


def yard(u):
    return mast(TOP)+H*(.045+u*WIDTH)+UP*(.009*sin(pi*u)-.034*u)


def panel_grid():
    # Integrated tangent angle produces folds that consume cloth instead of stretching the print.
    nu,nv=72,142
    rows=[]
    for j in range(nv+1):
        t=(1-j/nv); row=[];a=.043;b=0
        for i in range(nu+1):
            u=i/nu; w=u-.5/nu
            if i:
                amp=.21+1.06*sin(t*pi*.65)**.68
                wave=(.566*sin(11.72*w+4.72*t-.95)+.249*sin(22.7*w-7.41*t+.37)+.102*cos(31.9*w+9.3*t)+.22*sin(6.8*w+14.3*t))
                wave+=.087*sin(46*w-7*t)*exp(-5.1*t)
                angle=(.31+.92*w**.58)*amp*wave+(.51*sin(5.75*t+.5)-.016)*w*t-.25*t**2
                a+=WIDTH/nu*cos(angle); b+=WIDTH/nu*sin(angle)
            z=TOP-.052-t*HEIGHT/sqrt(1+.164**2+.104**2)-.034*u+.009*sin(pi*u)
            z+=u*(.018*sin(5.52*t)*sin(pi*t)+.062*t**1.37*cos(9.2*u-5.5*t)+.138*t**5*u**2.54)
            z+=.0055*sin(pi*u)*sin(5.5*t+21*u)*t**.59
            row.append(mast(z)+H*a+N*(b+.003*sin(t*35)*u**3))
        rows.append(row)
    return rows


def headwork():
    def part(title,spec,mat,n=24):
        ob=tube('Mast | '+title,[mast(z) for z,r in spec],[r for z,r in spec],mat,n)
        for f in ob.data.polygons[-2:]:f.use_smooth=False
        return ob
    part('bamboo',[(.646,.0198),(.711,.019),(.863,.0182),(1.54,.0181),(1.84,.0164),(2.74,.0143),(3.45,.0129),(HEAD+.021,.0112)],'Mast',28)
    part('shoe',[(.624,.015),(.629,.0214),(.636,.022),(.682,.0217),(.699,.0191)],'Raised iron')
    part('grip sleeve',[(.823,.018),(.84,SHAFT),(1.56,SHAFT),(1.578,.018)],'leather')
    for z in (.646,.684,.833,.849,1.54,1.563,1.707,TOP-.063):
        r=.0225 if z<.71 else .0196 if z<1.70 else .0179 if z<1.9 else .0147
        part('thin brass binding',[(z-.004,r-.001),(z-.002,r),(z+.002,r),(z+.004,r-.001)],'Old brass')
    for i in range(9):
        z=1.755+.268*i+.008*sin(i*3.6);r=.0168-.00063*i
        part('bamboo joint',[(z-.009,r*.93),(z-.004,r*1.077),(z+.001,r*1.09),(z+.006,r),(z+.011,r*.95)],'Stem joint',18)
        part('joint shadow',[(z-.008,r),(z-.006,r*1.05),(z-.004,r*.96)],'leather',18)
    tube('Yard | spring bamboo',[yard(u) for u in (-.099,-.076,.04,.37,.71,.93,1.028,1.055)], [.009,.012,.0118,.0107,.0097,.009,.0087,.007],'Mast',22)
    for u in (-.09,.29,.66,1.04):
        r=.012-.00265*u
        tube('Yard | fitted cuff',[yard(u+x) for x in (-.014,-.011,.008,.011)], [r*.955,r*1.12,r*1.13,r*.99],'Old brass' if u<0 or u>1 else 'Stem joint',20)
    for u,r in ((-.101,.0118),(1.054,.0098)):
        d=1 if u>0 else -1
        tube('Yard | end knob',[yard(u+x*d) for x in (-.007,-.002,.004,.008,.01)], [r*.95,r*1.27,r*1.27,r*.74,r*.18],'Brass',20)
    # Square lashing around the elbow and a cinch around its throat.
    for s in (-1,1):
        ps=[]
        for j in range(96):
            a=tau*j/19;t=j/95
            ps.append(mast(TOP)+((H*s+UP).normalized()*(.036*cos(a)) + N*(.015*sin(a)) + (H*s-UP).normalized()*(t-.5)*.023))
        tube('Yard | square lashing',ps,.0027,'Rope',7)
    for z in [TOP-.032,TOP+.029]:
        tube('Yard | throat binding',[mast(z-.009+.017*j/90)+.013*(H*cos(tau*j/18)+N*sin(tau*j/18)) for j in range(91)],.0022,'Fibre',7)
    part('iron head ferrule',[(HEAD-.034,.013),(HEAD-.025,.016),(HEAD+.017,.016),(HEAD+.027,.012),(HEAD+.029,.004)],'Raised iron')
    part('brass head ring',[(HEAD+.008,.015),(HEAD+.012,.0175),(HEAD+.016,.0175),(HEAD+.018,.015)],'Old brass')


def build_panel():
    headwork()
    rows=panel_grid();nu=len(rows[0])-1;nv=len(rows)-1
    ob=surface('Flag | 毘 • sumi brushed on white hemp',rows,'Sumi on hemp',close=False)
    me=ob.data;uv=me.uv_layers.new(name='Hemp')
    for loop in me.loops:
        j,i=divmod(loop.vertex_index,nu+1)
        uv.data[loop.index].uv=(i/nu,j/nv)
    ob['motif']='毘';ob['reference cm']=[112,230,97,132];ob['source']='National Museum of Japanese History, 10647084'
    out=[row[0] for row in rows];fly=[row[-1] for row in rows]
    for name,path in zip(('hoist','fly','foot','yard'),(out,fly,rows[0],rows[-1])):
        tube('Flag | rolled '+name,path,.00265,'Flag lip',7)
    def tab(name,a,b,x,y,r,w):
        # The two ends go back into the actual fold, leaving an open loop for the pole.
        p=V(a);q=V(b);t=(q-p).normalized()
        v=x.normalized(); norm=y.normalized()
        def line(s):
            return [p-t*.018+norm*(s*.0028)+v*w*1.04,p+v*w+norm*(s*.0034),p.lerp(q,.57)+norm*r*.78*s+v*w*.97,q+norm*r*s+v*w]
        A=line(1);B=list(reversed(line(-1)))
        def section(k):
            path=A+[q+r*(t*sin(pi*i/8)+norm*cos(pi*i/8))+v*w for i in range(1,8)]+B
            return [point+v*(k-1)*w for point in path]
        l,c,h=section(-1),section(0),section(1)
        band('Tape | '+name,list(zip(l,c,h)),'Flag tape',.0024,.00058)
        for ps in (l,h):tube('Tape | selvedge',ps,.00094,'Linen stitch',5)
        for i in (0,-1):tube('Tape | saddle stitch',[l[i],c[i],h[i]],.0012,'Heirloom',5)
    for i in range(12):
        j=round((.018+.963*i/11)*nv); p=out[j]
        tab('hoist %02d'%(i+1),p,mast(p.z),UP,N,.0207-.0058*i/11,.023+.0013*sin(2*i))
    for i in range(5):
        j=round((.031+.938*i/4)*nu);p=rows[-1][j]
        tab('yard %02d'%(i+1),p,yard(j/nu),H,N,.0143-.0008*i,.026)
    return ob


def grips():
    axis=(mast(1.5)-mast(1.)).normalized()
    inv=PLACE.inverted()
    return {s:(inv@mast(z),(inv.to_3x3()@axis).normalized()) for s,z in ((1,1.096),(-1,1.461))}

