"""One optional dev-only shoot. Reinstall the four actual NBTs in an empty Creative profile."""
import argparse
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from session import HERE, KNELL, KEYS, WORK, desk, prepare

CORE = '332ad64d8eeb845fa62f815e7c89253410d36016'
BASE = 'src/main/java/dev/lastcitadel/'
JAVA = [BASE+p+'.java' for p in ('core/Rules','core/instance/Plans','TidewatchLobby')]
RULES = 'src/main/resources/data/lastcitadel/run/rules.json'
SITTING = 'dev.lastcitadel.gameplay.ApproachSitting.frame(player, {}, root);'


def studio(name, loaders):
    manifest = HERE/'manifest.json'
    rooms = json.loads(manifest.read_text(encoding='utf-8'))['workshop']['placements']
    sources = subprocess.check_output(['git', 'archive', '--format=zip', CORE, *JAVA, RULES], cwd=desk.ROOT)
    prepare(name, [], 'posing/stills', loaders)
    root = WORK/name
    dev = root/'photo/src/dev/java'
    with zipfile.ZipFile(io.BytesIO(sources)) as z:
        for path in JAVA:
            dest = dev/Path(path).relative_to('src/main/java')
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(path))
        (root/'rules.json').write_bytes(z.read(RULES))
    shutil.copyfile(manifest, root/'manifest.json')
    # Hook a temporary copy of the Creative desk. Leave the approved workshop intact.
    code = (KNELL/'editor/KnellDesk.java').read_text(encoding='utf-8')
    for key, arg in [('var shot = SHOTS.get(view);', 'shot.id'), ('if (view == SHOTS.size()) {', '""')]:
        if code.count(key) != 1:
            raise ValueError(f'Check Knell camera hook: {key}')
        code = code.replace(key, key+'\n            '+SITTING.format(arg))
    (dev/'KnellDesk.java').write_text(code, encoding='utf-8')
    if [r['key'] for r in rooms] != KEYS:
        raise ValueError('Check published NBT set')
    commands = [f"place template {r['structure']} "+desk.xyz(tuple(r['min'][k] for k in 'xyz')) for r in rooms]
    (root/'paper.mcfunction').write_text('\n'.join(commands)+'\n', encoding='utf-8')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('session')
    args.add_argument('--loaders', type=Path)
    opt = args.parse_args()
    studio(opt.session, opt.loaders)
