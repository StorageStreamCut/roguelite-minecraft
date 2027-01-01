"""Bundle the local Minecraft review (no web server, external assets or third-party scripts)."""
from pathlib import Path
import base64
import json
import sys

here = Path(__file__).resolve().parent
views = here.parents[2]/'art/knell/views'
cameras = {}
frames = {}
for session in ('join', 'turn'):
    for row in (views/(session+'.shots')).read_text(encoding='utf-8').splitlines():
        if not row.strip() or row.startswith('#'):
            continue
        key, *args = row.split()
        photo = here/'frames'/(key+'.webp')
        if photo.is_file():
            cameras[key] = [float(v) if '.' in v else int(v) for v in args]
            frames[key] = 'data:image/webp;base64,'+base64.b64encode(photo.read_bytes()).decode()

doc = (here/'index.html').read_text(encoding='utf-8')
style = (here/'album.css').read_text(encoding='utf-8')
js = (here/'album.js').read_text(encoding='utf-8')
camera_js = 'const cameras = '+json.dumps(cameras, separators=(',', ':'))+';\n'
(here/'cameras.js').write_text(camera_js, encoding='utf-8', newline='\n')
js = js.replace('const embeddedFrames = {};', 'const embeddedFrames = '+json.dumps(frames)+';')
doc = doc.replace('<link rel="stylesheet" href="album.css">', '<style>\n'+style+'</style>')
doc = doc.replace('<script src="cameras.js"></script>', '<script>'+camera_js+'</script>')
doc = doc.replace('<script src="album.js"></script>', '<script>\n'+js+'</script>')
out = Path(sys.argv[1])
out.write_text(doc, encoding='utf-8', newline='\n')
print(f'{len(frames)} frames in {out} ({out.stat().st_size} bytes)')
