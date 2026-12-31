"""Tailor the settled hakama to the individual stances in final figure space.

Dimensions below are in millimetres. X is signed and Y is negative at the
front. The measured top edge of each gaiter supplies the seat of its hem.
"""
from math import tau
import numpy as np
import bpy

# z, x and y of section centre, horizontal and fore/aft half widths. The
# cloth changes direction over the whole thigh, before it reaches the knee.
CUTS = {
    'yari L': [
        (480, 199,-307, 39, 40), (496, 200,-310, 47, 47),
        (506, 199,-312, 63, 62), (520, 198,-310, 92, 83),
        (546, 193,-297,124,113), (582,181,-265,134,134),
        (621, 165,-215,137,142), (661,150,-178,134,138),
        (709, 135,-135,122,123), (769,115, -91,109,116),
        (822, 102, -59, 98,103), (878, 88, -40, 82, 92), (934,78,-34,69,79)],
    'yari R': [
        (428,-262,114,39,34), (444,-264,103,46,41),
        (456,-264, 95,65,56), (472,-258, 89,96,80),
        (499,-247, 82,125,105), (536,-230,73,140,123),
        (578,-208, 61,141,128), (624,-184,52,134,121),
        (675,-157, 43,120,106), (729,-134,37,111,100),
        (782,-113, 33,101,94), (838,-95,30,90,89),
        (891, -81, 25, 77,81), (934,-75,22,69,75)],
    'yumi L': [
        (432,249,-23,30,31), (449,245,-25,36,38), (461,242,-27,53,54),
        (475,237,-28,85,80), (500,229,-27,116,103), (539,216,-25,137,121),
        (584,196,-22,144,131), (623,177,-19,141,134), (664,155,-16,126,127),
        (706,141,-14,115,121), (762,123,-11,105,113), (824,104,-8,90,100),
        (889,85,-6,80,89), (951,73,-4,68,80)],
    'yumi R': [
        (435,-236, -2,30,31), (452,-232, -5,36,38), (464,-229, -7,53,54),
        (478,-224,-8,84,80), (505,-214,-8,116,104), (545,-201,-6,136,123),
        (583,-184,-5,143,132), (628,-166,-4,138,134), (671,-148,-2,126,126),
        (714,-134,-1,114,120), (765,-119,0,104,111), (825,-101,1,91,98),
        (890, -83, 2,78,88), (951,-73,4,68,80)],
}


def section(controls, z):
    """Piecewise cubic with one derivative on both sides of each station."""
    data = np.asarray(controls, float)
    h = np.diff(data[:, 0])[:, None]
    slope = np.diff(data[:, 1:], axis=0) / h
    mid = (h[1:] * slope[:-1] + h[:-1] * slope[1:]) / (h[1:] + h[:-1])
    deriv = np.vstack((slope[0], mid, slope[-1]))
    j = np.clip(np.searchsorted(data[:, 0], z) - 1, 0, len(h)-1)
    u = (z[:, None] - data[j, :1]) / h[j]
    return (data[j, 1:] * (1-u)**2*(1+2*u) + data[j+1, 1:] * u*u*(3-2*u)
            + h[j]*u*(1-u)*((1-u)*deriv[j]-u*deriv[j+1])).T[:, :, None]


def ease(x):
    t = np.clip(x, 0., 1.)
    return t*t*(3.-2.*t)


def bell(t):
    return np.exp(-t*t)


def angle(t):
    return np.arctan2(np.sin(t),np.cos(t))


def folds(a, dz, side, spear, drape):
    """Tension on the leading plane, falling pleats on the flanks, slack at the back."""
    lead = spear and side == 1
    # Angle along the bent knee. No rotation is applied to the vertex rings.
    q = side*a - (0.18 if lead else 0.85 if spear else 0.35)
    pull = 1. if lead else .84 if spear else .62
    shift = (.09*side + .08*spear) * bell((dz-136)/142)
    t = ease((dz-8)/203)
    r = np.zeros_like(q+dz)
    # Angle, convergence, centre height, reach, width, signed depth at the trough.
    # Vary the termination point of each pleat so the ridges break independently.
    for a0,bias,at,reach,w,d in [
        (-2.87,-.23,124,120,.175,8.5),(-2.21,.32,157,108,.164,10.3),
        (-1.76,.15,61,67,.095,6.1),(-1.12,-.11,134,118,.122,8.8),
        (-.68,.32,174,110,.158,7.2),(-.14,.22,54,58,.127,4.3),
        (.41,-.38,149,132,.148,7.3),(.95,.13,114,87,.117,9.9),
        (1.48,.34,156,120,.15,8.6),(1.89,-.24,79,77,.13,7.2),
        (2.54,-.27,144,123,.165,10.2)]:
        arc = a0 + bias*(t-.51) + shift + side*.04*np.sin(a0*4+1.8*t)
        u = angle(q-arc) / (w*(.85+.36*t))
        strength = d*bell((dz-at-13*side*np.cos(3*a0))/reach)
        r += strength*(.46*bell((u-1.57)/1.52)+.25*bell((u+1.71)/1.24)-bell(u))
    # Two shallow fan pleats emerge from each side of the tied opening.
    r *= 1.21
    for phase, drift, strength, reach in [(-.88,.27,6.7,119), (-.32,-.22,9.4,156),
                                          (.31,.07,7.2,122), (.77,-.24,8.1,139),
                                          (1.61,-.16,8.4,134), (2.56,-.35,8.3,133),
                                          (-2.52,.18,9.2,121), (-1.62,.35,7.5,138)]:
        bend = .19*np.sin(phase+side*.7)*bell((dz-14)/65)
        u = angle(a*side-phase-drift*t-bend-.18*side-.17*spear)/(.073+.053*t)
        r += strength*bell((dz-76-29*np.cos(phase*3+side))/reach)*(
            .56*bell((u-1.88)/1.61)-bell(u))
    # A few soft bias folds run down into the cinched opening. The compression
    # sits at different heights on each side of the knee, never in a full ring.
    for az,at,lean,span,amp in [(.86,48,38,.83,6.8),(-1.27,52,-48,.74,5.7),
                               (2.58,73,-34,.88,7.4),(-2.30,102,55,.68,6.2)]:
        along = angle(q-az-.075*side)
        h = dz-at-lean*along-15*along**2-5*side*np.sin(az)
        r += amp*pull*bell(along/span)*(.7*bell((h+18)/17)-bell(h/10.5))
    # Borrow only the broad displacements of the baked cloth. Narrow pinches in
    # the old simulation must not print through the new, relaxed silhouette.
    r += drape * .43 * ease((dz-27)/95)
    gather = (3.20*np.sin(10*q+.5*side+3*t)+2.05*np.sin(15*q+1.4-3*t)
              +1.2*np.sin(19*q+side)) * bell((dz-14)/41)
    weight = ease((dz+18)/39) * (1-ease((dz-152)/135))
    press = ease((dz+4)/36)*(1-ease((dz-96)/110))
    relief = np.zeros_like(r)
    for at,az,slope,length,amplitude in [(32,.5,31,1.1,4.8), (56,-.53,-47,.83,4.7),
                       (104,-1.38,-40,.63,3.9),(96,1.37,56,.74,5.4),
                       (42,-2.45,-39,.82,5.0), (111,2.5,-71,.78,5.1)]:
        da = angle(side*a-az-.24*side)
        delta = dz-at-slope*da-20*da**2+8*np.sin(2*az+side)
        relief += amplitude*bell(da/length)*(.72*bell((delta+14)/15)-bell(delta/8.7))
    # Keep the bias lines low near the knee, especially on the extended leg.
    panel = (r + 1.24*gather)*weight + .88*press*relief
    panel[1:-1] = .18*(panel[:-2] + panel[2:]) + .64*panel[1:-1]
    return panel


def fit_leg(key, old, cuff):
    rows = CUTS[key]
    spear = key.startswith('yari')
    side = 1 if key.endswith('L') else -1
    centre = cuff.mean(axis=0)
    # Fit the tilted opening in the figure's own space. The trailing spear
    # leg has a pronounced slope, while the archer's openings are level.
    slope = np.linalg.lstsq((cuff-centre)[:, :2], (cuff-centre)[:, 2],rcond=None)[0]
    z = np.linspace(rows[0][0], rows[-1][0], len(old))
    cx,cy,rx,ry = section(rows,z)
    dz = z[:,None]-centre[2]
    a = np.arange(old.shape[1])[None,:] * (tau / old.shape[1])
    sx,sy = np.sin(a),-np.cos(a)
    free = old[:,:,0]*sx+old[:,:,1]*sy
    # Leave the body centre, elliptical cut and gross limb movement to the
    # profile. Only carry over low-frequency fabric movement of the old bake.
    coeff = np.fft.rfft(free,axis=1)
    coeff[:,:3]=0
    coeff[:,10:]=0
    free = np.fft.irfft(coeff,n=old.shape[1],axis=1)
    for _ in range(5):
        free[1:-1] = .25*(free[:-2]+2*free[1:-1]+free[2:])
    radius = folds(a,dz,side,spear,free)
    radius -= (4.5 if spear else 8.5)*bell((dz-95)/74)*ease((dz+7)/50)
    # Ease the outer panels in under the lower skirt plates. Spread the load
    # over the adjoining rows rather than flattening to an elliptical stop.
    if key == 'yari L':
        radius -= 25*bell(angle(a-1.10)/.60)*bell((z[:,None]-668)/58)
    elif key == 'yari R':
        radius -= 33*bell(angle(a+2.34)/1.01)*bell((z[:,None]-654)/72)
        radius -= 4*bell(angle(a+2.85)/.61)*bell((z[:,None]-516)/32)
    elif key == 'yumi L':
        radius -= 7*bell(angle(a-.90)/.55)*bell((z[:,None]-685)/41)
    tilt = (slope[0]*sx+slope[1]*sy)*(.5*(rx+ry))
    tilt *= (1-ease((dz+8)/166))*np.minimum(1.,60/(.5*(rx+ry)))
    bias = side*a - (.2 if spear and side>0 else .7 if spear else .33)
    # The return edge dips slightly on the flanks, with a longer hanging fold
    # behind the knee. Keep the lines of the weave straight above the gather.
    sag = (-8.5*np.sin(bias)**2 + 3.3*np.cos(3*bias+.65*side) + 2*np.sin(5*bias))
    sag = sag*bell((dz-38)/64)*ease((dz+15)/37)
    if not spear:
        sag += 6.2*bell((dz+1)/29)
    x,y = cx+(rx+radius)*sx,cy+(ry+radius)*sy
    return np.stack((x,y,z[:,None]+tilt+sag),axis=-1)


def tailor(pose):
    for tag in ('L','R'):
        obj = bpy.data.objects[tag+' | gathered work trousers']
        seam = bpy.data.objects[tag+' | trouser seam']
        gaiter = bpy.data.objects[tag+' | kyahan']
        ring = 24 if pose=='yari' else 32
        cuff = np.array([v.co[:] for v in gaiter.data.vertices][-ring:])*1000.
        old = np.array([v.co[:] for v in obj.data.vertices]).reshape(-1,96,3)*1000.
        pts = fit_leg(pose+' '+tag,old,cuff) * .001
        obj.data.vertices.foreach_set('co',pts.astype('f').ravel())
        obj.data.update()
        obj['cut'] = 'Soft thigh, gathered at fitted gaiter'
        # Run the stitch along the smoothed surface of the outside fold.
        j = 25 if tag=='L' else 71
        core = (4*pts[:,j]+pts[:,j-1]+pts[:,j+1])/6
        core[1:-1] = (core[:-2]+4*core[1:-1]+core[2:])/6
        tangent = np.gradient(core,axis=0)
        normals = np.cross(pts[:,j+1]-pts[:,j-1],tangent)
        normals /= np.linalg.norm(normals,axis=1)[:,None]
        path = core + .00019*normals
        tangent /= np.linalg.norm(tangent,axis=1)[:,None]
        across = np.cross(tangent,normals)
        a = np.arange(5)[None,:,None]*(tau/5.)
        stitch = path[:,None]+.00058*(normals[:,None]*np.cos(a)+across[:,None]*np.sin(a))
        assert len(seam.data.vertices)==(len(pts)-8)*5
        seam.data.vertices.foreach_set('co',stitch[4:-4].astype('f').ravel())
        seam.data.update()
