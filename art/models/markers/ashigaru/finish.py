"""Fine surface finish for the editable Cycles master, plus small rubbed edges."""
from kit import *
import random

def lacquering():
    paint('Charcoal rub','837d72',.46,.49)
    rng=random.Random(7235)
    # Small broken segments painted onto the raised lip, concentrated at the knee and chest.
    for ob in objects.copy():
        if not ob.name.startswith(('Kusazuri | edge','Dō | edge','Jingasa | rolled iron lip','Kote | ridge')):continue
        if rng.random()<.26:continue
        import kit
        kit.collection=ob.users_collection[0]
        n=8 if 'Jingasa' in ob.name else 5 if 'Kote' in ob.name else 6
        verts=ob.data.vertices
        pts=[sum((verts[j+k].co for k in range(n)),V())/n for j in range(0,len(verts),n)]
        radius=(verts[0].co-pts[0]).length
        for _ in range(1 if len(pts)<20 else 7):
            idx=rng.randrange(len(pts)-1)
            a,b=pts[idx:idx+2]
            t=rng.uniform(.1,.62); dt=rng.uniform(.04,.26)
            center=a.lerp(b,t)
            normal=V((center.x,center.y+.1,.17)).normalized()
            shift=normal*(radius-.0001)
            tube('Friction | edge patina',[a.lerp(b,t+dt*u)+shift for u in (0,.25,.65,1)],[.00019,.00067,.00058,.00012],'Charcoal rub',5)

def surface_finish():
    fibre={'rush','straw','tabi','linen','cord','cloth','clothDark','twill','white','hem','Wrist cloth','silk','wrap','Sleeve hemp','Mail ground','Leather lace','Kote fold','Kote seam','Grip lining','Grip | binding','Grip | margin'}
    for key,m in mats.items():
        if key in ('Hakama hemp','Hakama seam'):
            scale,depth,strength,low,high=720,.00015,.19,.90,1.055
        elif key in ('Sleeve hemp','Wrist cloth','Mail ground','Kote fold'):
            scale,depth,strength,low,high=366,.00074,.38,.53,1.23
        elif key in fibre:scale,depth,strength,low,high=215,.00072,.33,.62,1.13
        elif key in ['skin','skinLit','skinShade','lowerLip','upperLip']:scale,depth,strength,low,high=115,.00027,.20,.81,1.08
        elif key in ['lacquer','edge','mail','iron','pewter','steel','blade','wood','leather','grain','Shino','Rings']:scale,depth,strength,low,high=138,.00026,.17,.67,1.33
        else:continue
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        def node(what,x,y):
            ob=m.node_tree.nodes.new('ShaderNode'+what)
            ob.location=(x,y)
            return ob
        link=m.node_tree.links.new
        coord=node('TexCoord',-1020,20)
        grain=node('TexNoise',-800,0); grain.inputs['Scale'].default_value=scale
        grain.inputs['Detail'].default_value=2.4
        link(coord.outputs['Object'],grain.inputs['Vector'])
        mix=node('MixRGB',-357,300);mix.blend_type='MIX'
        for index,weight in [(1,low),(2,high)]:mix.inputs[index].default_value=[c*weight for c in m.diffuse_color[:3]]+[1.0]
        link(grain.outputs['Fac'],mix.inputs[0]);link(mix.outputs[0],bs.inputs['Base Color'])
        bump=node('Bump',-290,-170);bump.inputs['Distance'].default_value=depth;bump.inputs['Strength'].default_value=strength
        link(grain.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        if key in {'skin','skinLit','skinShade','lowerLip','upperLip'}:
            bs.inputs['Subsurface Weight'].default_value=.089
            bs.inputs['Subsurface Scale'].default_value=.011
        if key in fibre:bs.inputs['Sheen Weight'].default_value=.11
        if key in ('Hakama hemp','Hakama seam'):
            bs.inputs['Sheen Weight'].default_value=.16
            bs.inputs['Sheen Roughness'].default_value=.85
        if key=='lacquer':
            bs.inputs['Coat Weight'].default_value=.14;bs.inputs['Coat Roughness'].default_value=.27
