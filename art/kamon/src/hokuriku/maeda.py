"""Two Maeda branch crests from the Toyama museum's comparative chart."""
from pathlib import Path
import json
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent


def main():
    notes = json.loads((HERE/'notes.json').read_text('utf8'))
    for key, item in notes.items():
        if not key.startswith('maeda-'):
            continue
        if item['motif'] == 'toyama-umebachi':
            # Clove heads expand laterally and end in a little point.
            bud = 'M-10 63 L-25 121 Q-51 135-36 158 Q-13 161 0 184 Q13 161 36 158 Q51 135 25 121 L10 63Z'
        elif item['motif'] == 'daishoji-umebachi':
            bud = 'M-10 62 C-14 96-44 126-41 151 C-38 201 38 201 41 151 C44 126 14 96 10 62Z'
        else:
            raise ValueError(item['motif'])
        petal = ('<circle cy="-317" r="156"/><path d="M-12-64 L-31-146 H31 L12-64Z"/>'
                 f'<path d="{bud}"/>')
        petals = '\n'.join(f'<g transform="rotate({i*72})">{petal}</g>' for i in range(5))
        title = escape(item['clan'] + ' · ' + item['name'])
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-500 -500 1000 1000">\n'
               f'<title>{title}</title>\n<circle r="49"/>\n{petals}\n</svg>\n')
        (HERE/(key+'.svg')).write_text(svg, encoding='utf8')


if __name__ == '__main__':
    main()
