"""Small self-contained repeat textures for the real-time close-up model.

All three surfaces are synthesized here, in metres. The map mesh retains its
flat palette so large ranks of figures require no textures or extra UVs.
"""
import struct, zlib
import numpy as np

PERIOD={0:.072,2:.139,4:.126}


def png(rgb):
    def chunk(tag,body):
        return struct.pack('>I',len(body))+tag+body+struct.pack('>I',zlib.crc32(tag+body))
    h,w=rgb.shape[:2]
    rows=np.uint8(np.clip(rgb*255+.5,0,255))
    raw=b''.join(bytes(1)+line.tobytes() for line in rows)
    return (bytes.fromhex('89504e470d0a1a0a') +
            chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0)) +
            chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b''))


def tiles(kind):
    size=256
    y,x=np.mgrid[:size,:size]/size
    rng=np.random.default_rng(931+kind)
    def field(w,h):
        grid=rng.normal(size=(h,w))
        i=np.int32(x*w);j=np.int32(y*h)
        u,v=x*w-i,y*h-j
        u=u*u*(3-2*u);v=v*v*(3-2*v)
        a=grid[j,i]*(1-u)+grid[j,(i+1)%w]*u
        b=grid[(j+1)%h,i]*(1-u)+grid[(j+1)%h,(i+1)%w]*u
        f=a*(1-v)+b*v
        return (f-f.mean())/f.std()
    fine=field(161,161); coarse=field(6,7)*.68+field(19,19)*.32
    one=np.ones_like(x)
    if kind==0:
        # Paired warp and weft, with occasional slubs and thread drift.
        u=x*48+field(3,5)*.105;v=y*50+field(6,3)*.086
        warp=np.cos(2*np.pi*u); weft=np.cos(2*np.pi*v)
        weave=(warp+weft)*.44+np.cos(np.pi*u)*np.cos(np.pi*v)*.47
        slub=field(124,5)+field(5,110)
        value=.916+weave*.048+fine*.029+slub*.019+coarse*.022
        relief=.163*weave+.038*fine+.035*slub
        rough=.88+.049*coarse-.04*weave+.018*fine
    elif kind==2:
        # Ripples in the undercoat, tiny scuffs and isolated patches of dulling.
        wear=np.clip(field(61,56)*.42+coarse*.51-.9,0,1)
        scratch=np.clip(field(5,227)-1.77,0,1)*np.clip(coarse+.24,0,1)
        value=.908+.023*coarse+.082*wear+.066*scratch+.015*fine
        relief=.075*field(22,25)+.016*fine-.059*wear-.052*scratch
        rough=.735+.045*coarse+.091*wear+.09*scratch+.017*fine
    else:
        fibre=field(93,4)*.68+field(35,3)*.32
        value=.903+.056*fibre+.016*coarse+.011*fine
        relief=.047*fibre+.013*fine
        rough=.825+.047*fibre+.029*coarse
    def slope(a):return (np.roll(relief,1,a)-np.roll(relief,-1,a))*.5
    normal=np.stack((slope(1),slope(0),one),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    return (png(np.stack((value,value,value),axis=2)),png(np.stack((one,rough,one),axis=2)),
            png(normal*.5+.5))


def detail(data,points,normals,kind):
    # Box project at physical scale. Keep a single projection per triangle,
    # including over beveled edges, then re-orthogonalize the smooth tangents.
    a,b,c=points.reshape(-1,3,3).transpose(1,0,2)
    major=np.argmax(np.abs(np.cross(b-a,c-a)),axis=1).repeat(3)
    horizontal=np.array([(0,0,-1),(1,0,0),(1,0,0)],dtype='f')[major]
    vertical=np.array([(0,-1,0),(0,0,1),(0,-1,0)],dtype='f')[major]
    def dot(a,b):return (a*b).sum(axis=1)
    u=dot(points,horizontal);v=dot(points,vertical)
    uv=np.stack((u,v),axis=1)/PERIOD[kind]
    t=np.cross(vertical,normals)
    sign=np.where(dot(t,horizontal)<0,-1,1)
    length=np.linalg.norm(t,axis=1)
    t*=np.expand_dims(sign/np.maximum(length,1.e-7),axis=1)
    t[length<1.e-7]=horizontal[length<1.e-7]
    packed=np.zeros((len(data),32),'u1');packed[:,:20]=data
    packed[:,20:28]=np.ascontiguousarray(uv,dtype='<f4').view('u1').reshape(-1,8)
    packed[:,28:31]=np.round(np.clip(t,-1,1)*127).astype('i1').view('u1')
    packed[:,31]=(sign*127).astype('i1').view('u1')
    return packed

