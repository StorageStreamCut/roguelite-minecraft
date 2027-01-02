import json,sys,hashlib,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
r=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3')
g=r/'scratch/ada-R3-recovery-20270102/geometry'
idx=r/'scratch/ada-R3-recovery-20270102/motion/capture-candidate-A/target-index.json'
d=json.loads(idx.read_text(encoding='utf-8-sig')); prefix='Ada-R3-A-c2ed94b4-'
groups={'feet':('turn-','walk-knee','ankle-'),'arms':('elbow-','wrist-'),'work':('comb-','smoker-','thumb-','pump-','bellows-','inspect-','work-','nozzle-'),'rest':()}
seen=set()
for k,terms in groups.items():
 rows=[x for x in d['targets'] if x['take'] not in seen and (not terms or x['take'][len(prefix):].startswith(terms))]
 for x in rows:seen.add(x['take']); assert hashlib.sha256(Path(x['frame']).read_bytes()).hexdigest()==x['sha256']
 for n in range(0,len(rows),6):
  sel=rows[n:n+6]
  sh=Image.new('RGB',(1260,260*((len(sel)+2)//3)),(27,30,35)); dr=ImageDraw.Draw(sh)
  for j,x in enumerate(sel):
   im=Image.open(x['frame']).convert('RGB'); im.thumbnail((420,355));ox=420*(j%3);oy=260*(j//3);sh.paste(im,(ox+(420-im.width)//2,oy));dr.text((ox+4,oy+236),x['take'][len(prefix):],fill='white');dr.text((ox+4,oy+248),f"t={x['actual']:.6f} {Path(x['frame']).name} {x['sha256'][:8]}",fill='white')
  p=g/f'A-native-target-{k}-{n//6:02d}.jpg'; sh.save(p,quality=95);print(p.name,len(sel))
print('target indexed',len(d['targets']))
