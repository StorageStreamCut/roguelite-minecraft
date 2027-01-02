"""LAB-005 exact original R2 native target-only baseline. No final or owner approval."""
from pathlib import Path
import subprocess,sys,json,csv,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];assert prefix=='Vesna-R2-5d0da9de-' and rec['poseSHA256']=='24a81aa6e82723ff8d532551296919ddddab3838b651db5600d78a951d7d0b45'
targets=[
 ('turn-upper-authored',7.85,('feet','vesna-feet-detail','vesna-path')),
 ('turn-upper-export',7.8625,('feet','vesna-feet-detail','vesna-path')),
 ('turn-sole-worst',8.508333333,('feet','vesna-feet-detail','vesna-path')),
 ('turn-approach',7.65,('feet',)),
 ('ankle-walk-r',3.254166667,('feet','vesna-feet-detail')),
 ('knee-walk-r',3.566666667,('front','three')),
 ('knee-walk-l',2.9625,('front','three')),
 ('knee-turn-r-broad',8.966666667,('front','feet')),
 ('knee-turn-l-broad',8.008333333,('front','feet')),
 ('ankle-walk-l',2.65,('feet','vesna-feet-detail')),
 ('ankle-brake',6.4375,('feet','vesna-feet-detail')),
 ('ankle-turn-l',8.295833333,('feet','vesna-feet-detail')),
 ('ankle-turn-r',8.8625,('feet','vesna-feet-detail')),
 ('elbow-inspect-l',13.158333333,('front','back','vesna-glass','vesna-glass-alt')),
 ('elbow-blow-r',17.345833333,('front','back','vesna-pipe','vesna-pipe-alt')),
 ('wrist-blow-r',16.25,('front','vesna-pipe','vesna-pipe-alt')),
 ('glass-primary',11.45,('vesna-glass','vesna-glass-alt','back')),
 ('glass-secondary',12.35,('vesna-glass','vesna-glass-alt')),
 ('glass-face-min',12.625,('vesna-glass','vesna-glass-alt')),
 ('glass-goggle-min',11.0375,('vesna-glass','vesna-glass-alt')),
 ('back-hair-min',11.291666667,('back','side','three')),
 ('glass-raise',10.65,('vesna-glass',)),
 ('pipe-lip-min',15.791666667,('front','vesna-pipe','vesna-pipe-alt','vesna-pipe-wide')),
 ('pipe-breath',15.86,('vesna-pipe','vesna-pipe-alt','vesna-pipe-wide')),
 ('pipe-face-rim',16.0,('vesna-pipe','vesna-pipe-alt')),
 ('pipe-nose-min',16.479166667,('front','vesna-pipe','vesna-pipe-alt')),
 ('pipe-roll',16.35,('vesna-pipe','vesna-pipe-alt','vesna-pipe-wide','back')),
 ('pipe-prepare',14.55,('vesna-pipe-wide',)),
 ('pipe-release',17.345833333,('vesna-pipe-wide',)),
 ('pipe-walk-distal',3.45,('three','vesna-path','vesna-feet-path')),
 ('pipe-floor-min',3.025,('three','vesna-path','vesna-feet-path')),
 ('neutral',.7,('front','side','back')),
]
idx=[]
for label,t,views in targets:
 for v in views:
  take=prefix+label+'-'+v
  subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),take,'main',v,'.25',str(t-.001),str(t)],check=True)
  e=R/'evidence'/take;rows=list(csv.DictReader((e/'frames.csv').open()))
  f=min(rows,key=lambda a:abs(float(a['source_sec'])-t));p=e/(f['frame'].zfill(5)+'.png');assert abs(float(f['source_sec'])-t)<.00101
  idx.append(dict(take=take,variant='main',view=v,target=t,actual=float(f['source_sec']),frame=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),asset=rec['asset']))
  (D/'target-index.json').write_text(json.dumps({'scope':'exact Vesna R2 native original baseline only; no R3 approval','identity':rec,'targets':idx},indent=2),'utf8')
print('Vesna R2 native exact targets',len(idx),'SHA256',hashlib.sha256((D/'target-index.json').read_bytes()).hexdigest(),flush=True)
