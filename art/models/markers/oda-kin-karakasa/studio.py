"""Small portrait studio. Its temporary shadow plane never enters the saved model."""
from math import sin, cos, radians
import bpy
from mathutils import Vector as V
from craft import collection

# Azimuth, elevation, width, height, focus Z, orthographic field, lateral offset Y.
SHOTS = {
    'hero': (8,.7,1472,2920,2.12,4.995,0),
    'ortho': (9,8,1472,2920,2.122,4.925,0),
    'crown': (15,10,2432,1536,3.898,1.904,0),
    'rim': (-6,-9,2432,1632,3.865,1.895,0),
    'inside': (8,-52,2272,1984,3.86,1.853,0),
    'top': (5,64,2048,1960,3.882,1.874,0),
    'base': (6,24,2260,1330,.137,1.755,0),
    'mon': (0,58,1720,1272,.077,.504,-.418),
    'hub': (10,-18,2016,1400,3.804,.965,0),
    'front': (0,1,1400,2800,2.164,4.812,0),
    'map': (24,43,1590,2240,2.013,4.276,0),
    'panel': (16,28,2080,1480,4.094,1.017,-.366),
}


def settings(s,draft):
    s.render.engine = 'CYCLES'
    s.render.resolution_percentage = 100
    s.cycles.samples = 9 if draft else 76
    s.cycles.adaptive_threshold = .056 if draft else .012
    s.cycles.use_denoising = True
    s.cycles.sample_clamp_indirect = 8
    s.cycles.max_bounces = 7
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 4
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.color_depth = '8'
    s.render.film_transparent = False
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.view_settings.look = 'None'
    s.view_settings.exposure = -.61
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.refresh_devices()
        if any(d.type == 'OPTIX' for d in prefs.devices):
            for dev in prefs.devices:
                dev.use = dev.type == 'OPTIX'
            s.cycles.device = 'GPU'
    except (TypeError,KeyError,AttributeError):
        pass


def backdrop(s, col):
    world = s.world = s.world or bpy.data.worlds.new('Atelier | Shadowed blue')
    world.use_nodes = True
    def shade(tree, ground):
        tree.nodes.clear()
        def node(key,x,y):
            n = tree.nodes.new('ShaderNode'+key)
            n.location = x,y
            return n
        link = tree.links.new
        tex = node('TexCoord', -1440, 220)
        d = node('VectorMath', -1190, 220)
        d.operation = 'DISTANCE'
        d.inputs[1].default_value = (.43,.595,0)
        link(tex.outputs['Window'], d.inputs[0])
        falloff = node('ValToRGB', -940, 220)
        link(d.outputs['Value'],falloff.inputs[0])
        ramp = falloff.color_ramp
        ramp.interpolation = 'EASE'
        ramp.elements[0].position = .025
        ramp.elements[0].color = (.092,.114,.138,1)
        ramp.elements[1].position = .80
        ramp.elements[1].color = (.011,.015,.021,1)
        sheen = node('Emission' if ground else 'Background',-583,238)
        link(falloff.outputs['Color'],sheen.inputs['Color'])
        bounce = node('BsdfDiffuse' if ground else 'Background',-255,-146)
        bounce.inputs[0].default_value = (.274,.257,.227,1) if ground else (.152,.164,.189,1)
        fg = sheen
        if ground:
            paper = node('BsdfDiffuse',-549,52)
            paper.inputs[0].default_value = (.027,.035,.041,1)
            # Fade the local contact surface into the world, even at the horizon
            # of the portrait perspective camera.
            origin = node('VectorMath',-1164,-117)
            origin.operation = 'LENGTH'
            link(tex.outputs['Object'], origin.inputs[0])
            opacity = node('MapRange',-891,-57)
            opacity.inputs['From Min'].default_value = 1.2
            opacity.inputs['From Max'].default_value = 8.
            opacity.inputs['To Min'].default_value = 1.
            opacity.inputs['To Max'].default_value = 0.
            opacity.interpolation_type = 'SMOOTHSTEP'
            link(origin.outputs['Value'],opacity.inputs['Value'])
            local = node('MixShader',-367,16)
            link(opacity.outputs[0],local.inputs[0])
            link(paper.outputs[0],local.inputs[2])
            fg = node('AddShader',-187,260)
            link(sheen.outputs[0], fg.inputs[0])
            link(local.outputs[0], fg.inputs[1])
        camera = node('LightPath',-500,-176)
        both = node('MixShader',12,128)
        link(camera.outputs['Is Camera Ray'],both.inputs[0])
        link(bounce.outputs[0],both.inputs[1])
        link(fg.outputs[0],both.inputs[2])
        out = node('OutputMaterial' if ground else 'OutputWorld',264,127)
        link(both.outputs[0],out.inputs[0])
    shade(world.node_tree, False)
    if col is not None:
        floor = bpy.data.meshes.new('Photo paper')
        floor.from_pydata([(-500,-500,-.0001),(500,-500,-.0001),(500,500,-.0001),(-500,500,-.0001)],[],[(0,1,2,3)])
        obj = bpy.data.objects.new('Photo paper',floor)
        col.objects.link(obj)
        obj.visible_camera = True
        obj.visible_shadow = False
        mat = bpy.data.materials.new('Photo paper')
        mat.use_nodes = True
        shade(mat.node_tree,True)
        floor.materials.append(mat)
        return obj


def setup(s, draft):
    settings(s,draft)
    col = collection('03 | 摄影 · Studio')
    backdrop(s,None)
    def softbox(name, pos, aim, watts, width, length, tint):
        data = bpy.data.lights.new(name,'AREA')
        lamp = bpy.data.objects.new(name,data)
        col.objects.link(lamp)
        lamp.location = pos
        lamp.rotation_euler = (V(aim)-lamp.location).to_track_quat('-Z','Y').to_euler()
        data.shape = 'RECTANGLE'
        data.energy = watts
        data.size, data.size_y, data.color = width, length, tint
    softbox('Key | silk',(-3.16,-3.28,6.08),(0,0,3.75),538,2.28,3.07,(1,.955,.878))
    softbox('Rim | pearl', (2.29,1.63,4.86),(0,0,3.19),513,1.018,3.58,(.787,.871,1))
    softbox('Rim | left strip',(-2.27,.88,2.3),(0,0,2.35),241,.53,4.38,(.89,.94,1))
    softbox('Fill | shaft', (3.12,-2.55,2.88),(0,0,2),161,1.31,4.16,(.826,.897,1))
    softbox('Soft bounce | gilding',(-.65,-2.69,1.89),(0,0,3.48),97,2.24,1.94,(1,.952,.862))
    softbox('Accent | base',(1.28,-2.245,1.31),(0,0,.2),48,.625,1.485,(1,.85,.707))
    softbox('Crown | strip',(-.88,1.38,6.83),(0,0,3.99),265,2.9,.756,(1,.964,.91))
    for name, (yaw,elev,w,h,z,field,y) in SHOTS.items():
        a,b = radians(yaw), radians(elev)
        d = V((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
        data = bpy.data.cameras.new(name)
        camera = bpy.data.objects.new('View | '+name, data)
        col.objects.link(camera)
        data.type = 'ORTHO'
        data.ortho_scale = field
        if name == 'hero':
            data.type = 'PERSP'
            data.sensor_fit = 'VERTICAL'
            data.sensor_height = 36
            data.lens = 36*12/field
        data.clip_start = .01
        data.clip_end = 480
        camera.location = V((0,y,z))+d*12
        camera.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler()
        camera['Frame'] = [w,h]
        if name == 'hero':
            s.camera = camera
    for ob in col.objects:
        ob.hide_set(True)
    s.render.resolution_x, s.render.resolution_y = SHOTS['hero'][2:4]
    s.render.filepath = '//renders/hero.png'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                v = area.spaces.active
                v.overlay.show_overlays = False
                v.shading.type = 'SOLID'
                v.shading.color_type = 'MATERIAL'
                v.shading.light = 'STUDIO'
                v.shading.studio_light = 'paint.sl'
                v.shading.show_cavity = True
                v.shading.cavity_type = 'BOTH'
                v.region_3d.view_rotation = s.camera.rotation_euler.to_quaternion()
                v.region_3d.view_location = (0,0,2.136)
                v.region_3d.view_distance = 6.45
                v.region_3d.view_perspective = 'ORTHO'


def render(s,args,out,draft):
    out.mkdir(parents=True,exist_ok=True)
    floor = backdrop(s,collection('Photos only'))
    for name in args:
        if name not in SHOTS:
            continue
        # The camera looking up from below the canopy needs a clear sightline.
        floor.visible_camera = SHOTS[name][1] > 0
        w, h = SHOTS[name][2:4]
        k = .436 if draft else 1.
        s.camera = bpy.data.objects['View | '+name]
        s.render.resolution_x, s.render.resolution_y = int(w*k),int(h*k)
        s.render.filepath = str(out/(name+'.png'))
        print('Photo',name,flush=True)
        bpy.ops.render.render(write_still=True)
