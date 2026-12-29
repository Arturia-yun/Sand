"""Validate the complete offline asset library without rewriting any files.

Requires Pillow and resvg-py, using the same environment as export.py.
"""
from base64 import b64decode
from collections import Counter
import json
from pathlib import Path
from PIL import Image, ImageChops
from export import ROOT, SRC, records, validate


def main():
    manifest=json.loads((ROOT/'manifest.json').read_text('utf-8'))
    notes=list(records())
    assert {a['id'] for a in notes} == {a['id'] for a in manifest}
    assert len({a['id'] for a in manifest}) == len(manifest)
    catalog=(ROOT/'catalog.js').read_text('utf-8')
    assert catalog.startswith('window.KAMON=') and catalog.endswith(';\n')
    embedded=json.loads(catalog[len('window.KAMON='):-2])
    assert len(embedded) == len(manifest)
    atlas=Image.open(ROOT/'atlas-white.png').convert('RGBA')
    assert atlas.getextrema()[:3] == ((255,255),)*3
    expected=set()
    for item, local in zip(manifest,embedded):
        validate(item)
        assert item['sources'] and all(u.startswith(('https://','http://')) for u in item['sources'])
        for key in ('source','color','black','white','flagBlack','flagWhite','silver'):
            if key in item:
                assert (ROOT/item[key]).is_file(), (item['id'],key)
                if key!='source':expected.add((ROOT/item[key]).resolve())
        assert item['atlasSize'] == list(atlas.size)
        x,y,w,h=item['atlasRect']
        assert w==h==256 and x>=0 and y>=0 and x+w<=atlas.width and y+h<=atlas.height
        alpha=Image.open(ROOT/item['white']).getchannel('A').resize((256,256),Image.Resampling.LANCZOS)
        assert ImageChops.difference(alpha,atlas.getchannel('A').crop((x,y,x+w,y+h))).getbbox() is None
        for field,asset in [('maskData','black'),('flagData','flagBlack')]:
            if asset not in item:continue
            prefix='data:image/png;base64,'
            assert local[field].startswith(prefix)
            assert b64decode(local.pop(field)[len(prefix):]) == (ROOT/item[asset]).read_bytes()
        assert local==item, item['id']
        if item['region']=='甲信':
            for key in ('province','base','roles','affiliations','people'):assert item.get(key), (item['id'],key)
    actual={p.resolve() for p in ROOT.glob('[0-9][0-9]-*/*/*.png')}
    assert expected==actual, ('unlisted PNGs',actual-expected,'missing PNGs',expected-actual)
    subset=json.loads((ROOT/'koshin.json').read_text('utf-8'))
    assert subset==[a for a in manifest if a['region']=='甲信']
    additions=json.loads((SRC/'koshin/notes.json').read_text('utf-8'))
    assert {p.stem for p in (SRC/'koshin').glob('*.svg')}==set(additions)
    for key,item in additions.items():
        assert item['colorBasis']=='game' and item['evidence'] and item['evidenceNote']
        assert set(item['sourceNotes'])==set(item['sources'])
        assert item['reviewed'] and item['motif']
    pending=json.loads((SRC/'koshin/pending.json').read_text('utf-8'))
    assert all(a.get('clan') and a.get('reason') for a in pending)
    print(f'PASS {len(manifest)} designs, {len({a["clan"] for a in manifest})} families, {len(actual)} PNGs')
    print(f'PASS Koshin {len(subset)} designs, {len({a["clan"] for a in subset})} families, {len(additions)} new designs')
    print('PASS alpha, colors, dimensions, atlas, paths, embedded masks, classifications, source records')
    print('Kinds',dict(Counter(a['kind'] for a in manifest)))


if __name__=='__main__':
    main()
