"""Selected actual native A PNG witnesses, no image synthesis; derivative contact sheets only."""
from pathlib import Path
import json,csv,hashlib,shutil
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];assert prefix.startswith('Ada-R3-A-')
out=D/'motion-visual-witness';assert not out.exists();out.mkdir()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
plans={
'locomotion':[
 ('path-main-1x','start',2.4),('path-main-1x','walk',3.983333333),('path-main-1x','brake',7.75),('path-main-1x','turn',9.3875),
 ('path-opposite-1x','other turn',9.3875),('path-opposite-025x','marked endpoint',10.95),('feet-walk-025x','heel',3.0),('feet-walk-025x','toe',3.8),
 ('feet-brake-turn-main-025x','brake close',7.75),('feet-brake-turn-main-025x','old sole worst',9.3875),('feet-brake-turn-main-025x','turn middle',9.866666667),('feet-brake-turn-opposite-025x','opposite worst',9.3875)],
'work-actual-1x':[
 ('comb-detail-1x','raise comb',12.15),('comb-detail-1x','inspect surface',12.75),('comb-detail-1x','edge-on',13.33),('comb-detail-1x','clear veil',14.7),
 ('smoker-wide-1x','aim before',17.0),('smoker-wide-1x','aim first push',17.77),('pump-detail-1x','board open',17.0),('pump-detail-1x','first push',17.77),('pump-detail-1x','released',18.36),('pump-detail-1x','second push',18.86),('pump-detail-1x','reopened',19.55),('smoker-wide-1x','release smoker',20.5)],
'work-actual-025x':[
 ('comb-detail-025x','raise comb',12.15),('comb-detail-025x','inspect surface',12.75),('comb-detail-025x','edge-on',13.33),('comb-detail-025x','clear veil',14.7),
 ('smoker-wide-025x','aim before',17.0),('smoker-wide-025x','aim first push',17.77),('pump-detail-025x','board open',17.0),('pump-detail-025x','first push',17.77),('pump-detail-025x','released',18.36),('pump-detail-025x','second push',18.86),('pump-detail-025x','reopened',19.55),('smoker-wide-025x','release smoker',20.5)]}
result={}
for name,plan in plans.items():
 cols=4;w,h=400,248;sheet=Image.new('RGB',(cols*w,((len(plan)+cols-1)//cols)*h),'#20262b');draw=ImageDraw.Draw(sheet);idx=[]
 for i,(label,phase,t) in enumerate(plan):
  e=R/'evidence'/(prefix+label);rows=list(csv.DictReader((e/'frames.csv').open()));identity=json.loads((e/'identity.json').read_text('utf8'));assert identity['sourceBlendSHA256']==rec['sourceBlendSHA256']
  f=min(rows,key=lambda a:abs(float(a['source_sec'])-t));p=e/(f['frame'].zfill(5)+'.png');im=Image.open(p).convert('RGB');im.thumbnail((w,h-24))
  x=i%cols*w;y=i//cols*h;sheet.paste(im,(x,y+24));draw.text((x+3,y+3),f'{phase} | {float(f["source_sec"]):.4f}s | {label}',fill='white')
  idx.append(dict(phase=phase,take=e.name,target=t,actual=float(f['source_sec']),frame=p.name,sha256=sha(p)))
 p=out/(name+'.jpg');sheet.save(p,quality=94)
 result[name]={'sheet':p.name,'sheetSHA256':sha(p),'frames':idx}
p=out/'index.json';p.write_text(json.dumps({'scope':'selected actual native PNGs only; chronological stills derivative; exact individual raw PNG hashes stored; actual timed VFR videos separate','asset':rec['asset'],'sheets':result},indent=2),'utf8')
print(p,sha(p))
