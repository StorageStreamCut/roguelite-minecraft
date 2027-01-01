"""Build the standalone 1.1 resource pack. Version 1.0 provides the unchanged district textures."""
import argparse
import hashlib
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'world/LastCitadel-BR02-Streets/resources.zip'
ORIGINAL = 'e2d0f99867ca38f9a93c789372b7e5e5119be060f392e63460f47b903f47d1e3'


def build(path):
    if hashlib.sha256(BASE.read_bytes()).hexdigest() != ORIGINAL:
        raise ValueError('Expected the original district pack at d184b22')
    with zipfile.ZipFile(BASE) as old:
        files = {name: old.read(name) for name in old.namelist()}
    for src in (HERE/'pack').rglob('*'):
        if src.is_file() and src.suffix in ('.png', '.json', '.mcmeta', '.txt'):
            files[src.relative_to(HERE/'pack').as_posix()] = src.read_bytes()
    with zipfile.ZipFile(HERE/'shaderpacks/LastCitadel-GreyNoon-0.2.zip') as archive:
        files.update({name: archive.read(name) for name in ('LICENSE', 'COPYING')})
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, 'x') as out:
        for name, data in sorted(files.items()):
            item = zipfile.ZipInfo(name, date_time=(2027, 1, 1, 0, 0, 0))
            item.create_system = 3
            out.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)
    print(path, len(files), hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path, help='A new ZIP, outside the source tree')
    build(cli.parse_args().out)
