"""Deterministic lacquer maps. No external image dependencies."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter

HERE=Path(__file__).resolve().parent

def make():
    n=1536;rng=np.random.default_rng(156102)
    def field(k):
        a=rng.integers(0,256,(k,k),dtype=np.uint8)
        return np.asarray(Image.fromarray(a).resize((n,n),Image.Resampling.BICUBIC),dtype='f4')/255-.5
    coarse=field(19);beaten=field(100);grain=field(510)
    fine=rng.normal(0,.11,(n,n)).astype('f4')
    # Small, elongated handling marks stay subdued on the central breast.
    scratches=Image.new('L',(n,n));draw=ImageDraw.Draw(scratches)
    for _ in range(110):
        x=int(rng.integers(0,n));y=int(rng.integers(40,n-40))
        length=int(rng.integers(5,46));dy=int(rng.integers(-5,6))
        draw.line((x,y,x+length,y+dy),fill=int(rng.integers(25,115)),width=1)
    scratches=np.asarray(scratches.filter(ImageFilter.GaussianBlur(.44)),dtype='f4')/255
    yy,xx=np.mgrid[0:n,0:n].astype('f4');v=yy/(n-1)
    edge=np.exp(-((v-.018)/.017)**2)+np.exp(-((v-.985)/.017)**2)
    variation=1+.22*coarse+.1*beaten+.042*grain+.018*fine
    rgb=np.array([29.,33.,36.])[None,None,:]*variation[:,:,None]
    rgb+=scratches[:,:,None]*np.array([14,13,11])
    rgb+=edge[:,:,None]*np.array([9.,7.5,5.])
    Image.fromarray(np.uint8(np.clip(rgb,0,255))).save(HERE/'cuirass_color.png',optimize=True)
    rough=np.clip(.35+.12*coarse+.075*beaten+.045*grain+.032*fine+.1*scratches-.055*edge,.23,.49)
    # glTF occlusion-roughness-metallic layout. The red channel is unused.
    orm=np.zeros((n,n,3),dtype='u1');orm[:,:,0]=255;orm[:,:,1]=np.uint8(rough*255);orm[:,:,2]=56
    Image.fromarray(orm).save(HERE/'cuirass_orm.png',optimize=True)
    height=beaten*.000095+grain*.000027+fine*.000006-scratches*.000018
    dy,dx=np.gradient(height)
    # Approximate unwrapped half-cuirass dimensions in metres.
    nx=-dx*n/.60;ny=dy*n/.4;nz=np.ones_like(nx)
    normal=np.stack((nx,ny,nz),axis=2);normal/=np.linalg.norm(normal,axis=2)[:,:,None]
    normal=np.uint8(np.clip((normal*.5+.5)*255,0,255))
    Image.fromarray(normal).save(HERE/'cuirass_normal.png',optimize=True)
    normal[:,:,1]=255-normal[:,:,1]
    Image.fromarray(normal).save(HERE/'cuirass_normal_glb.png',optimize=True)
    for name in ('color','orm','normal_glb'):
        im=Image.open(HERE/('cuirass_'+name+'.png'))
        im.resize((384,384),Image.Resampling.LANCZOS).save(HERE/('cuirass_'+name+'_proxy.png'),optimize=True)
    print('Created lacquer colour, roughness/metallic and normal maps',flush=True)

if __name__=='__main__':make()
