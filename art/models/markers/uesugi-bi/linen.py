"""Project ink silhouette, retouched on woven hemp. Run with Python, NumPy, Pillow and OpenCV."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import json

HERE = Path(__file__).resolve().parent
KAMON = HERE.parents[2]/'kamon'/'04-北陆'/'上杉家'
W = 1440
H = round(W * 230/112)
rng = np.random.default_rng(1578)

def noise(w, h):
    grid = rng.standard_normal((h, w), dtype=np.float32)
    return cv2.resize(grid, (W, H), interpolation=cv2.INTER_CUBIC)


def banner():
    a = Image.open(KAMON/'uesugi-bi.flag-black.png').getchannel('A')
    a = a.crop(a.getbbox())
    width, height = round(W*97/112), round(H*132/230)
    layout = Image.new('L', (W,H))
    layout.paste(a.resize((width, height), Image.Resampling.LANCZOS), ((W-width)//2,round(.39*H-height/2)))
    y,x = np.indices((H,W),dtype='f4')
    pigment = cv2.remap(np.asarray(layout), x+noise(116,226)*1.48+noise(480,940)*.67+noise(W,H)*.48,
                        y+noise(100,214)*1.35+noise(460,950)*.76+noise(W,H)*.55,cv2.INTER_LINEAR)/np.float32(255)
    pigment = cv2.GaussianBlur(pigment,(3,3),.56)
    # Each alternating warp is picked up on the next row.
    fx = np.pi*(.419*x+.085*noise(72,41)+.17*noise(9,24))
    fy = np.pi*(.398*y+.096*noise(19,170)+.081*noise(7,39))
    pick = np.cos(fx)*np.cos(fy)
    thread = 2.1*np.cos(2*fx)+1.9*np.cos(2*fy)+5.2*pick + noise(510,18)*1.95+noise(22,970)*1.6
    grain = noise(W,H)*1.75+thread
    fibers = np.maximum(0, noise(455,36)*1.34+noise(140,12)*.5-1.32)
    bleed = 1.9*noise(7,13)+noise(33,66)*1.55+noise(98,209)*1.1
    margin = np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y))
    tint = 3.1*noise(6,12)+1.7*noise(31,65)+.8*noise(110,215) - 13*np.exp(-margin/33)
    # Folded selvedge, a shadow at its join, and a running stitch.
    s = margin-19.4-.7*noise(39,70)
    d = np.where(np.minimum(x,W-1-x)<np.minimum(y,H-1-y),y,x)
    tint -= 6.5*(s<0)+16*np.exp(-s*s/3)-9*np.exp(-(s+2.3)**2/3)
    tint += (7*np.sin(s+5.9)-5)*np.exp(-((s+5.5)/1.75)**2)*(np.sin(d*.64) > -.45)
    ink = 4.2*fibers+bleed+grain*.83+np.maximum(0,noise(169,325)-1.2)*4
    cloth = grain+tint
    out = np.stack([(c+cloth)*(1-pigment)+(b+ink)*pigment for c,b in zip((231,226,210),(33,32,30))],-1)
    im=Image.fromarray(np.clip(out,2,255).astype('u1'))
    im.save(HERE/'flag_texture.png',optimize=True)
    im.resize((432,round(432*230/112)), Image.Resampling.LANCZOS).save(HERE/'flag_proxy.png',optimize=True)


def crest():
    # Trace the project's sparrows. Keep the openwork inside the metal inlay.
    img = Image.open(KAMON/'uesugi-sasa.white.png').getchannel('A')
    contours, hierarchy = cv2.findContours((np.asarray(img)>127).astype('u1'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    cx,cy=img.width/2,img.height/2
    paths=[]
    for i,(_,_,kid,parent) in enumerate(hierarchy[0]):
        if parent>=0 or cv2.contourArea(contours[i])<9: continue
        group=[i]
        while kid>=0:
            group.append(kid)
            kid=hierarchy[0][kid][0]
        def loop(idx):
            pts=cv2.approxPolyDP(contours[idx],1.35,True).reshape(-1,2)
            return [[round(float((x-cx)/448),5),round(float((cy-y)/448),5)] for x,y in pts]
        paths.append([p for idx in group if len(p:=loop(idx))>2])
    (HERE/'sparrows.json').write_text(json.dumps(paths,separators=(',',':')),encoding='utf-8')

if __name__=='__main__':
    crest()
    banner()

