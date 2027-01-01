"""Build the B-R01 resource pack. No vanilla, Copper Star or contributor C overrides."""
from argparse import ArgumentParser
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
PACK = 'LastCitadel-BR01-1.0.zip'
TIDE = 'assets/lastcitadel/textures/block/tide'
STATIC = ROOT.parents[1] / 'src/main/resources' / TIDE


def pack():
    source = ROOT / 'pack'
    if json.loads((source / 'pack.mcmeta').read_text(encoding='utf-8'))['pack']['pack_format'] != 34:
        raise ValueError('Expected Java 1.21 / 1.21.1 resource pack format')
    materials = json.loads((ROOT / 'substitutions.json').read_text(encoding='utf-8'))
    names = {key[5:] for key in materials} | {'opal', 'bronzed_iron'}
    items = {'pack.mcmeta': source / 'pack.mcmeta', 'pack.png': ROOT / 'world/LastCitadel-BR01/icon.png'}
    for image in sorted(STATIC.glob('*.png')):
        if image.stem.rstrip('0123456789') in names or image.stem.startswith(
                ('chart_', 'cloth_', 'eclipse_', 'kingdom_', 'dial_')):
            items[TIDE + '/' + image.name] = image
    for meta in sorted((source / TIDE).glob('*.png.mcmeta')):
        path = meta.relative_to(source).as_posix()
        if path[:-7] not in items or not meta.with_suffix('').is_file():
            raise ValueError('Missing static counterpart or animation strip: ' + path)
        items[path] = meta
        items[path[:-7]] = meta.with_suffix('')
    out = io.BytesIO()
    with ZipFile(out, 'w', ZIP_DEFLATED) as z:
        for name, file in items.items():
            z.write(file, name)
    return out.getvalue()


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('folder', type=Path)
    folder = args.parse_args().folder
    folder.mkdir(exist_ok=True, parents=True)
    with (folder / PACK).open('xb') as f:
        f.write(pack())
    print(folder / PACK)
