"""Build an original, tileable gold-on-silk surface. Usage: python leaf.py"""
from pathlib import Path
import math
import numpy as np
import cv2
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / 'build' / 'tokugawa-kinsen' / 'textures'
OUT.mkdir(exist_ok=True, parents=True)
N = 1536
rng = np.random.default_rng(1616)
y, x = np.mgrid[:N, :N].astype('f') / N
pi2 = 2 * math.pi

def noise(w, h=None):
    a = rng.normal(size=(h or w, w)).astype('f')
    return cv2.remap(a, x*w, y*(h or w), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)

def image(name, a):
    data = Image.fromarray(np.clip(np.rint(a),0,255).astype('uint8'))
    for suffix, n in [('',N), ('-map',256)]:
        im = data if n == N else data.resize((n,n), Image.Resampling.LANCZOS)
        if 'normal' in name:
            im.save(OUT/(name+suffix+'.png'), compress_level=5)
        else:
            im.save(OUT/(name+suffix+'.jpg'), quality=92, subsampling=0, optimize=True)

# Overlapping leaf edges. Each course has a slightly different start and tone.
bleed = noise(9)*.005 + noise(58)*.004 + noise(197)*.003
v = y*10 + bleed + .104
course = np.floor(v).astype('i') % 10
u = x*10 + rng.uniform(-.5,.5,size=10).astype('f')[course] + noise(14)*.01 + noise(154)*.004
sheet = np.clip(rng.normal(size=(10,10)).astype('f'),-1.65,1.8)[course, np.floor(u).astype('i')%10]
dist = np.minimum(abs(u - np.round(u)), abs(v - np.round(v)))
lip = np.exp(-np.square(dist/.011))
wax = np.exp(-np.square(dist/.039))
flow = noise(13)*.47 + noise(29)*.29 + noise(80)*.235 + noise(205)*.135
fine = noise(441)*.66 + noise(766)*.37 + noise(1536)*.205
pore = np.clip((noise(587)-1.67)*1.15,0,1) * np.clip(.68+flow*.48,0,1)
vein = np.abs(noise(61)+.24*noise(88)+.10*noise(221))
creases = np.exp(-np.square(vein/.125))*np.clip(.60+.5*noise(26),0,1)
warp = np.sin(pi2*562*x + .6*noise(60,19))
weft = np.sin(pi2*477*y + .4*noise(14,61))
yarn = .45*warp + .46*weft + .26*warp*weft
# Mottling is largely in reflectance and normals. No external photographs.
d = 2.25*sheet + 2.9*flow + 3.3*fine - 12*pore - 5.0*lip - 1.85*wax - 2.6*creases + 1.21*yarn
warm = noise(6)*2.3 + .81*sheet + noise(52)*1.2
image('leaf', np.stack([239 + .83*d, 184 + d + warm, 85 + d*1.16 + warm],axis=-1))
rough = 105 + 5*sheet + 9*flow + 10*fine + 25*pore + 6*lip - 7*wax + 4*yarn + 12*creases
metal = 195 + 3.5*sheet + 5.8*fine - 57*pore - 12*creases + 6*wax
image('finish', np.stack([np.full_like(x,255),rough,metal],axis=-1))
relief = (noise(12)*.83 + noise(33)*.61 + noise(120)*.24 + noise(297)*.10
          + fine*.083 + yarn*.047 + lip*.165 + wax*.085 - pore*.157 - creases*.14)
du = (np.roll(relief,-1,1)-np.roll(relief,1,1)) * .5
dv = (np.roll(relief,-1,0)-np.roll(relief,1,0)) * .5
normal = np.stack([-du,dv,np.ones_like(du)],axis=-1)
normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
image('normal', (normal+1)*127.5)
print('Gold leaf maps written to',OUT)
