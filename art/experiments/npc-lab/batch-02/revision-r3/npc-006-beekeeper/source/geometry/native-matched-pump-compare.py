import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3');g=q/'scratch/ada-R3-recovery-20270102/geometry';m=g.parent/'motion'
a=json.loads((m/'capture-baseline/target-index.json').read_text(encoding='utf-8-sig'));b=json.loads((m/'capture-candidate-A/target-index.json').read_text(encoding='utf-8-sig'));a={r['take'].split('d26ff060-')[1]:r for r in a['targets']};b={r['take'].split('c2ed94b4-')[1]:r for r in b['targets']}
for view,roi in [('ada-pump',(460,80,745,300)),('ada-pump-alt',(630,90,870,300))]:
 names=['pump-first-maximum-'+view,'pump-second-maximum-'+view,'pump-thumb-strongest-'+view,'pump-cuff-contact-'+view]
 w=roi[2]-roi[0];h=roi[3]-roi[1];sh=Image.new('RGB',(4*w,2*(h+20)),(20,25,30));dr=ImageDraw.Draw(sh)
 for j,k in enumerate(names):
  for i,s in enumerate([a,b]):
   r=s[k];p=Path(r['frame']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'];im=Image.open(p).convert('RGB'); sh.paste(im.crop(roi),(j*w,i*(h+20)));dr.text((j*w+2,i*(h+20)+h),f"{'R2' if i==0 else 'A'} t={r['actual']:.6f} {r['sha256'][:8]}",fill='white')
 p=g/('native-matched-pump-'+view+'.png');assert not p.exists();sh.save(p);print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())
