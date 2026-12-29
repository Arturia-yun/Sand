"""Seamless original swatches shared by the editable master and the binary glTF.

Pixels in memory start at the lower left, as in a Blender image. The PNG copy
for glTF is read from the upper left. Colour gains are encoded as sRGB, surface
channels and tangent-space normals are linear data.
"""
import struct
import zlib
import numpy as np


def noise(rng, n, nx, ny):
    # Smooth periodic value noise with independent warp and weft frequencies.
    grid=rng.standard_normal((ny,nx))
    x=np.arange(n)*nx/n; y=np.arange(n)*ny/n
    i=x.astype(int); j=y.astype(int)
    u=x-i; v=y-j
    u=u*u*(3-2*u); v=v*v*(3-2*v)
    rows=grid[:,i]*(1-u)+grid[:,(i+1)%nx]*u
    result=rows[j]*(1-v[:,None])+rows[(j+1)%ny]*v[:,None]
    return (result-result.mean())/max(.001,result.std())


def scratch_field(rng, n, count, angles, lengths, widths):
    marks=np.zeros((n,n))
    for _ in range(count):
        x,y=rng.integers(0,n,2)
        a=rng.normal(0,angles); w=rng.uniform(*widths); l=rng.uniform(*lengths)
        s,c=np.sin(a),np.cos(a)
        h=int(np.ceil(l*abs(s)+4*w+1)); k=int(np.ceil(l*abs(c)+4*w+1))
        dy,dx=np.mgrid[-h:h+1,-k:k+1]
        along=(dx*c+dy*s)/l
        off=dy*c-dx*s+.4*np.sin(4*along+a)
        depth=np.exp(-np.square(off/w))*np.clip(1-along**2,0,1)**.72*rng.uniform(.25,1)
        idx=((dy+y)%n,(dx+x)%n)
        marks[idx]=np.maximum(marks[idx],depth)
    return marks


def channels(dye, rough, metal, height):
    def byte(v):return np.uint8(np.rint(np.clip(v,0,1)*255))
    if dye.ndim==2:dye=np.repeat(dye[:,:,None],3,axis=2)
    color=byte(np.where(dye<=.0031308,12.92*dye,1.055*np.maximum(dye,0)**(1/2.4)-.055))
    roughness=byte(np.stack([np.ones_like(rough),rough,np.broadcast_to(metal,rough.shape)],axis=2))
    def slope(axis):return (np.roll(height,1,axis)-np.roll(height,-1,axis))*.5
    normal=np.stack([slope(1),slope(0),np.ones_like(height)],axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    return {'Color':color,'Surface':roughness,'Normal':byte(normal*.5+.5)}


def hemp():
    n=512
    rng=np.random.default_rng(7531)
    y,x=np.mgrid[0:n,0:n]/n
    # Two families of imperfectly spaced yarns. The higher thread at each
    # crossing changes with the parity of its row and column (plain weave).
    u=64*x+.155*noise(rng,n,10,7)+.056*noise(rng,n,38,9)
    v=56*y+.137*noise(rng,n,7,13)+.058*noise(rng,n,8,39)
    i,j=np.floor(u+.5),np.floor(v+.5)
    dx,dy=u-i,v-j
    long=noise(rng,n,157,27); across=noise(rng,n,21,160)
    a=noise(rng,n,64,6); b=noise(rng,n,7,56)
    thread1=np.clip(1-(dx/(.495+.024*a))**2,0,1)**.6
    thread2=np.clip(1-(dy/(.489+.035*b))**2,0,1)**.6
    # Raised threads with little knots from hand-joined fibres.
    crossing=np.cos(np.pi*u)*np.cos(np.pi*v)
    atop=thread1*(.78+.28*crossing); btop=thread2*(.77-.28*crossing)
    mask=np.clip(.5+(atop-btop)*4,0,1)
    slubs=np.clip(a-1.45,0,1.3)*mask+np.clip(b-1.64,0,1.25)*(1-mask)
    fibre=mask*(.56*long+.44*a)+(1-mask)*(.57*across+.43*b)
    peak=np.maximum(atop,btop)
    flecks=rng.standard_normal((n,n))
    uneven=.031*noise(rng,n,7,6)+.033*noise(rng,n,26,28)
    tint=.748+.51*(peak-peak.mean())+.073*fibre+.108*slubs+uneven+.023*flecks
    height=1.32*(peak-.75)+.071*fibre+.025*flecks+.07*slubs
    rough=.811-.105*(peak-.75)+.027*flecks+.019*fibre
    return channels(tint,rough,0,height)


def forged():
    n=384
    rng=np.random.default_rng(222)
    # Dull blooms and shallow hammer marks run underneath fine polishing lines.
    bloom=noise(rng,n,7,9); scale=noise(rng,n,29,29); broken=noise(rng,n,115,112)
    speck=rng.standard_normal((n,n)); rub=noise(rng,n,7,285)
    pits=np.clip((.82*broken+.42*speck+.28*bloom)-1.55,0,1.6)
    oxide=np.clip(.58*bloom+.41*scale+.18*broken-.61,0,1)
    score=scratch_field(rng,n,200,.154,(5,44),(.24,.81))
    cross=scratch_field(rng,n,57,.988,(3,21),(.31,.92))
    lines=score+.81*cross
    tone=.732+.037*bloom+.031*scale+.036*rub+.022*speck-.24*pits+.33*lines
    tint=np.stack([tone-.067*oxide,tone-.16*oxide,tone-.24*oxide],axis=2)
    rough=np.clip(.376+.026*bloom+.027*scale+.024*rub+.018*broken+.015*speck+.063*oxide-.132*lines+.112*pits,.228,.645)
    metal=.901-.12*oxide-.195*pits+.17*lines
    height=.41*bloom+.117*scale+.034*broken+.016*speck+.017*rub-.214*pits-.196*lines
    return channels(tint,rough,metal,height)


def lacquer():
    n=384
    rng=np.random.default_rng(817)
    resin=noise(rng,n,6,6); rub=noise(rng,n,23,17); skin=noise(rng,n,128,135)
    streak=noise(rng,n,6,91); dust=rng.standard_normal((n,n))
    pins=np.clip(.63*skin+.52*dust+.31*rub-1.87,0,1.35)
    lines=scratch_field(rng,n,103,.32,(3,31),(.24,.61))+.76*scratch_field(rng,n,46,1.1,(4,16),(.29,.84))
    worn=np.clip(.76*resin+.55*rub+.24*skin-1.25,0,1)
    tone=.721+.033*resin+.025*rub+.018*streak+.021*skin-.13*pins+.31*lines
    tint=np.stack([tone+.115*worn,tone+.06*worn,tone+.026*worn],axis=2)
    rough=np.clip(.393+.023*resin+.016*rub+.013*skin+.012*streak+.035*worn+.12*lines+.115*pins,.294,.62)
    height=.124*resin+.065*rub+.024*skin+.014*streak-.12*pins-.129*lines
    return channels(tint,rough,.105,height)


def braid():
    n=128
    rng=np.random.default_rng(881)
    y,x=np.mgrid[0:n,0:n]/n
    twist=3*x-7*y+.023*noise(rng,n,6,8)
    ply=.5+.5*np.cos(2*np.pi*twist)
    fibres=np.cos(2*np.pi*(18*x-25*y+.08*np.sin(2*np.pi*twist)))
    grain=rng.standard_normal((n,n))
    height=.76*(ply**.38)+.073*fibres+.033*grain
    tint=.758+.292*(ply-.5)+.058*fibres+.043*grain
    return channels(tint,.804-.044*ply+.032*grain,0,height)


def culm():
    n=256
    rng=np.random.default_rng(981)
    broad=noise(rng,n,28,3)
    strip=noise(rng,n,171,4)
    fine=noise(rng,n,188,24)
    pores=noise(rng,n,129,146)
    strand=np.clip(strip+.39*fine-1.55,0,1)
    tone=.747+.04*broad+.06*strip+.029*fine+.013*pores-.07*strand
    tint=np.stack([tone+.015*broad,tone,tone-.036*broad],axis=2)
    return channels(tint,.531+.031*strip+.027*pores+.04*strand,0,.036*strip+.022*fine+.024*pores-.055*strand)


def png(pixels):
    # No external texture files or imaging add-ons needed in Blender.
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    h,w,_=pixels.shape
    # A sub filter is helpful on the almost neutral normal and ORM channels.
    delta=pixels[::-1].copy(); delta[:,1:]-=delta[:,:-1].copy()
    body=b''.join(bytes([1])+row.tobytes() for row in delta)
    return (bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
            +chunk(b'IDAT',zlib.compress(body,8))+chunk(b'IEND',b''))


SWATCHES={}


def make_images():
    import bpy
    images={}
    for title,layers in [('Asa',hemp()),('Tetsu',forged()),('Urushi',lacquer()),('Nawa',braid()),('Take',culm())]:
        for channel,pixels in layers.items():
            key=title+' '+channel
            h,w,_=pixels.shape
            im=bpy.data.images.new(key,width=w,height=h,alpha=False,float_buffer=False)
            im.colorspace_settings.name='sRGB' if channel=='Color' else 'Non-Color'
            rgba=np.ones((h,w,4),dtype='f'); rgba[:,:,:3]=pixels.astype('f')/255
            im.pixels.foreach_set(rgba.reshape(-1))
            im.update(); im.pack()
            images[key]=im
            SWATCHES[key]=png(pixels)
    return images
