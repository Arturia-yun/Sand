"""Create the viewing plate from the unmodified transparent Blender renders."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shots import SHOTS

P=Path(__file__).resolve().parent/'renders'

def paper(w,h,light,dark,origin=(.5,.46),grain=1.7):
    y,x=np.ogrid[0:h,0:w];x=(x/w-origin[0]);y=(y/h-origin[1]);rad=np.sqrt((.91*x)**2+(.82*y)**2)
    shade=np.clip(rad*1.48,0,1)[:,:,None]
    lit=np.float32(light)*(1-shade)+np.float32(dark)*shade
    rng=np.random.default_rng(1411)
    lit+=rng.normal(0,grain,(h,w,1))
    return Image.fromarray(np.uint8(np.clip(lit,0,255)))

def text(draw,pt,s,font,size,ink,spacing=0,weight=500):
    regular=Path('C:/Windows/Fonts')
    face=ImageFont.truetype(str(regular/font),size)
    if font.startswith('Noto'):face.set_variation_by_axes([weight])
    x,y=pt
    for t in s:
        draw.text((x,y),t,font=face,fill=ink,anchor='lt')
        x+=draw.textlength(t,font=face)+spacing

def ground(page,shot,image,x=0,y=0):
    # Project the bottom of the turned foot through the same orthographic
    # camera as the render. Shadows exist only on the paper, never on the PNG.
    yaw,alt,w,h,(tx,ty,tz),size=SHOTS[shot]
    a,b=math.radians(yaw),math.radians(alt)
    px=max(image.size)/size
    u=x+image.width/2-px*(tx*math.cos(a)+ty*math.sin(a))
    v=y+image.height/2+px*(tz*math.cos(b)-(tx*math.sin(a)-ty*math.cos(a))*math.sin(b))
    r=.687*px
    t=r*math.sin(b)
    shade=Image.new('RGB',page.size,(30,28,25))
    for dx,dy,spread,alpha,blur in [(.073,.015,1.04,73,.092),(.021,.003,1.006,102,.038),(.001,0,1.006,173,.009)]:
        mask=Image.new('L',page.size)
        rx=r*spread;ry=max(t*spread,px*.003)
        xc=u+dx*px;yc=v-dy*px
        ImageDraw.Draw(mask).ellipse((xc-rx,yc-ry,xc+rx,yc+ry),fill=alpha)
        page.paste(shade,mask=mask.filter(ImageFilter.GaussianBlur(px*blur)))
    page.paste(image,(x,y),image)

def plate():
    w,h=2100,1552;left=1100
    board=paper(w,h,(48,53,53),(26,32,34))
    page=paper(left,h,(202,201,187),(134,147,148),(.365,.54))
    hero=Image.open(P/'hero.png');hero.thumbnail((left,h+1),Image.Resampling.LANCZOS)
    ground(page,'hero',hero,40,0)
    d=ImageDraw.Draw(page)
    text(d,(492,1088),'德川家康','NotoSerifSC-VF.ttf',26,'#403d35',8,590)
    d.line((680,1100,776,1100),fill='#726647',width=2)
    text(d,(487,1144),'金扇马印','NotoSerifSC-VF.ttf',79,'#222821',10,575)
    text(d,(492,1269),'TOKUGAWA   /   KINSEN','georgia.ttf',17,'#3a403b',4)
    board.paste(page,(0,0))
    a=Image.open(P/'gilding.png');a=a.resize((1128,707),Image.Resampling.LANCZOS)
    top=paper(995,704,(92,103,105),(43,54,62))
    top.paste(a,(-65,-2),a);board.paste(top,(1105,0))
    base=Image.open(P/'base.png')
    bottom=paper(995,843,(189,192,182),(102,119,122),(.465,.52))
    base=base.resize((1092,703),Image.Resampling.LANCZOS)
    # The shaft continues to the top edge of the lower panel.
    ground(bottom,'base',base,-48,0)
    board.paste(bottom,(1105,709))
    board.save(P/'study.jpg',quality=95,subsampling=0)
    board.thumbnail((1330,1010),Image.Resampling.LANCZOS);board.save(P/'preview.jpg',quality=94,subsampling=0)

if __name__=='__main__':
    plate()
    for shot in ['hero','fan','reverse','high','front','hinge','base','badge','socket']:
        im=Image.open(P/(shot+'.png'));im.thumbnail((1230,1490),Image.Resampling.LANCZOS)
        bg=paper(im.width,im.height,(193,194,178),(100,116,119),(.41,.57),1.41)
        if shot in ('hero','high','front','base','badge'):ground(bg,shot,im)
        else:bg.paste(im,(0,0),im)
        bg.save(P/(shot+'-preview.jpg'),quality=93,subsampling=0)
