from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent/'motion-visual-witness'
for p in D.glob('*.jpg'):
 im=Image.open(p);im.thumbnail((1120,700));q=D/(p.stem+'-preview.jpg');im.save(q,quality=82,optimize=True); print(q.name,q.stat().st_size)

