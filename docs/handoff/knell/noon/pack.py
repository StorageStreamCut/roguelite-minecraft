"""Write a self-contained comparison that also works offline on a tester's computer."""
from pathlib import Path
import base64
import json
import sys

HERE = Path(__file__).resolve().parent
assets = {path.name: 'data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
          for path in sorted((HERE/'frames').glob('*.webp'))}
expected = {f'{scene}-{view}-{side}.webp' for scene in ('market', 'cloth', 'arch')
            for view in ('plain','shader') for side in ('before','after')}
if set(assets) != expected:
    raise ValueError(f'Check frames: {set(assets) ^ expected}')
data = (HERE/'index.html').read_text(encoding='utf-8')
style = (HERE/'compare.css').read_text(encoding='utf-8')
code = (HERE/'compare.js').read_text(encoding='utf-8')
code = code.replace('const embedded = {};', 'const embedded = '+json.dumps(assets, separators=(',', ':'))+';')
data = data.replace('<link rel="stylesheet" href="compare.css">', '<style>\n'+style+'</style>')
data = data.replace('<script src="compare.js"></script>', '<script>\n'+code+'</script>')
out = Path(sys.argv[1])
if out.resolve() == HERE/'index.html':
    raise ValueError('Choose a separate output file')
out.write_text(data, encoding='utf-8', newline='\n')
print(f'{len(assets)} shots in {out} ({out.stat().st_size} bytes)')
