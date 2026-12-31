"""Rebuild PNGs, atlas, offline catalog and regional indexes.

Requires Pillow and resvg-py.
"""
from base64 import b64encode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
from pathlib import Path
import shutil
from xml.etree import ElementTree as ET

from PIL import Image, ImageChops
from resvg_py import svg_to_bytes

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
REGIONS = '东北 关东 甲信 北陆 东海 近畿 中国地方 四国 九州'.split()
KINDS = ['main', 'variant', 'banner']
TOPICS = [('甲信', 'koshin'), ('关东', 'kanto'), ('北陆', 'hokuriku')]


def label(item):
    return item['clan'] + ('' if item.get('entityType') == 'group' else '家')


def summary(items):
    families = {a['clan'] for a in items if a.get('entityType') != 'group'}
    groups = {a['clan'] for a in items if a.get('entityType') == 'group'}
    return f'{len(items)} designs, {len(families)} families, {len(groups)} groups'

# Game palettes apply only where the record has no documented or suggested colors.
FIELDS = {
    '伊达': '233a47', '最上': '534262', '南部': '284b55', '后北条': '213958',
    '佐竹': '242431', '宇都宫': '963e2d', '千叶': '2b4365', '武田': '992d29',
    '真田': '862719', '上杉': '273c59', '前田': '472d47', '今川': '293c55',
    '织田': '223c5f', '井伊': 'a52e23', '德川': '26433a', '丰臣': '302a2a',
    '浅井': '274951', '足利': '4f3654', '明智': '386785', '六角': '554433',
    '石田': '314842', '毛利': '782825', '尼子': '483f56', '大内': '772220',
    '宇喜多': '3e4b31', '长宗我部': '48436b', '能岛村上': '882e26',
    '岛津': '2d394b', '大友': '295151', '龙造寺': '513d29', '加藤': '252527',
}


def records():
    seen = set()
    for file in sorted(SRC.glob('*/notes.json')):
        for key, item in json.loads(file.read_text('utf-8-sig')).items():
            if key in seen:
                raise ValueError(f'Duplicate id {key}')
            seen.add(key)
            ext = '.png' if key == 'takeda-furinkazan' else '.svg'
            source = file.with_name(key + ext)
            assert source.exists() and item['sources'], key
            if 'ink' not in item:
                gold = item['clan'] in ('伊达','后北条','千叶','前田','丰臣','大友','龙造寺')
                item.update(ink='#ebc983' if gold else '#faf3df', field='#' + FIELDS[item['clan']],
                            colorNote='游戏配色。未指定固定旗色，底色与纹色均可替换。')
            yield dict(id=key, **item, source=source.relative_to(ROOT).as_posix())


def svg_alpha(source):
    text = source.read_text('utf-8-sig')
    _, _, w, h = map(float, ET.fromstring(text).attrib['viewBox'].replace(',', ' ').split())
    size = {'height' if h > w else 'width': 4096 if max(h/w, w/h) > 1.2 else 2560}
    png = svg_to_bytes(svg_string=text, skip_system_fonts=True, **size)
    art = Image.open(BytesIO(png)).convert('RGBA')
    if any(c != (0, 0) for c in art.getextrema()[:3]):
        raise ValueError(f'{source} contains non-black paint')
    return art.getchannel('A')


def fit(mark, size, placement):
    width, height = size
    x, y, w, h = placement
    scale = min(width*w/mark.width, height*h/mark.height)
    mark = mark.resize((round(mark.width*scale), round(mark.height*scale)), Image.Resampling.LANCZOS)
    left = round(width*x - mark.width/2)
    top = round(height*y - mark.height/2)
    assert left >= 0 and top >= 0 and left+mark.width <= width and top+mark.height <= height
    canvas = Image.new('L', size)
    canvas.paste(mark, (left, top))
    return canvas


def tinted(alpha, ink, field=None):
    if field:
        out = Image.new('RGB', alpha.size, field)
        out.paste(ink, (0, 0, *out.size), alpha)
    else:
        out = Image.new('RGBA', alpha.size, ink)
        out.putalpha(alpha)
    return out


def display_image(alpha, item):
    image = tinted(alpha, item['ink'], item['field'])
    if 'upperInk' in item:
        # The Mizoe banner uses vermilion waves over a separate black crest.
        assert item['kind'] == 'banner' and 0 < item['upperLimit'] < 1
        end = round(alpha.height * item['upperLimit'])
        assert alpha.crop((0, end-1, alpha.width, end+1)).getbbox() is None
        box = (0, 0, alpha.width, end)
        image.paste(item['upperInk'], box, alpha.crop(box))
    return image


def export(item):
    key = item['id']
    folder = ROOT / f"{REGIONS.index(item['region'])+1:02d}-{item['region']}" / label(item)
    folder.mkdir(parents=True, exist_ok=True)
    src = ROOT / item['source']
    original = key == 'takeda-furinkazan'
    master = Image.open(src).convert('L') if original else svg_alpha(src)
    mark = master.crop(master.getbbox())
    square = fit(mark, (1024,1024), (.5,.5,.875,.875))

    def write(name, suffix, image):
        path = folder / f'{key}.{suffix}.png'
        if isinstance(image, Path):
            shutil.copyfile(image, path)
        else:
            image.save(path, compress_level=7)
        item[name] = path.relative_to(ROOT).as_posix()

    write('black', 'black', tinted(square, '#000000'))
    write('white', 'white', tinted(square, '#ffffff'))
    layout = square
    if item['kind'] == 'banner':
        layout = master if original else fit(mark, (768,round(768*item['ratio'])), item['placement'])
        write('flagBlack', 'flag-black', tinted(layout, '#000000'))
        write('flagWhite', 'flag-white', tinted(layout, '#ffffff'))
        if 'silverInk' in item:
            write('silver', 'silver', tinted(layout, item['silverInk'], item['field']))
    item['colorSize'] = list(layout.size)
    if original:
        texture = ROOT.parent / 'models/markers/takeda-furinkazan/flag_texture.png'
        if texture.exists():
            write('color', 'color', texture)
        else:
            # A standalone copy already has the original textured flag in the family folder.
            item['color'] = (folder / f'{key}.color.png').relative_to(ROOT).as_posix()
    else:
        write('color', 'color', display_image(layout, item))
    return item


def validate(item):
    color = Image.open(ROOT / item['color']).convert('RGBA')
    assert color.getchannel('A').getextrema() == (255,255)
    assert list(color.size) == item['colorSize']
    for k, v in [('black','white'), ('flagBlack','flagWhite')]:
        if k == 'flagBlack' and item['kind'] != 'banner':
            continue
        black, white = (Image.open(ROOT / item[name]) for name in (k,v))
        assert black.size == white.size == ((1024,1024) if k == 'black' else color.size)
        assert black.getextrema() == ((0,0),)*3 + ((0,255),)
        assert white.getextrema() == ((255,255),)*3 + ((0,255),)
        a = black.getchannel('A')
        assert ImageChops.difference(a, white.getchannel('A')).getbbox() is None
        x0, y0, x1, y1 = a.getbbox()
        assert 0 < x0 < x1 < a.width and 0 < y0 < y1 < a.height
        if k == 'black':
            assert abs(x0+x1-1024) <= 3 and abs(y0+y1-1024) <= 3
        if black.size == color.size and item['id'] != 'takeda-furinkazan':
            rgb = display_image(a, item)
            assert ImageChops.difference(rgb, color.convert('RGB')).getbbox() is None


def main():
    items = sorted(records(), key=lambda a: (
        REGIONS.index(a['region']), a.get('sortOrder', list(FIELDS).index(a['clan']) if a['clan'] in FIELDS else 999), KINDS.index(a['kind']),
        0 if a['id'] in ('takeda-mukade', 'uesugi-bi') else 1))
    with ThreadPoolExecutor(max_workers=4) as pool:
        items = list(pool.map(export, items))
        list(pool.map(validate, items))
    # Give each sprite its own gutter, including fully transparent white pixels.
    # Preserve existing pixel coordinates. Extend to the right in 8-column
    # strips after 256 cells, keeping height within 8192 pixels.
    packed = sorted(items, key=lambda a: a['source'].startswith('src/hokuriku/'))
    strips = (len(packed)+255)//256
    atlas_width = 2048 << (strips-1).bit_length()
    rows = min(32, (len(packed)+7)//8)
    atlas_height = 1 << (max(2048, rows*256)-1).bit_length()
    atlas = Image.new('L', (atlas_width, atlas_height))
    for index, item in enumerate(packed):
        strip, cell = divmod(index, 256)
        xy = (strip*2048 + cell%8 * 256, cell//8 * 256)
        alpha = Image.open(ROOT/item['white']).getchannel('A')
        atlas.paste(alpha.resize((256,256), Image.Resampling.LANCZOS), xy)
        item['atlasRect'] = [*xy, 256, 256]
        item['atlasSize'] = list(atlas.size)
    tinted(atlas, '#ffffff').save(ROOT/'atlas-white.png', compress_level=7)
    (ROOT/'manifest.json').write_text(json.dumps(items, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    # Embed square masks for local file:// canvas export without network calls.
    for item in items:
        png = (ROOT/item['black']).read_bytes()
        item['maskData'] = 'data:image/png;base64,' + b64encode(png).decode('ascii')
        if 'flagBlack' in item:
            png = (ROOT/item['flagBlack']).read_bytes()
            item['flagData'] = 'data:image/png;base64,' + b64encode(png).decode('ascii')
    data = json.dumps(items, ensure_ascii=False, separators=(',', ':'))
    (ROOT/'catalog.js').write_text('window.KAMON='+data+';\n', encoding='utf8')
    for region, stem in TOPICS:
        subset = [a for a in items if a['region'] == region]
        for item in subset:
            item.pop('maskData', None)
            item.pop('flagData', None)
        (ROOT/(stem+'.json')).write_text(json.dumps(subset, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print(summary(items), Counter(a['kind'] for a in items))


if __name__ == '__main__':
    main()
