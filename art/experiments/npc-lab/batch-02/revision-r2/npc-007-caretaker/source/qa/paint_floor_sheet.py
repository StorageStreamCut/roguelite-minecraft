from pathlib import Path
from PIL import Image,ImageDraw
import json,sys
p=Path(sys.argv[1]);q=json.load(open(p/'moments.json'));ts=q['local_times_s'];cols=4;rows=(len(ts)+cols-1)//cols;iv=Image.new('RGB',(960,rows*197),(26,35,38));dr=ImageDraw.Draw(iv)
for i,t in enumerate(ts):
 im=Image.open(p/f'floor-{i:02}.jpg');im.thumbnail((236,163));x=(i%cols)*240;y=(i//cols)*197;iv.paste(im,(x,y));dr.text((x+5,y+165),f'{t:.2f} s  /  sweep_stone',fill='#dbca89')
iv.save(p/'real-floor-contact.webp',quality=91);iv.thumbnail((580,340));iv.save(p/'floor-small.jpg',quality=86)
