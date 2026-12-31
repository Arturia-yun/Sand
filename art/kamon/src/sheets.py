"""Generate labeled preview sheets. Select Chinese fonts with --regular and --bold."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = Path('C:/Windows/Fonts')


def fitted_font(font, text, width):
    left, _, right, _ = font.getbbox(text)
    if right-left <= width:
        return font
    return font.font_variant(size=max(16, int(font.size*width/(right-left))))


def sheet(items, flags, fonts, filename=None, title=None, subtitle=None):
    cols, w, h = (7, 350, 630) if flags else (8, 320, 382)
    height = h * ((len(items)+cols-1)//cols) + 163
    page = Image.new('RGB', (w*cols+100, height), '#f5f1e7')
    draw = ImageDraw.Draw(page)
    title = title or ('战国旗印' if flags else '战国家纹')
    subtitle = subtitle or ('旗面配色与构图' if flags else '主纹与别纹')
    draw.rectangle((0,0,page.width,130), fill='#172e2b')
    draw.text((66,60), title, font=fonts['title'], fill='#f2e6ca', anchor='lm')
    draw.text((page.width-75,62), 'S A N D   /   美术库      ·      '+subtitle,
              font=fonts['sub'], fill='#dfc18a', anchor='rm')
    for i,item in enumerate(items):
        x, y = 50+(i%cols)*w, 150+i//cols*h
        im = Image.open(ROOT/item['color'])
        im.thumbnail((w-55,h-150), Image.Resampling.LANCZOS)
        left, top = x+(w-im.width)//2,y+36
        draw.rectangle((left-1,top-1,left+im.width,top+im.height), fill='#c6bcaa')
        page.paste(im, (left,top))
        label = item['clan'] + ('' if item.get('entityType')=='group' else '家')
        if not flags:
            label = (item['province'] if filename else item['region'])+'  /  '+label
        draw.text((x+w//2,y+h-89),label,font=fitted_font(fonts['label'],label,w-24),fill='#903829',anchor='mm')
        draw.text((x+w//2,y+h-46),item['zh'],font=fitted_font(fonts['caption'],item['zh'],w-24),fill='#182d2b',anchor='mm')
        if i%cols:
            draw.line((x,y+40,x,y+h-35),fill='#d2c9b6')
    page.save(ROOT / (filename or ('flags.png' if flags else 'crests.png')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--regular', default=FONT/'msyh.ttc')
    parser.add_argument('--bold', default=FONT/'msyhbd.ttc')
    args = parser.parse_args()
    fonts = {k:ImageFont.truetype(str(f),pts) for k,f,pts in [
        ('title',args.bold,55),('sub',args.regular,25),('label',args.regular,23),('caption',args.bold,29)]}
    items = json.loads((ROOT/'manifest.json').read_text(encoding='utf8'))
    sheet([a for a in items if a['kind']!='banner'],False,fonts)
    sheet([a for a in items if a['region']=='甲信' and a['kind']!='banner'],False,fonts,
          'koshin.png', '甲信家纹', '甲斐与信浓  ·  国人、一门及家臣')
    sheet([a for a in items if a['region']=='关东' and a['kind']!='banner'],False,fonts,
          'kanto.png', '关东家纹', '关东八国  ·  大名、国人与家臣')
    sheet([a for a in items if a['region']=='北陆' and a['kind']!='banner'],False,fonts,
          'hokuriku.png', '北陆家纹', '北陆七国  ·  大名、国人与家臣')
    sheet([a for a in items if a['region']=='北陆' and a['kind']=='banner'],True,fonts,
          'hokuriku-flags.png', '北陆旗印', '传世旗帜与旗印示意')
    flags = []
    for a in items:
        if a['kind']=='banner':
            flags.append(a)
            if 'silver' in a:
                flags.append(dict(a,color=a['silver'],zh=a['zh']+'·银'))
    sheet(flags,True,fonts)
