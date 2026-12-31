"""Create the packed foil, textile and inlay data before invoking Blender."""
from pathlib import Path
import json
from math import tau
import cv2
import numpy as np
from PIL import Image
from meridian import sections

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
TEX=ROOT/'build'/HERE.name/'finishes'
TEX.mkdir(parents=True,exist_ok=True)
seed=np.random.default_rng(1585)

def save(name,data,small,quality=94,lossless=False):
    pixels=Image.fromarray(np.rint(data).clip(0,255).astype(np.uint8))
    for postfix,im in (('',pixels),('-map',pixels.resize(small,Image.Resampling.LANCZOS))):
        if lossless:im.save(TEX/(name+postfix+'.png'),compress_level=6)
        else:im.save(TEX/(name+postfix+'.jpg'),quality=quality,subsampling=0,optimize=True)

def layout(w,h):
    global x,y
    y,x=np.mgrid[:h,:w].astype('f');x=(x+.5)/w;y=(y+.5)/h

def field(w,h=None):
    h=h or w
    a=seed.standard_normal((h,w),dtype=np.float32)
    return cv2.remap(a,x*w,y*h,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)

def normal(height,amount=1):
    dx=(np.roll(height,1,1)-np.roll(height,-1,1))*.5*amount
    dy=(np.roll(height,-1,0)-np.roll(height,1,0))*.5*amount
    tangent=np.stack([dx,dy,np.ones_like(dx)],axis=2)
    return 127.5+127.5*tangent/np.linalg.norm(tangent,axis=2,keepdims=True)

def leaf():
    # Sheets run along the *arc length*. Refit the number around each parallel
    # so that the squares remain approximately square through the waist.
    layout(2048,2048);tiny=(256,256)
    path,length=sections(False)
    radii,zs,ts=zip(*path)
    bands=round(length/.124)
    lat=(1-y)*bands+.33+.009*field(15,12)+.004*field(167,171)+.0025*field(378)
    which=np.clip(np.floor(lat),0,bands).astype(np.int32)
    r=np.interp((np.arange(bands+1)+.17)/bands,ts,radii)
    count=np.maximum(3,np.rint(r*tau/.122).astype('i'))
    lon=x*count.astype('f')[which]+seed.uniform(0,1,len(count)).astype('f')[which]+.009*field(20,21)+.003*field(114)
    stock=seed.normal(0,1,(bands+1,max(count))).clip(-1.67,1.67).astype('f')
    gold=stock[which,np.floor(lon).astype('i')%count[which]]
    edge=np.minimum(abs(lon-np.rint(lon)),abs(lat-np.rint(lat)))
    seam=np.exp(-(edge/.010)**2);halo=np.exp(-(edge/.033)**2)
    clouds=field(9)*.38+field(27)*.28+field(68)*.29+field(172)*.19
    dust=field(484)*.56+field(1043)*.44+field(2048)*.24
    wrinkle=abs(field(75)+field(146)*.39+field(276)*.15)
    crease=np.exp(-(wrinkle/.142)**2)*(.3+field(31)*.75).clip(0,1)
    pores=((field(975)-1.79)*1.6).clip(0,1)*(.6+.38*field(48)).clip(0,1)
    depth=(field(26)*.6+field(61)*.31+field(128)*.125+field(407)*.035+field(945)*.014+.012*dust
           +seam*.056+halo*.05-.060*crease-.09*pores)
    taper=np.minimum(np.minimum(1-y,y)*24,1)
    t=(3.15*gold+3.45*clouds+2.7*dust-6.75*seam-1.75*halo-19*pores-5*crease)*taper
    warmth=1.5*field(18)+.62*gold+field(63)*1.1
    save('gilt',np.stack([246+.64*t,185+t+warmth,77+1.11*t+1.55*warmth],axis=2),tiny)
    rough=80+(3.6*gold+8*clouds+5.2*dust+17*pores-5*halo+15*crease)*taper
    metal=221+(1.5*gold+4*dust-45*pores-8*crease)*taper
    save('gilt-orm',np.stack([x*0+255,rough,metal],axis=2),tiny,94)
    save('gilt-normal',normal(depth*taper,1.25),tiny,lossless=True)

def textile():
    layout(1024,1024);tiny=(128,128)
    # Faint slubs beneath gilt cloth and minute interrupted longitudinal threads.
    warp=np.sin(tau*279*x+.33*field(76,6));weft=np.sin(tau*237*y+.42*field(8,76))
    fleck=field(672)*.35+field(226,52)*.54+field(312,17)*.4
    weave=warp*.50+weft*.40+warp*weft*.32
    stain=field(15)*.43+field(43)*.38+field(68,11)*.39
    t=5.6*weave+fleck*6+stain*5.3
    save('silk',np.stack([236+.8*t,174+t,64+1.11*t],axis=2),tiny,95)
    save('silk-normal',normal(.079*weave+fleck*.044+stain*.13+.32*field(19,9),1.6),tiny,lossless=True)

def crest():
    # Isolate the five connected shapes and their negative spaces, in local XY.
    src=next((ROOT/'art'/'kamon').glob('*/*/toyotomi-goshichi-kiri.black.png'))
    alpha=np.array(Image.open(src).convert('RGBA'))[:,:,3]
    alpha=cv2.GaussianBlur(alpha,(5,5),.96)
    contours,tree=cv2.findContours((alpha>120).astype('uint8'),cv2.RETR_TREE,cv2.CHAIN_APPROX_SIMPLE)
    tree=tree[0]
    def outline(c,e):
        coords=cv2.approxPolyDP(c,e,True).reshape((-1,2))
        return [[round((int(x)-511.5)/896,7),round((512-int(y))/896,7)] for x,y in coords]
    for e,tag in [(.87,''),(5.1,'-map')]:
        forms=[]
        for i,c in enumerate(contours):
            if tree[i][3]!=-1 or cv2.contourArea(c)<120:continue
            loops=[outline(c,e)]
            for j,hole in enumerate(contours):
                if tree[j][3]==i and cv2.contourArea(hole)>120:
                    row=outline(hole,e)
                    if len(row)>=3:loops.append(row)
            forms.append(loops)
        assert len(forms)==5
        (TEX/('kiri'+tag+'.json')).write_text(json.dumps(forms,separators=(',',':')),encoding='utf8')

if __name__=='__main__':
    crest();leaf();textile();print('Surface maps and kiri contours saved in',TEX)
