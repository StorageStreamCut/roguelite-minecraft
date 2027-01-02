"""Restore reviewed Markdown only, without installers or global config changes."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    'blockbench': ('jasonjgardner/blockbench-mcp-project', 'skills/'),
    'rig': ('TheAstrayDev/rig-motion-skill', ''),
    'minecraft': ('Jahrome907/minecraft-agent-skills', '.agents/skills/'),
    'blender': ('calebrisc/blender-modeler', ''),
}

for path, sha, digest in json.loads(Path(__file__).with_name('skills.lock.json').read_bytes()):
    target = ROOT / path
    rel = target.resolve().relative_to(ROOT / '.opencode/skills')
    name = rel.parts[0].split('-')[0]
    repo, folder = SOURCES[name]
    assert rel.suffix == '.md' and len(sha) == 40
    source = rel.relative_to('blender-modeler') if name == 'blender' else rel
    if target.exists():
        data = target.read_bytes()
    else:
        with urlopen(f'https://raw.githubusercontent.com/{repo}/{sha}/{folder}{source.as_posix()}', timeout=25) as r:
            data = r.read(150000)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Unexpected content: {rel}')
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as f:
            f.write(data)
    print('OK', rel)
