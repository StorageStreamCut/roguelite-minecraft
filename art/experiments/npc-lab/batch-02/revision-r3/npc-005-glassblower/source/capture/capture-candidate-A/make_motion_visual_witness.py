"""Selected actual native A PNG witnesses, no image synthesis; derivative contact sheets only."""
from pathlib import Path
import json,csv,hashlib,shutil
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];assert prefix=='Vesna-R3-A-7ee65658-'
out=D/'motion-visual-witness';assert not out.exists();out.mkdir()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
plans={
'locomotion':[
 ('path-main-1x','start',2.1),('path-main-1x','walk',3.025),('path-main-1x','brake',6.4375),('path-main-1x','turn',7.8625),
 ('path-opposite-1x','other turn',7.8625),('path-opposite-025x','marked endpoint',9.25),('feet-walk-025x','heel',2.45),('feet-walk-025x','toe',3.0),
 ('feet-brake-turn-main-025x','brake close',6.4375),('feet-brake-turn-main-025x','minimum footwear',7.8625),('feet-brake-turn-main-025x','former sole worst',8.508333333),('feet-brake-turn-opposite-025x','opposite worst',7.8625)],
'work-actual-1x':[
 ('glass-detail-1x','raise glass',10.65),('glass-detail-1x','inspect primary',11.45),('glass-detail-1x','inspect secondary',12.35),('glass-detail-1x','clear face',12.625),
 ('pipe-wide-1x','prepare whole pipe',14.25),('pipe-wide-1x','raise complete pipe',14.85),('pipe-detail-1x','lip minimum',15.791666667),('pipe-detail-1x','breath',15.86),('pipe-detail-1x','rim plane',16.0),('pipe-detail-1x','roll',16.35),('pipe-detail-1x','nose clear',16.47916667),('pipe-wide-1x','release whole pipe',17.9)],
'work-actual-025x':[
 ('glass-detail-025x','raise glass',10.65),('glass-detail-025x','inspect primary',11.45),('glass-detail-025x','inspect secondary',12.35),('glass-detail-025x','clear face',12.625),
 ('pipe-wide-025x','prepare whole pipe',14.25),('pipe-wide-025x','raise complete pipe',14.85),('pipe-detail-025x','lip minimum',15.791666667),('pipe-detail-025x','breath',15.86),('pipe-detail-025x','rim plane',16.0),('pipe-detail-025x','roll',16.35),('pipe-detail-025x','nose clear',16.47916667),('pipe-wide-025x','release whole pipe',17.9)]}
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
