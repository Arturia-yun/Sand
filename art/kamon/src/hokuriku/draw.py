"""Rebuild all Hokuriku sources from the local metadata and drawing routines."""
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent


def main():
    sys.dont_write_bytecode = True
    notes = json.loads((HERE / 'notes.json').read_text('utf8'))
    prefixes = {key.split('-', 1)[0] for key in notes}
    for source in sorted(HERE.glob('*.py')):
        if source.stem in prefixes:
            runpy.run_path(str(source), run_name='__main__')
            prefixes.remove(source.stem)
    assert not prefixes, f'Unrecognized drawing prefixes {prefixes}'
    assert {p.stem for p in HERE.glob('*.svg')} == set(notes)
    print('Hokuriku:', len(notes), 'SVGs')


if __name__ == '__main__':
    main()
