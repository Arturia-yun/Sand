"""Validate the complete offline asset library without rewriting any files.

Requires Pillow and resvg-py, using the same environment as export.py.
"""
from base64 import b64decode
from collections import Counter
import json
from pathlib import Path
from urllib.parse import urldefrag
from PIL import Image, ImageChops
from export import ROOT, SRC, TOPICS, records, validate, summary


def main():
    manifest=json.loads((ROOT/'manifest.json').read_text('utf-8'))
    notes=list(records())
    assert {a['id'] for a in notes} == {a['id'] for a in manifest}
    expected_records={a['id']:a for a in notes}
    assert len({a['id'] for a in manifest}) == len(manifest)
    catalog=(ROOT/'catalog.js').read_text('utf-8')
    assert catalog.startswith('window.KAMON=') and catalog.endswith(';\n')
    embedded=json.loads(catalog[len('window.KAMON='):-2])
    assert len(embedded) == len(manifest)
    atlas=Image.open(ROOT/'atlas-white.png').convert('RGBA')
    assert atlas.getextrema()[:3] == ((255,255),)*3
    atlas_alpha=atlas.getchannel('A')
    slots=set()
    expected=set()
    for item, local in zip(manifest,embedded):
        assert all(item.get(k)==v for k,v in expected_records[item['id']].items()), ('stale metadata',item['id'])
        validate(item)
        assert item['sources'] and all(u.startswith(('https://','http://')) for u in item['sources'])
        for key in ('source','color','black','white','flagBlack','flagWhite','silver'):
            if key in item:
                assert (ROOT/item[key]).is_file(), (item['id'],key)
                if key!='source':expected.add((ROOT/item[key]).resolve())
        assert item['atlasSize'] == list(atlas.size)
        x,y,w,h=item['atlasRect']
        assert w==h==256 and x>=0 and y>=0 and x+w<=atlas.width and y+h<=atlas.height
        assert (x,y) not in slots and x%256==y%256==0
        slots.add((x,y))
        alpha=Image.open(ROOT/item['white']).getchannel('A').resize((256,256),Image.Resampling.LANCZOS)
        assert ImageChops.difference(alpha,atlas_alpha.crop((x,y,x+w,y+h))).getbbox() is None
        for field,asset in [('maskData','black'),('flagData','flagBlack')]:
            if asset not in item:continue
            prefix='data:image/png;base64,'
            assert local[field].startswith(prefix)
            assert b64decode(local.pop(field)[len(prefix):]) == (ROOT/item[asset]).read_bytes()
        assert local==item, item['id']
        if item['region'] in dict(TOPICS):
            for key in ('province','base','roles','affiliations'):assert item.get(key), (item['id'],key)
            assert item['people'] or item.get('entityType')=='group', item['id']
    actual={p.resolve() for p in ROOT.glob('[0-9][0-9]-*/*/*.png')}
    assert expected==actual, ('unlisted PNGs',actual-expected,'missing PNGs',expected-actual)
    for region,stem in TOPICS:
        subset=json.loads((ROOT/(stem+'.json')).read_text('utf-8'))
        assert subset==[a for a in manifest if a['region']==region]
        additions=json.loads((SRC/stem/'notes.json').read_text('utf-8'))
        assert {p.stem for p in (SRC/stem).glob('*.svg')}==set(additions)
        for key,item in additions.items():
            assert item['colorBasis'] in ('game','reference') and item['evidence'] and item['evidenceNote']
            assert set(item['sourceNotes'])==set(item['sources'])
            assert item['reviewed'] and item['motif']
        pending=json.loads((SRC/stem/'pending.json').read_text('utf-8'))
        assert all(a.get('clan') and a.get('reason') for a in pending)
        if stem=='hokuriku':
            assert {a['province'] for a in subset} == set('越后 佐渡 越中 能登 加贺 越前 若狭'.split())
            families={a['clan'] for a in subset if a.get('entityType')!='group'}
            assert Counter(a['clan'] for a in subset if a['kind']=='main')==Counter(families)
            assert all(a['kind']=='banner' for a in subset if a.get('entityType')=='group')
        if stem in ('kanto','hokuriku'):
            audit=json.loads((SRC/stem/'sources-checked.json').read_text('utf-8'))
            urls={u for a in additions.values() for u in a['sources']}
            assert {a['url'] for a in audit['sources']}==urls
            assert audit['uniquePageCount']==len({urldefrag(u)[0] for u in urls})
            assert all(a.get('status')==200 and a.get('fragmentFound') is not False and 'error' not in a for a in audit['sources'])
        print(f'PASS {region} {summary(subset)}, {len(additions)} new designs')
    print(f'PASS {summary(manifest)}, {len(actual)} PNGs')
    print('PASS alpha, colors, dimensions, atlas, paths, embedded masks, classifications, source records')
    print('Kinds',dict(Counter(a['kind'] for a in manifest)))


if __name__=='__main__':
    main()
