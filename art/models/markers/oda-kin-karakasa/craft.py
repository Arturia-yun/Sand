"""Surfaces and turned work for the mounted standard. Metres, +Z up, −Y front."""
from math import sin, cos, pi, tau, radians
from pathlib import Path
import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WORK = ROOT / 'build' / HERE.name
DEST = ROOT / 'public/assets/models/markers'
Z, X, O = V((0,0,1)), V((1,0,0)), V((0,0,0))
M = {}
MAPS = [('leaf', '.jpg'), ('orm', '.jpg'), ('normal', '.png')]


def ray(a):
    return V((sin(a),-cos(a),0))


def side(a):
    return V((cos(a),sin(a),0))


def collection(name, parent=None):
    col = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col


def rgb(s):
    def chan(x):
        return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
    return tuple(chan(int(s[i:i+2], 16)/255) for i in (0, 2, 4)) + (1.,)


def surface(key, title, hexcode, rough, metal, coat=0, bump=None):
    mat = M[key] = bpy.data.materials.new(title)
    mat['finish'] = key
    mat.diffuse_color = rgb(hexcode)
    mat.roughness, mat.metallic = rough, metal
    mat.use_nodes = True
    tree = mat.node_tree
    bs = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for k, val in [('Base Color',mat.diffuse_color), ('Metallic',metal), ('Roughness',rough),
                   ('Coat Weight',coat), ('Coat Roughness',.18)]:
        bs.inputs[k].default_value = val
    def add(typ, x, y):
        node = tree.nodes.new('ShaderNode'+typ)
        node.location = (x, y)
        return node
    link = tree.links.new
    if bump:
        scale, strength, distance, grain = bump
        coords = add('TexCoord', -1130, 100)
        vec = add('VectorMath', -928, 100)
        vec.operation = 'MULTIPLY'
        vec.inputs[1].default_value = (1.,1.,grain)
        link(coords.outputs['Object'], vec.inputs[0])
        texture = add('TexNoise', -715, 100)
        link(vec.outputs[0], texture.inputs[0])
        texture.inputs['Scale'].default_value = scale
        texture.inputs['Detail'].default_value = 3.6
        texture.inputs['Roughness'].default_value = .56
        relief = add('Bump', -420, 100)
        relief.inputs['Strength'].default_value = strength
        relief.inputs['Distance'].default_value = distance
        link(texture.outputs['Fac'], relief.inputs['Height'])
        link(relief.outputs['Normal'], bs.inputs['Normal'])
    if key == 'foil':
        images = []
        for i, (name, ext) in enumerate(MAPS):
            src = WORK / 'foil' / (name+ext)
            image = bpy.data.images.load(str(src), check_existing=True)
            if i:
                image.colorspace_settings.name = 'Non-Color'
            image.pack()
            image.filepath = '//'+src.name
            t = add('TexImage', -869, 518 - i*305)
            t.image = image
            t.label = ('Gold leaf', 'Occlusion / roughness / metallic', 'Washi relief')[i]
            images.append(t)
        tree.nodes.active = images[0]
        link(images[0].outputs[0], bs.inputs['Base Color'])
        sep = add('SeparateColor', -433, 195)
        link(images[1].outputs[0], sep.inputs[0])
        link(sep.outputs[1], bs.inputs['Roughness'])
        link(sep.outputs[2], bs.inputs['Metallic'])
        tangent = add('NormalMap', -436, -81)
        tangent.inputs['Strength'].default_value = .78
        link(images[2].outputs[0], tangent.inputs['Color'])
        link(tangent.outputs['Normal'], bs.inputs['Normal'])
    return mat


def palette():
    M.clear()
    surface('foil', '金箔押し | Leaf on washi', 'f2b541', .345, .85)
    surface('gold', '本金 | Satin gilding', 'f1b955', .306, .833, .064, (345,.23,.00024,1))
    surface('edge', '磨き | Burnished edge', 'ffda82', .244, .886, .052, (487,.18,.00011,1))
    surface('bronze', '金銅 | Aged gilt copper', 'a96422', .353, .765, .05, (212,.24,.00031,1))
    surface('shade', '錆金 | Recessed brass', '5a3118', .413, .689, .019, (184,.23,.00036,1))
    surface('lacquer', '黒漆 | Polished urushi', '17181c', .235, .129, .348, (178,.2,.00022,.15))
    surface('ink', '漆黒 | Lacquered wood', '191718', .29, .103, .29, (229,.18,.00029,.048))
    surface('bamboo', '摺漆 | Amber bamboo', '985123', .381, .102, .21, (349,.24,.00031,.19))
    surface('silk', '金糸 | Silk binding', 'd79738', .465, .426, 0, (688,.27,.00038,1))
    surface('stone', '墨地 | Charcoal ground', '282b30', .519, .15, .08, (518,.307,.00068,1))
    return M


def mesh(col, name, material, vertices, faces, uv=None, smooth=True, origin=None):
    geo = bpy.data.meshes.new(name)
    if origin is not None:
        vertices = [V(p)-origin for p in vertices]
    geo.from_pydata(vertices, [], faces)
    geo.materials.append(M[material])
    if smooth:
        geo.polygons.foreach_set('use_smooth', [True] * len(faces))
    if uv is not None:
        assert len(uv) == len(geo.loops), name
        geo.uv_layers.new(name='UVMap').data.foreach_set('uv', [f for p in uv for f in p])
    geo.update()
    obj = bpy.data.objects.new(name, geo)
    col.objects.link(obj)
    if origin is not None:
        obj.location = origin
    return obj


def surface_rows(col, name, mat, rows, closed=False, caps=True, origin=None, sharp=53):
    n, m = len(rows[0]), len(rows)
    faces = []
    for i in range(m if closed else m-1):
        a, b = n*i, n*((i+1) % m)
        for j in range(n):
            k = (j+1) % n
            faces.append((a+j, a+k, b+k, b+j))
    if not closed and caps:
        faces.extend((tuple(range(n-1,-1,-1)), tuple(range((m-1)*n, m*n))))
    ob = mesh(col, name, mat, [p for row in rows for p in row], faces, origin=origin)
    if not closed and caps:
        for f in ob.data.polygons[-2:]:
            f.use_smooth = False
    if sharp:
        ob.data.set_sharp_from_angle(angle=radians(sharp))
    return ob


def lathe(col, name, mat, rz, n=72, closed=False, center=O, axis=Z, sharp=52):
    # Positive sections trace the outer wall from bottom to top.
    axis = axis.normalized()
    u = V((0,-1,0)) if axis == Z else axis.orthogonal().normalized()
    v = axis.cross(u)
    dirs = [u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)]
    rows = [[center+axis*z+d*r for d in dirs] for r, z in rz]
    heights = [z for r,z in rz]
    origin = center + axis*((max(heights)+min(heights))*.5)
    return surface_rows(col, name, mat, rows, closed, origin=origin, sharp=sharp)


def torus(col, name, mat, r, z, dr, dz=None, n=96, m=8, center=O, axis=Z):
    if dz is None:
        dz = dr
    profile = [(r+dr*cos(tau*j/m), z+dz*sin(tau*j/m)) for j in range(m)]
    return lathe(col, name, mat, profile, n, True, center, axis, sharp=0)


def instance(col, src, suffix, angle):
    ob = src.copy()
    ob.name = src.name + suffix
    x, y, z = ob.location
    ob.location = (x*cos(angle)-y*sin(angle), x*sin(angle)+y*cos(angle), z)
    ob.rotation_euler.z += angle
    col.objects.link(ob)
    return ob


def array_polar(col, count):
    # The editable master keeps one linked mesh per repeated detail.
    items = list(col.objects)
    for i in range(1, count):
        for obj in items:
            instance(col, obj, ' · %02d'%(i+1), tau*i/count)
