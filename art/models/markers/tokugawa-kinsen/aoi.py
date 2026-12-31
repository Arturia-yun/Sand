"""Prepare the project's triple hollyhock as relief outlines for the chess base."""
from pathlib import Path
import json
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / 'build' / 'tokugawa-kinsen' / 'textures'
SOURCE = ROOT / 'art/kamon/05-东海/德川家/tokugawa-aoi.black.png'


def contours():
    # Use one half of the upper leaf. Mirroring it and turning it three times in
    # the model preserves the symmetry, including on the small face medallion.
    alpha = np.array(Image.open(SOURCE).getchannel('A'))
    height, width = alpha.shape
    assert (width, height) == (1024, 1024)
    factor = 6
    crop = cv2.resize(alpha[105:520, 260:512], None, fx=factor, fy=factor, interpolation=cv2.INTER_CUBIC)
    loops, _ = cv2.findContours((crop >= 128).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    paths = [c for c in loops if cv2.contourArea(c) > 100*factor**2
             and np.min(c[:,:,1]) > 40*factor and np.min(c[:,:,0]) > 12*factor
             and np.max(c[:,:,1]) < len(crop)-1]
    assert len(paths) == 12, [cv2.boundingRect(c) for c in paths]
    result = {}
    for style, error in [('full', .47), ('map', 2.4)]:
        parts = []
        for c in paths:
            pts = cv2.approxPolyDP(c, factor*error, True).reshape(-1,2)
            # The crest occupies a circle with a 448 px radius in the PNG.
            xy = ((pts+.5)/factor + [260-512,105-512]) * [1/448,-1/448]
            parts.append(xy.round(7).tolist())
        result[style] = parts
    return result


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True, parents=True)
    shapes = contours()
    (OUT / 'aoi.json').write_text(json.dumps(shapes, separators=(',', ':')), encoding='utf-8')
    print('Aoi outlines', {k:sum(map(len, v)) for k,v in shapes.items()})
