"""Pigment, local wear, woven thread and micro-surface response for Nouhei."""
from kit import mats, objects, V
from mathutils.noise import noise
from math import exp, sin, cos
from grain import IRON, LACQUER, CLOTH, CORD, LEATHER, BAMBOO, dress, family


# Linear gain lost to the base colour component of each PBR swatch. Applied
# back to the pigment layer so the same colours work with or without maps.
GAIN={'Asa':.748,'Urushi':.732,'Tetsu':.721,'Nawa':.753,'Take':.743}
STRENGTH={'Asa':.68,'Urushi':.80,'Tetsu':.94,'Nawa':.86,'Take':.8}


def dab(data,key,shift):
    # Permanent pigment variation survives the decimation used on the map.
    # Stains are strongly correlated over a few centimetres, unlike textile
    # grain. Exposed folds are paler, recesses retain the original dye.
    base=list(mats[key].diffuse_color[:3]); area=family(key)
    tint=data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    relief=[0.]*len(data.vertices)
    if key in CLOTH and len(data.vertices)>180:
        points=[v.co.copy() for v in data.vertices]
        sums=[V((0,0,0)) for p in points]
        counts=[0]*len(points)
        for edge in data.edges:
            a,b=edge.vertices
            diff=(points[b]-points[a]).normalized()
            sums[a]-=diff; sums[b]+=diff
            counts[a]+=1; counts[b]+=1
        relief=[max(-1,min(1,s.dot(v.normal)*6/max(1,k))) for s,v,k in zip(sums,data.vertices,counts)]
    for vi,vertex in enumerate(data.vertices):
        pt=vertex.co
        q=pt+shift
        wide=noise(q*9.2); mid=noise(q*35.4); fine=noise(q*116.7)
        f=1.;warm=0.
        if area=='Asa':
            f=.955+.185*wide+.128*mid+.098*fine+.174*relief[vi]
            if key in {'cloth','clothDark','Indigo selvage','Mend'}:
                # Light chalking on the exposed face of the indigo.
                warm=.093*max(-.15,.19+wide+relief[vi])
                f*=.96+.048*sin(pt.z*36+mid*4)
            if key=='Earth trouser':
                z=pt.z-(.514 if pt.x>0 else .474)
                f*=1-.175*exp(-((z+.061)/.045)**2)+.055*exp(-((z-.012)/.058)**2)
                warm=.036*mid
            if key in {'Hemp gaiter','Hemp hem','tabi'}:
                dust=max(0,min(1,(.36-pt.z)*3.65+.15*mid))
                f*=1-.205*dust
                warm=.093*dust
        elif area=='Tetsu':
            f=.98+.13*wide+.128*mid+.091*fine
            if key=='Iron band':
                i,j=divmod(vi,65)
                edge=min(i,16-i,j,64-j)
                # Abraded margins, with oxide still present in the low spots.
                f+=.49*exp(-edge/1.15)*max(.0,.86+fine)
                warm=.115*max(.0,mid+fine*.46)
        elif area=='Urushi':
            n=max(data.polygons[0].vertices)-1
            i,j=divmod(vi,n)
            limit=len(data.vertices)//n
            edge=min(i,limit-1-i)+.03
            f=.997+.13*wide+.10*mid+.047*fine
            # The upper board lies over the next one, shadowing its top.
            f*=1-.22*exp(-(i-limit+1)**2/.58)
            chip=max(0,mid+.45*fine+.23)*max(exp(-i*2),exp(-min(j,n-1-j)*1.4))
            f+=.54*chip+.042*exp(-edge)
            warm=.21*chip+.075*wide
        elif key in CORD:
            f=.97+.118*wide+.14*mid+.19*fine
            if key in {'Madder','Faded red'}:
                f*=.84+.25*max(0,cos(pt.z*21+wide*4))
        elif key in LEATHER:
            f=.938+.19*wide+.19*mid+.17*fine
            warm=.065*wide
            if key=='Worn rim':f*=.88+.29*fine
        elif key in BAMBOO:
            f=.969+.11*wide+.051*mid+.056*fine
            warm=.061*wide
        elif key=='skin':
            f=.969+.066*wide+.058*mid+.032*fine
            warm=.045*(mid+wide)
        tint.data[vi].color=[max(.0004,min(1,c*f*m)) for c,m in zip(base,(1+warm,1-.18*warm,1-.86*warm))]+[1.]


def surface_finish():
    from swatches import make_images
    images=make_images()
    names={mat.name:k for k,mat in mats.items()}
    coated=CLOTH|LACQUER|IRON|CORD|LEATHER|BAMBOO|{'skin'}
    for k,ob in enumerate(objects):
        key=names[ob.active_material.name]
        if key not in coated:continue
        offset=((.671*k)%1,(.373*k)%1)
        if family(key):dress(ob.data,key,offset)
        dab(ob.data,key,V((offset[0],offset[1],.274)))
    for key,mat in mats.items():
        if not mat.users:continue
        if key in coated or key in {'Portrait | complexion','upperLip','lowerLip','hair','strand','skinLit','skinShade','edge','plinth','pewter'}:
            finish_nodes(key,mat,images)


def finish_nodes(key,mat,images):
    tree=mat.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    dst=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    bs.location=(160,320);dst.location=(570,320)
    def node(kind,x,y,title):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y);n.label=title
        return n
    def wire(outp,inp):
        tree.links.new(outp,inp)
    def set_bs(name,value):
        bs.inputs[name].default_value=value
    area=family(key)
    colored=bool(area) or key in CORD|LEATHER|BAMBOO|{'skin'}
    albedo=None
    if colored:
        paint=node('VertexColor',-1170,610,'Pigment · exposed folds and recessed dye')
        paint.layer_name='Pigment'; albedo=paint.outputs[0]
    if area:
        uv=node('UVMap',-1480,250,'Grain · cut along each panel')
        uv.uv_map='Grain'
        def tex(channel,y,description):
            n=node('TexImage',-1140,y,description)
            n.image=images[area+' '+channel]
            wire(uv.outputs[0],n.inputs['Vector'])
            return n.outputs['Color']
        color=tex('Color',335,'Undercolour · '+area)
        masks=tex('Surface',-10,'G · roughness   B · metalness')
        normal=tex('Normal',-362,'Thread and tool marks')
        gain=node('MixRGB',-729,465,'Return mean pigment')
        gain.blend_type='MULTIPLY'; gain.inputs[0].default_value=1
        gain.inputs[2].default_value=[1/GAIN[area]]*3+[1.]
        wire(albedo,gain.inputs[1])
        mix=node('MixRGB',-380,425,'Dye × surface')
        mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
        wire(gain.outputs[0],mix.inputs[1]);wire(color,mix.inputs[2]);wire(mix.outputs[0],bs.inputs['Base Color'])
        parts=node('SeparateColor',-725,-58,'Surface response')
        wire(masks,parts.inputs[0]);wire(parts.outputs[1],bs.inputs['Roughness'])
        if area!='Asa':wire(parts.outputs[2],bs.inputs['Metallic'])
        fine=node('NormalMap',-704,-386,'Surface relief')
        fine.uv_map='Grain'
        fine.inputs['Strength'].default_value=STRENGTH[area]
        wire(normal,fine.inputs['Color']);wire(fine.outputs[0],bs.inputs['Normal'])
        if area in {'Asa','Nawa'}:
            set_bs('Sheen Weight',.105 if key in {'cloth','clothDark'} else .082)
            set_bs('Sheen Roughness',.77)
            set_bs('Specular IOR Level',.298)
        if area=='Urushi':
            set_bs('Coat Weight',.325 if key=='Brown urushi' else .20)
            set_bs('Coat Roughness',.245 if key=='Brown urushi' else .319)
            wire(fine.outputs[0],bs.inputs['Coat Normal'])
        if area=='Tetsu':
            set_bs('Anisotropic',.285 if key=='Iron band' else .156)
        return
    if albedo is not None:wire(albedo,bs.inputs['Base Color'])
    # These very small objects are easier to edit with analytic grain than
    # with UV charts. The corresponding game meshes retain the pigment layer.
    if key in CORD:
        freq,relief,amount,rough=432,.00062,.43,.805
        set_bs('Sheen Weight',.11)
    elif key in LEATHER:
        freq,relief,amount,rough=245,.00078,.37,.56 if key!='Worn rim' else .431
        set_bs('Coat Weight',.078)
    elif key in BAMBOO:
        freq,relief,amount,rough=221,.00049,.32,.528 if key in {'Culm','Culm tip'} else .683
    elif key in {'hair','strand'}:
        freq,relief,amount,rough=245,.00033,.23,.59
    elif key=='plinth':
        freq,relief,amount,rough=342,.00016,.17,.55
    elif key in {'edge','pewter'}:
        freq,relief,amount,rough=350,.00025,.31,.324
        set_bs('Metallic',.84)
    else:
        freq,relief,amount,rough=310,.00033,.29,.598
        set_bs('Subsurface Weight',.066)
        set_bs('Subsurface Scale',.010)
    coords=node('TexCoord',-1220,-31,'Metres')
    grain=node('TexNoise',-902,9,'Surface grain')
    grain.inputs['Scale'].default_value=freq;grain.inputs['Detail'].default_value=3.2
    wire(coords.outputs['Object'],grain.inputs['Vector'])
    limits=node('MapRange',-498,32,'Broken gloss')
    limits.inputs[3].default_value=rough-.157;limits.inputs[4].default_value=rough+.157
    wire(grain.outputs['Fac'],limits.inputs[0]);wire(limits.outputs[0],bs.inputs['Roughness'])
    bump=node('Bump',-489,-281,'Fine relief')
    bump.inputs['Distance'].default_value=relief;bump.inputs['Strength'].default_value=amount
    wire(grain.outputs['Fac'],bump.inputs['Height']);wire(bump.outputs[0],bs.inputs['Normal'])
