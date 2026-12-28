"""Run inside Blender in background mode. Arguments after -- are scene, width, samples, [save]."""

import math
import sys
from importlib import import_module
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
import kit
import land

args = sys.argv[sys.argv.index("--") + 1 :]
key, width, samples = args[:3]
width = int(width)
samples = int(samples)
save = "save" in args
if key not in ("river", "coast", "alpine") or width < 3 or samples < 1:
    raise ValueError("Expected river, coast or alpine followed by image width and sample count")
slug = "castle-" + key
repo = root.parents[3]
folder = repo / "art/concepts/castles" if save else repo / "build" / "castle-tests" / str(width)
folder.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = samples
s.cycles.use_denoising = True
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = 2
s.cycles.glossy_bounces = 2
s.cycles.sample_clamp_indirect = 4
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.022
s.cycles.seed = 419
s.render.resolution_x = width
s.render.resolution_y = round(width * 2 / 3)
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "8"
s.render.film_transparent = False
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0.23
s.render.filepath = str(folder / (slug + ".png"))
s.render.threads_mode = "AUTO"
pref = bpy.context.preferences.addons["cycles"].preferences
try:
    pref.compute_device_type = "OPTIX"
    pref.get_devices()
    if any(d.type == "OPTIX" for d in pref.devices):
        for d in pref.devices:
            d.use = d.type == "OPTIX"
        s.cycles.device = "GPU"
except (TypeError, RuntimeError, ValueError) as e:
    print("Using CPU", e)

cache = {}


def rgb(h, mul=1):
    h = h.strip("#")
    return tuple((int(h[i : i + 2], 16) / 255.0) ** 2.2 * mul for i in [0, 2, 4]) + (1,)


def material(code):
    if code in cache:
        return cache[code]
    t, h = code.split(":") if ":" in code else ("leaf", code)
    col = rgb(h)
    mat = bpy.data.materials.new(code)
    mat.diffuse_color = col
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    p = nodes.get("Principled BSDF")
    p.location = (540, 80)
    nodes.get("Material Output").location = (860, 80)

    def node(name, x, y):
        n = nodes.new("ShaderNode" + name)
        n.location = (x, y)
        return n

    def plug(x, y):
        links.new(x, y)

    def mix(a, b, factor, x, y):
        m = node("MixRGB", x, y)
        m.inputs[1].default_value = a
        m.inputs[2].default_value = b
        plug(factor, m.inputs[0])
        return m.outputs[0]

    def noise(scale, x, y, detail=4, vec=None):
        n = node("TexNoise", x, y)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = 0.63
        plug(vec if vec is not None else coord, n.inputs["Vector"])
        return n.outputs[0]

    def bump(factor, strength, dist):
        b = node("Bump", 315, -100)
        b.inputs["Strength"].default_value = strength
        b.inputs["Distance"].default_value = dist
        plug(factor, b.inputs["Height"])
        plug(b.outputs[0], p.inputs["Normal"])

    def mathnode(op, f1, f2, x, y):
        n = node("Math", x, y)
        n.operation = op
        for i, f in enumerate((f1, f2)):
            if isinstance(f, (int, float)):
                n.inputs[i].default_value = f
            else:
                plug(f, n.inputs[i])
        return n.outputs[0]

    p.inputs["Base Color"].default_value = col
    p.inputs["Roughness"].default_value = {
        "metal": 0.28,
        "glass": 0.16,
        "sea": 0.20,
        "water": 0.21,
        "roof": 0.55,
        "leaf": 0.84,
    }.get(t, 0.79)
    p.inputs["Specular IOR Level"].default_value = {
        "glass": 0.33,
        "water": 0.38,
        "sea": 0.48,
        "leaf": 0.13,
    }.get(t, 0.24)
    if t == "metal":
        p.inputs["Metallic"].default_value = 0.48
    if t in ("water", "sea", "grass", "dirt", "stone", "rock", "roof", "plaster", "wood", "foam"):
        geo = node("NewGeometry", -1330, 100)
        coord = geo.outputs["Position"]
        if t in ("sea", "water"):
            v = node("VectorMath", -1000, -140)
            v.operation = "MULTIPLY"
            v.inputs[1].default_value = (0.52, 2.1, 1)
            plug(coord, v.inputs[0])
            surface = noise(0.52 if t == "sea" else 0.73, -695, -80, 4, v.outputs[0])
            bump(surface, 0.46 if t == "sea" else 0.36, 0.32 if t == "sea" else 0.17)
            cloud = noise(0.078, -690, 360, 4)
            rough = mathnode("MULTIPLY_ADD", surface, 0.84, -460, -55)
            rough.node.inputs[2].default_value = -0.44
            both = mathnode("ADD", cloud, rough, -325, 185)
            both.node.use_clamp = True
            colour = mix(rgb(h, 0.1), rgb(h, 1.73), both, -110, 340)
            p.inputs["IOR"].default_value = 1.333
            p.inputs["Metallic"].default_value = 0.32
            p.inputs["Roughness"].default_value = 0.105
            p.inputs["Specular IOR Level"].default_value = 1.35
        elif t == "stone":
            sep = node("SeparateXYZ", -1060, 160)
            plug(coord, sep.inputs[0])
            norme = node("SeparateXYZ", -1060, -170)
            plug(geo.outputs["Normal"], norme.inputs[0])
            nx = mathnode("ABSOLUTE", norme.outputs[0], 0, -865, -130)
            axis = mathnode("GREATER_THAN", nx, 0.706, -665, -130)
            uv = node("MixRGB", -470, 230)
            plug(axis, uv.inputs[0])
            plug(sep.outputs[0], uv.inputs[1])
            plug(sep.outputs[1], uv.inputs[2])
            co = node("CombineXYZ", -250, 220)
            plug(uv.outputs[0], co.inputs[0])
            plug(sep.outputs[2], co.inputs[1])
            plug(sep.outputs[1], co.inputs[2])
            brick = node("TexBrick", -40, 260)
            plug(co.outputs[0], brick.inputs["Vector"])
            brick.inputs["Scale"].default_value = 1.0
            for name, val in [
                ("Color1", rgb(h, 1.08)),
                ("Color2", rgb(h, 0.72)),
                ("Mortar", rgb(h, 0.49)),
                ("Mortar Size", 0.014),
                ("Mortar Smooth", 0.75),
                ("Bias", 0.0),
                ("Brick Width", 0.85),
                ("Row Height", 0.40),
            ]:
                brick.inputs[name].default_value = val
            surface = noise(2.2, -255, -340, 3)
            bump(mathnode("SUBTRACT", surface, brick.outputs["Fac"], 110, -220), 0.24, 0.042)
            colour = brick.outputs[0]
        else:
            scale = {"rock": 0.42, "grass": 0.18, "dirt": 0.51, "foam": 1.5}.get(t, 1.6)
            factor = noise(scale, -950, 240, 5)
            if t in ("grass", "rock", "dirt"):
                factor = mathnode("MULTIPLY_ADD", factor, 2.65, -650, 230)
                factor.node.inputs[2].default_value = -0.83
                factor.node.use_clamp = True
            if t == "grass":
                dark = tuple(a * b for a, b in zip(col, (0.32, 0.54, 0.38, 1)))
                light = tuple(a * b for a, b in zip(col, (1.48, 1.18, 0.81, 1)))
            else:
                dark = rgb(h, 0.44 if t == "rock" else 0.61)
                light = rgb(h, 1.22)
            colour = mix(dark, light, factor, -380, 250)
            surface = noise(3.7 if t != "rock" else 1.04, -550, -180, 4)
            bump(
                surface,
                0.58 if t in ("rock", "grass") else 0.27,
                {"grass": 0.16, "rock": 0.38, "roof": 0.04, "foam": 0.16}.get(t, 0.09),
            )
        plug(colour, p.inputs["Base Color"])
    cache[code] = mat
    return mat


# Scene batches and linked vegetation share data and material slots.
scene_module = import_module("terrain." + key)
scene_module.build()
land.populate()
print(
    "Prepared",
    sum(len(b[1]) for b in kit.batches.values()),
    "faces,",
    len(kit.instances),
    "linked plants.",
    flush=True,
)
scenery = bpy.data.collections.new("Land and architecture")
s.collection.children.link(scenery)
foliage = bpy.data.collections.new("Trees and shrubs")
s.collection.children.link(foliage)
assets = {}
for name, (verts, faces, colors, slots) in kit.batches.items():
    geo = bpy.data.meshes.new(name)
    geo.from_pydata(verts, [], faces)
    for m in slots:
        geo.materials.append(material(m))
    geo.polygons.foreach_set("material_index", colors)
    if name in ("Riverbank", "Island gardens", "Granite and pasture"):
        for poly in geo.polygons:
            if len(poly.vertices) == 4:
                poly.use_smooth = True
    geo.update()
    assets[name] = geo
    if not name.startswith("@"):
        ob = bpy.data.objects.new(name, geo)
        scenery.objects.link(ob)
    verts.clear()
    faces.clear()
    colors.clear()
for name, loc, angle, h in kit.instances:
    ob = bpy.data.objects.new(name[1:], assets[name])
    ob.location = loc
    ob.rotation_euler[2] = angle
    ob.scale = (h, h, h)
    foliage.objects.link(ob)

world = bpy.data.worlds.new("Cool daylight")
s.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.49, 0.69, 1.0, 1)
bg.inputs["Strength"].default_value = 0.69
sun = bpy.data.lights.new("Afternoon", "SUN")
sun.energy = 5.25
sun.angle = math.radians(7.5)
sun.color = (1.0, 0.805, 0.591)
ob = bpy.data.objects.new("Afternoon", sun)
s.collection.objects.link(ob)
ob.location = (-78, -60, 100)
ob.rotation_euler = Vector((1.08, 0.57, -1.06)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.cameras.new("Miniature")
cam.type = "ORTHO"
cam.clip_end = 800
ob = bpy.data.objects.new("Miniature", cam)
s.collection.objects.link(ob)
s.camera = ob
cam.ortho_scale, tx, ty, tz = {
    "river": (139, 0, 0, 8),
    "coast": (145, 0, 0, 4),
    "alpine": (141, 0, 0, 12),
}[key]
ob.location = (tx, ty - 200, tz + 146)
ob.rotation_euler = Vector((0, 200, -146)).to_track_quat("-Z", "Y").to_euler()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.region_3d.view_perspective = "CAMERA"
            view.region_3d.view_camera_zoom = 4
            view.shading.color_type = "MATERIAL"
            view.shading.show_cavity = True
# Soft atmospheric perspective and a selective miniature focal plane, driven by real depth.
s.view_layers[0].use_pass_mist = True
world.mist_settings.start = 195
world.mist_settings.depth = 155
world.mist_settings.falloff = "LINEAR"
s.use_nodes = True
nodes = s.node_tree.nodes
nodes.clear()
link = s.node_tree.links.new


def comp(kind, x, y):
    n = nodes.new("CompositorNode" + kind)
    n.location = (x, y)
    return n


source = comp("RLayers", -1100, 290)
mist = source.outputs["Mist"]


def scale(socket, lo, hi, x, y):
    n = comp("MapRange", x, y)
    n.use_clamp = True
    link(socket, n.inputs[0])
    n.inputs[1].default_value = lo
    n.inputs[2].default_value = hi
    n.inputs[3].default_value = 0
    n.inputs[4].default_value = 1
    return n.outputs[0]


def blur(socket, r, x, y):
    n = comp("Blur", x, y)
    n.filter_type = "GAUSS"
    n.size_x = n.size_y = max(1, round(width * r))
    link(socket, n.inputs[0])
    return n.outputs[0]


far = scale(mist, 0.482, 0.885, -870, -20)
near = scale(mist, 0.158, 0.0, -870, -335)
combine = comp("Math", -620, -72)
combine.operation = "MAXIMUM"
link(far, combine.inputs[0])
link(near, combine.inputs[1])
mask = blur(combine.outputs[0], 0.002, -410, -100)
haze = comp("Math", -415, 414)
haze.operation = "MULTIPLY"
haze.inputs[1].default_value = 0.09 if key == "coast" else 0.155
link(far, haze.inputs[0])
sky = comp("MixRGB", -180, 380)
link(haze.outputs[0], sky.inputs[0])
link(source.outputs["Image"], sky.inputs[1])
sky.inputs[2].default_value = (0.49, 0.645, 0.82, 1)
soft = blur(sky.outputs[0], 0.0048, 44, 90)
focal = comp("MixRGB", 310, 330)
link(mask, focal.inputs[0])
link(sky.outputs[0], focal.inputs[1])
link(soft, focal.inputs[2])
result = comp("Composite", 540, 330)
link(focal.outputs[0], result.inputs[0])
if save:
    s.render.filepath = "//../../concepts/castles/" + slug + ".png"
    gpu = s.cycles.device
    s.cycles.device = "CPU"
    bpy.ops.wm.save_as_mainfile(
        filepath=str(root.parent / (slug + ".blend")), compress=True, relative_remap=False
    )
    s.cycles.device = gpu
bpy.ops.render.render(write_still=True)
print("Finished", slug, flush=True)
