"""The black staff, five gilt fittings and the two spoke seats."""
from math import sin, cos, pi
from craft import Z, collection, lathe, torus, ray
from canopy import HUB_Z

BANDS = [(1.148,1.301), (1.402,1.518), (2.379,2.588), (3.224,3.338), (3.382,3.558)]


def radius(z):
    t = max(0,min(1,(z-.273)/3.283))
    return .039 - .0096*t*(1.24-.24*t)


def hardware(parent, far):
    col = collection('04 | 轆轤 · Hub and runner',parent)
    n = 20 if far else 88
    # Through tenon between the lower ball and upper rafter head.
    lathe(col,'心棒 | Inner spindle','ink',[(.018,3.629),(.0174,4.177)],12 if far else 40)
    lathe(col,'上轆轤 | Rafter head','ink',[(.018,4.08),(.028,4.091),(.041,4.104),
          (.047,4.116),(.085,4.129),(.091,4.143),(.091,4.173),(.073,4.183),
          (.059,4.194),(.05,4.211)],n)
    if far:
        lathe(col,'Crown band','gold',[(.044,4.115),(.093,4.137),(.093,4.149)],n)
    else:
        lathe(col,'Spindle | Upper ferrule','bronze',[(.017,4.054),(.022,4.056),
              (.0225,4.061),(.022,4.083),(.026,4.089),(.028,4.092),(.022,4.094)],64)
        for i, (r,z) in enumerate(((.0217,4.063),(.027,4.091),(.043,4.11),(.086,4.133))):
            torus(col,'Upper hub | Edge %d'%(i+1),'gold',r,z,.0024,.0028,n,10)
        lathe(col,'車 | Upper socket','bronze',[(.038,4.108),(.046,4.112),
              (.056,4.113),(.064,4.117),(.089,4.127),(.0945,4.134),(.094,4.142),(.088,4.146)],n)
        lathe(col,'金輪 | Rafter seat','gold',[(.086,4.134),(.093,4.134),(.098,4.139),
              (.099,4.143),(.098,4.146),(.092,4.15),(.087,4.15)],n,True)
        torus(col,'Rafter seat | Lip','edge',.0965,4.146,.0028,.0022,n,8)
        torus(col,'Rafter seat | Shadow','shade',.092,4.153,.002,.0026,n,8)
        lathe(col,'Upper hub | Paper block','bamboo',[(.079,4.157),(.093,4.165),
              (.092,4.172),(.088,4.185),(.075,4.196),(.049,4.212),(.04,4.215)],n)
    # Leave a simple black, round silhouette below the S-curves.
    radius_ball = .0638
    count = 9 if far else 32
    profile = []
    for i in range(count+1):
        a = -1.18+2.34*i/count
        profile.append((radius_ball*cos(a),HUB_Z+.061*sin(a)))
    lathe(col,'玉 | Lacquered ball','lacquer',profile,n)
    if far:
        lathe(col,'Runner | Flared lip','ink',[(.051,3.623),(.074,3.639),(.072,3.655),(.036,3.669)],n)
        return
    lathe(col,'台輪 | Lower boss','lacquer',[(.04,3.627),(.058,3.63),(.062,3.634),
          (.067,3.636),(.072,3.638),(.074,3.642),(.074,3.647),(.072,3.65),
          (.065,3.653),(.061,3.659),(.059,3.663),(.054,3.665),(.036,3.665)],n)
    lathe(col,'Runner | Neck','ink',[(.052,3.652),(.055,3.656),(.052,3.663),(.049,3.667),
             (.037,3.67),(.032,3.6735),(.026,3.686),(.018,3.69)],n)
    torus(col,'Boss | Dark lower lip','shade',.0615,3.634,.00195,.00175,n,10)
    torus(col,'Boss | Bright narrow binding','gold',.0718,3.638,.00142,.0015,n,10)
    torus(col,'Boss | Neck band','bronze',.047,3.666,.0028,.0024,n,8)
    torus(col,'Boss | Spindle edge','gold',.0241,3.686,.0018,.0019,n,8)
    torus(col,'Ball | Lacquer lip','ink',.0366,3.553,.0038,.0034,n,10)


def staff(parent, far):
    col = collection('05 | 柄 · Ebon shaft',parent)
    n = 16 if far else 72
    zz = [.076,.273,1.14,2.348,3.201,3.57]
    lathe(col,'柄 | Tapered black pole','ink',[(radius(z),z) for z in zz],n)
    for i,(lo,hi) in enumerate(BANDS):
        name = '金具 %d | Gilt sleeve'%(i+1)
        if far:
            lathe(col,name,'gold',[(radius(lo)+.0036,lo),(radius(hi)+.0036,hi)],n)
            continue
        # Rolled edges, two inlaid lines and a darker recess at each end.
        p = [(lo,-.00045),(lo+.0003,.0028),(lo+.0016,.0046),(lo+.0033,.0052),
             (lo+.006,.0052),(lo+.007,.0042),(lo+.009,.0036),(lo+.011,.0035),
             (lo+.012,.0039),(lo+.014,.004),(hi-.014,.004),(hi-.012,.0039),
             (hi-.011,.0035),(hi-.009,.0036),(hi-.007,.0042),(hi-.006,.0052),
             (hi-.0033,.0052),(hi-.0016,.0046),(hi-.0003,.0028),(hi,-.00045)]
        lathe(col,name,'gold',[(radius(z)+r,z) for z,r in p],n,True)
        for j,(z,s) in enumerate(((lo,1),(hi,-1))):
            key = 'Sleeve %d.%d | '%(i+1,j+1)
            at = z+s*.0098
            torus(col,key+'Recess','shade',radius(at)+.00345,at,.0006,.00118,n,8)
            at = z+s*.00425
            torus(col,key+'Lip','edge',radius(at)+.0051,at,.00067,.00118,n,8)
            for k,w in enumerate((.017, .02)):
                at = z+s*w
                torus(col,key+'Line '+str(k+1),'bronze',radius(at)+.0039,at,.00041,.00061,n,6)
        # Two small flush rivets in the lateral seam of the sleeve.
        for j, sign in enumerate((-1,1)):
            axis = ray(1.5*pi)
            at = (lo+hi)*.5+sign*((hi-lo)*.5-.031)
            lathe(col,name+' | Pin '+str(j+1),'edge',[(.0037,-.0007),(.0039,.0001),
                  (.0036,.00075),(.0023,.0014),(.001,.00161)],16,center=axis*(radius(at)+.004)+Z*at,axis=axis)


def build(parent, far):
    hardware(parent,far)
    staff(parent,far)
