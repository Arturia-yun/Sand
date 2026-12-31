"""A full-length view and two detail photographs from the same Blender file."""
from pathlib import Path
from PIL import Image, ImageOps
root = Path(__file__).resolve().parent / 'renders'
size = (2240, 1600)
edge = 8
canvas = Image.new('RGB', size, '#070e15')

def paste(name, rect, centering=(.5,.5)):
    x,y,w,h = rect
    with Image.open(root/(name+'.png')) as img:
        shot = ImageOps.fit(img.convert('RGB'), (w,h), Image.Resampling.LANCZOS, centering=centering)
        canvas.paste(shot,(x,y))

paste('hero',(0,0,766,1600))
paste('rim',(766+edge,0,1466,875),(.5,.33))
paste('base',(766+edge,875+edge,1466,717),(.5,.74))
canvas.save(root/'preview.jpg', quality=96, subsampling=0, optimize=True)
