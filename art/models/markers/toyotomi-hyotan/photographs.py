"""Render previews. Run after the hero, mount and plinth images have been rendered."""
from pathlib import Path
from PIL import Image,ImageOps

DIR=Path(__file__).resolve().parent/'renders'

def pic(key):
    with Image.open(DIR/(key+'.png')) as im:return im.convert('RGB')

def save(img,name):
    img.save(DIR/(name+'.jpg'),quality=94,subsampling=0,optimize=True)

if __name__=='__main__':
    hero=pic('hero');small=hero.copy();small.thumbnail((750,1320),Image.Resampling.LANCZOS)
    save(small,'hero-preview')
    # Balanced at mobile width, with the entire silhouette alongside two closeups.
    plate=Image.new('RGB',(2006,1690),'#3d3f3b')
    def add(src,xy,wh):
        plate.paste(ImageOps.fit(src,wh,method=Image.Resampling.LANCZOS),xy)
    add(hero,(0,0),(775,1690));add(pic('mount'),(777,0),(1229,862))
    add(pic('plinth'),(777,864),(1229,826))
    save(plate,'preview')
