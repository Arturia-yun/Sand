"""Pattern coordinates in metres, following the mesh's actual bent panels."""
from mathutils import Vector as V


def drape(data, rows, closed, first=0, reverse=False):
    """Lay warp along the cut and weft across it. Keep the wrap seam split."""
    uv=data.uv_layers.get('Grain') or data.uv_layers.new(name='Grain',do_init=False)
    n=len(rows[0]); columns=n if closed else n-1
    chart=[]
    # Keep a common spacing through compression folds. Give a little back
    # locally so the weave does not stretch over the outside of a bent joint.
    v=0
    for i,row in enumerate(rows):
        if i:
            steps=sorted((b-a).length for a,b in zip(rows[i-1],row))
            v+=steps[n//2]
        arclength=[0.]
        for j in range(columns):
            arclength.append(arclength[-1]+(row[(j+1)%n]-row[j]).length)
        center=arclength[-1]*.5
        chart.append([(x-center,v) for x in arclength])
    mean=[sum(row[j][0] for row in chart)/len(chart) for j in range(columns+1)]
    for i,row in enumerate(chart):
        for j,(x,y) in enumerate(row):
            chart[i][j]=(.62*mean[j]+.38*x,y)
    for i in range(len(chart)-1):
        for j in range(columns):
            poly=data.polygons[first+i*columns+j]
            q=[chart[i][j],chart[i][j+1],chart[i+1][j+1],chart[i+1][j]]
            if reverse:q.reverse()
            for k,xy in zip(poly.loop_indices,q):uv.data[k].uv=xy


# Nominal tile size, in metres, measured across the physical panels. A finer
# yarn on the head binding and a coarser one on the work trousers and puttees.
SCALES={'cloth':.119,'clothDark':.112,'linen':.096,'Hemp gaiter':.143,
        'Hemp hem':.126,'Earth trouser':.139,'Walnut patch':.122,'Mend':.128,
        'Sash':.132,'Wrist cloth':.102,'Indigo selvage':.114,'tabi':.107,
        'Iron band':.107,'iron':.095,'Old tack':.112,
        'Brown urushi':.188,'Dry lacquer':.206}
IRON={'Iron band','iron','Old tack'}
LACQUER={'Brown urushi','Dry lacquer'}
CLOTH=set(SCALES)-IRON-LACQUER
CORD={'cord','rush','straw','Madder','Faded red','Bast','Bast cord','Sash shadow',
      'Bark seam','Worn fold','Flax stitch','Thread'}
LEATHER={'Oxhide','leather','Raw edge','Worn rim'}
BAMBOO={'Culm','Culm tip','Rind','Husk','Node','Pith','Fibres','Lumen','Septum'}
TWIST={'Madder','Faded red','Bast','Bast cord','cord','Sash shadow','rush','straw'}
CANE={'Culm','Culm tip'}


def family(name):
    if name in IRON:return 'Tetsu'
    if name in LACQUER:return 'Urushi'
    if name in CLOTH:return 'Asa'
    if name in TWIST:return 'Nawa'
    if name in CANE:return 'Take'
    return None


def dress(data,key,offset):
    # Surface lofts have two possible windings. Retain the actual first/last
    # edge instead of projecting through the entire figure in world space.
    if not data.uv_layers.get('Grain'):
        start=data.polygons[0].vertices
        n=max(start)-1
        assert len(start)==4 and n>=2 and len(data.vertices)%n==0, data.name
        rows=[[data.vertices[j].co.copy() for j in range(i,i+n)] for i in range(0,len(data.vertices),n)]
        closed=len(data.polygons)>=n and 0 in data.polygons[n-1].vertices
        drape(data,rows,closed)
        if start[0]!=0 or start[1]!=1:
            # The left and right wrist bindings were mirrored at construction.
            uv=data.uv_layers['Grain']
            for f in data.polygons[:(len(rows)-1)*(n if closed else n-1)]:
                indices=list(f.loop_indices)
                pts=[uv.data[k].uv.copy() for k in indices]
                i,j=divmod(f.index,n if closed else n-1)
                base=i*n+j; nxt=i*n+(j+1)%n
                refs=(base,nxt,nxt+n,base+n)
                for k,v in zip(indices,f.vertices):uv.data[k].uv=pts[refs.index(v)]
    layer=data.uv_layers['Grain']
    # End caps are distinct planar pieces. These charts also give tangent
    # generation a non-zero UV area at the hub of a rivet.
    for poly in data.polygons:
        if len(poly.vertices)<=4:continue
        axes=sorted(range(3),key=lambda i:abs(poly.normal[i]))[:2]
        for idx,vert in zip(poly.loop_indices,poly.vertices):
            p=data.vertices[vert].co
            layer.data[idx].uv=(p[axes[0]],p[axes[1]])
    scale=1/SCALES.get(key,.048)
    if key in TWIST:
        # An integral number of turns closes the texture around the cord.
        # The counter-twist at crossings is part of the swatch.
        for face in data.polygons:
            if len(face.vertices)!=4:continue
            u=(face.index%n)/n
            for k,j in zip(face.loop_indices,(0,1,1,0)):
                layer.data[k].uv=(offset[0]+(u+j/n),offset[1]+layer.data[k].uv[1]/.042)
        return
    if key in CANE:
        from takeyari import AX,TRAIL
        for face in data.polygons:
            u=(face.index%n)/n
            for k,j in zip(face.loop_indices,(0,1,1,0)):
                along=(data.vertices[data.loops[k].vertex_index].co-TRAIL).dot(AX)
                layer.data[k].uv=(u+j/n,along/.427)
        return
    for point in layer.data:
        x,y=point.uv
        point.uv=(scale*x+offset[0],scale*y+offset[1])
