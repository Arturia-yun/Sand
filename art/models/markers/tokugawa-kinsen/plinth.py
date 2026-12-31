"""Turned chess base for the unstaffed Tokugawa marker. Distances in metres."""
import json
from math import cos, sin, tau
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon

O = V((0,0,0))
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
from shots import DECK
SCALE = DECK / .117


def palette(newmat):
    newmat('Plinth lacquer','15191e',.285,.23,.29,(176,.00021,.14,(1,1,.58)))
    slate = newmat('Honed slate','393f43',.72,.08,.03,(268,.00081,.40,(1,1,1)))
    inlay = newmat('Inlaid aoi','826a43',.447,.625,.09,(369,.00046,.29,(1,1,1)))
    # Vary the polish across the stone and the inlaid leaves at two scales.
    for (m,bs),floor,span in [(slate,.586,.25),(inlay,.31,.27)]:
        nt=m.node_tree
        source=next(n for n in nt.nodes if n.type=='TEX_NOISE')
        rough=nt.nodes.new('ShaderNodeMath');rough.operation='MULTIPLY_ADD';rough.location=(-346,210)
        rough.inputs[1].default_value=span;rough.inputs[2].default_value=floor
        nt.links.new(source.outputs['Fac'],rough.inputs[0]);nt.links.new(rough.outputs[0],bs.inputs['Roughness'])
        strata=nt.nodes.new('ShaderNodeTexNoise');strata.location=(-637,411)
        strata.inputs['Scale'].default_value=13.3;strata.inputs['Detail'].default_value=6.0
        nt.links.new(source.inputs['Vector'].links[0].from_socket,strata.inputs['Vector'])
        stain=nt.nodes.new('ShaderNodeMixRGB');stain.location=(-354,455);stain.blend_type='MULTIPLY'
        stain.inputs[0].default_value=.69
        stain.inputs[1].default_value=tuple(x*1.86 for x in m.diffuse_color[:3])+(1,)
        nt.links.new(strata.outputs['Fac'],stain.inputs[2]);nt.links.new(stain.outputs[0],bs.inputs['Base Color'])
    newmat('Brushed gunmetal','46474a',.36,.61,.085,(359,.00027,.19,(1,1,1)))
    newmat('Antique gilt','b08040',.365,.78,.1,(388,.00021,.21,(1,1,1)))
    newmat('Satin gold','deaf65',.298,.76,.12,(431,.00017,.16,(1,1,1)))
    newmat('Gold crest','f0c474',.32,.71,.16,(517,.00016,.18,(1,1,1)))


def build(far, textures, lathe, grid, obj):
    large = 56 if far else 192
    small = 24 if far else 80
    leaves = json.loads((textures / 'aoi.json').read_text(encoding='utf-8'))['map' if far else 'full']

    def ring(name, center, axis, profile, mat, segments):
        # The closed section of an annulus has no disks obscuring its centre.
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        dirs = [cos(tau*j/segments)*u + sin(tau*j/segments)*v for j in range(segments)]
        rows = [[center + axis*h + r*d for d in dirs] for h,r in profile]
        return grid(name, rows, mat, wrap=True, caps=False)

    def aoi(name, center, up, r, rise, mat, segments):
        normal = X.cross(up)
        vertices, faces = [], []
        for j in range(3):
            a = tau*j/3
            for direction in (1,-1):
                for contour in leaves:
                    pts = [V((direction*x,y,0)) for x,y in contour[::direction]]
                    tris = tessellate_polygon([pts])
                    assert len(tris) == len(pts)-2
                    offset, k = len(vertices), len(pts)
                    for p in pts:
                        q = (p.x*cos(a)-p.y*sin(a))*X + (p.x*sin(a)+p.y*cos(a))*up
                        vertices.append(center + q*r + normal*rise)
                    # Give the inlay its own faces so the export needs no decal
                    # layer, alpha blending, or extra texture at tabletop scale.
                    for ia,ib,ic in tris:
                        if (pts[ib]-pts[ia]).cross(pts[ic]-pts[ia]).z < 0:
                            ib,ic = ic,ib
                        faces.append((offset+ia,offset+ib,offset+ic))
                    if far:continue
                    vertices.extend([p-normal*(rise+.00016) for p in vertices[offset:offset+k]])
                    for i in range(k):
                        u = offset+i
                        v = offset+(i+1)%k
                        faces.append((u+k,v+k,v,u))
                    faces.append(tuple(reversed(range(offset+k,offset+2*k))))
        ob = obj(name+' | three hollyhocks',vertices,faces,mat,smooth=False)
        ob['kamon'] = '徳川葵'
        inner = r*420/494
        # Flat-topped ring with turned edges around the three engraved leaves.
        e = min(.00052,.009*r)
        profile = [(-.00023,r),(rise*.77,r),(rise,r-e),(rise,r-2*e),
                   (rise,inner+2*e),(rise,inner+e),(rise*.77,inner),(-.00023,inner)]
        rim = ring(name+' | enclosing circle',center,normal,
                   [profile[i] for i in (0,2,5,7)] if far else profile,mat,segments)
        if far:
            for f in rim.data.polygons:f.use_smooth = False

    def turned(name, profile, mat, hollow=False):
        shape = [(h*SCALE,r*SCALE) for r,h in profile]
        return (ring if hollow else lathe)('Plinth | '+name,O,Z,shape,mat,large)

    # The same bearing diameter, deck height and turned lip as the Uesugi piece.
    turned('lacquer body',[(1.057,0),(1.099,.028),(1.099,.092),(1.062,.115)] if far else
           [(1.057,0),(1.080,.004),(1.095,.016),(1.099,.028),(1.099,.092),
            (1.093,.102),(1.080,.113),(1.062,.115)],'Plinth lacquer')
    turned('stone',[(1.056,.111),(1.064,.114),(1.061,.116),(1.046,.117)],'Honed slate')
    turned('foot moulding',[(1.094,.021),(1.106,.03),(1.106,.041),(1.094,.047)] if far else
           [(1.091,.021),(1.102,.026),(1.106,.032),(1.106,.039),(1.101,.045),(1.097,.047)],'Antique gilt',True)
    turned('bevel',[(1.096,.082),(1.105,.093),(1.087,.113),(1.055,.117),(1.055,.112)] if far else
           [(1.096,.082),(1.105,.088),(1.105,.095),(1.101,.103),(1.087,.113),
            (1.067,.117),(1.059,.117),(1.055,.1166),(1.055,.112)],'Satin gold',True)
    if not far:
        turned('recess',[(1.098,.054),(1.1,.055),(1.1,.061),(1.098,.062)],'Brushed gunmetal',True)
        turned('outer fillet',[(1.041,.1166),(1.039,.1176),(1.033,.1176),(1.031,.1166)],'Antique gilt',True)
        turned('inner fillet',[(1.019,.1167),(1.017,.11745),(1.014,.11745),(1.012,.1167)],'Satin gold',True)
    aoi('Deck',Z*DECK,Y,.558,.00068 if not far else .00084,'Inlaid aoi',large)

    # Small high-contrast face badge, aligned to the direction of the piece.
    badge = -Y*(1.099*SCALE) + Z*.039
    lathe('Badge | black enamel',badge,-Y,[(-.007,.030),(.002,.0365),(.005,.0365),(.0065,.0348),(.007,.0338)],'Plinth lacquer',small)
    ring('Badge | bezel',badge,-Y,[(.0047,.0363),(.0056,.03653),(.0072,.0353),(.0075,.0341),(.0064,.0338)],'Satin gold',small)
    aoi('Badge',badge-Y*.007,Z,.0308,.00045,'Gold crest',small)

    # The original iron shoe seats inside a hollow flanged socket. The neck ends
    # below the first binding on the pole, retaining both chased bronze rings.
    seat = Z*DECK
    def socket(name, profile, mat, coarse=None):
        return ring('Socket | '+name,seat,Z,coarse if far and coarse else profile,mat,small)
    socket('foot', [(-.0009,.103),(.0004,.109),(.0024,.110),(.006,.109),(.008,.105),
                    (.009,.102),(.009,.074),(.008,.062),(.004,.026),(-.001,.026)],'Plinth lacquer',
                   [(-.001,.108),(.006,.109),(.009,.102),(.009,.026),(-.001,.026)])
    socket('cast bell',[(.006,.076),(.009,.081),(.013,.080),(.016,.076),(.018,.069),(.021,.062),
                        (.027,.053),(.036,.047),(.049,.043),(.081,.038),(.095,.037),(.101,.039),
                        (.104,.037),(.104,.0263),(.099,.0258),(.005,.0258)],'Brushed gunmetal',
                       [(.006,.081),(.016,.076),(.03,.05),(.051,.043),(.104,.037),(.104,.026),(.005,.026)])
    socket('mouth',[(.091,.0363),(.094,.0401),(.096,.041),(.102,.0413),(.105,.040),
                    (.106,.038),(.106,.027),(.104,.0256),(.101,.026)],'Satin gold',
                   [(.093,.036),(.095,.041),(.106,.04),(.106,.026),(.101,.026)])
    if far:return
    for name,h,r,w,mat in [('gilt step',.005,.1092,.0018,'Satin gold'),('beading',.013,.0801,.0018,'Antique gilt'),
                           ('anklet',.039,.0461,.0027,'Antique gilt'),('line',.046,.0441,.001,'Satin gold'),
                           ('neck',.087,.0379,.0014,'Antique gilt')]:
        socket(name,[(h-w,r-.0016),(h-.66*w,r+.00055),(h,r+.001),(h+.74*w,r+.00042),(h+w,r-.0018)],mat)
    for j in range(6):
        a = (j+.5)*tau/6
        p = seat+.092*(X*cos(a)+Y*sin(a))
        lathe('Socket | stud washer',p,Z,[(.0081,.009),(.0094,.0087),(.0105,.0079),(.0109,.0057)],'Brushed gunmetal',24)
        lathe('Socket | peened stud',p,Z,[(.0101,.0055),(.0111,.0059),(.0132,.0052),(.0146,.0034),(.015,.0012)],'Satin gold',20)
