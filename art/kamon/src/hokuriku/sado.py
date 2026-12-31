"""The sixteen individual lozenges in the Sado Honma entry of Kenmon Shokamon."""
from pathlib import Path
import json
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent


def main():
    notes = json.loads((HERE/'notes.json').read_text('utf8'))
    for key, item in notes.items():
        if not key.startswith('sado-'):
            continue
        assert item['motif'] == 'sado-sixteen-eyes'
        # Four by four open squares. Keep the gaps visible at atlas scale.
        eyes = [f'<path transform="translate({x} {y})" fill-rule="evenodd" '
                'd="M-72-72 H72 V72 H-72Z M-17-17 V17 H17 V-17Z"/>'
                for y in range(-255, 256, 170) for x in range(-255, 256, 170)]
        title = escape(item['clan'] + ' · ' + item['name'])
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-500 -500 1000 1000">\n'
               f'<title>{title}</title>\n<g transform="rotate(45)">\n' +
               '\n'.join(eyes) + '\n</g>\n</svg>\n')
        (HERE/(key+'.svg')).write_text(svg, encoding='utf8')


if __name__ == '__main__':
    main()
