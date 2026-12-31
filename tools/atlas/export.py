"""Export a standalone, offline resource browser from Last Citadel's own runtime assets."""
import argparse
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
ASSETS = PROJECT / 'src/main/resources/assets/lastcitadel'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def export(dest):
    data = {}
    for folder in ('entity', 'item', 'gui'):
        data[folder] = {
            png.stem: 'data:image/png;base64,' + base64.b64encode(png.read_bytes()).decode('ascii')
            for png in sorted((ASSETS / 'textures' / folder).glob('*.png'))
        }
    data['meshes'] = {p.stem: read(p) for p in sorted((ASSETS / 'figures').glob('*.json'))}
    data['lang'] = read(ASSETS / 'lang/ru_ru.json')
    data['timing'] = {
        file.name.split('.')[0]: read(file)['animation']['frametime']
        for file in sorted((ASSETS / 'textures/item').glob('*_gleam.png.mcmeta'))
    }
    template = (HERE / 'template.html').read_text(encoding='utf-8')
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    page = template.replace('__COUNT__', str(len(data['gui']))).replace('__DATA__', payload)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', nargs='?', type=Path, default=PROJECT / 'build/LastCitadel-Atlas.html')
    export(parser.parse_args().file)
