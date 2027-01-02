"""LAB-005 focused exact R3-A target-only native proof; no full or approval."""
from pathlib import Path
import subprocess,sys,json,csv,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix']
assert prefix.startswith('Vesna-R3-A-') and rec['motionSHA256']=='193df42f90552e4343cc180c4080015dc7b3192f2c30a92ee0466df6fc65e178'
aud=json.loads((D.parent/'footwear-audit-A.json').read_text('utf8'));assert aud['poseSHA256']==rec['poseSHA256']
targets=[]
for variant in ('main','turn_right'):
 clip='turn' if variant=='main' else variant
 for label,t,views in [
  ('turn-upper-export',7.8625,('feet','vesna-feet-detail','vesna-path')),
  ('turn-sole-worst',8.508333333,('feet','vesna-feet-detail')),
  ('turn-min-clearance',7.05+aud['results'][clip]['worst']['localSec'],('feet','vesna-feet-detail')),
  ('ankle-turn-l',8.295833333,('feet','vesna-feet-detail')),
  ('ankle-turn-r',8.8625,('feet','vesna-feet-detail')),
  ('ankle-turn-new-max',8.841666667,('feet','vesna-feet-detail')),
  ('turn-hot-gather-boot-min',7.591666667 if variant=='main' else 8.370833333,('vesna-path','vesna-feet-detail')),
  ('knee-turn-r-broad',8.966666667,('front','feet')),
  ('knee-turn-l-broad',8.008333333,('front','feet'))]:
  if label=='turn-min-clearance' and abs(t-7.8625)<1e-6:continue # exact new min already captured by former worst target
  targets.append((variant,label,t,views))
for label,t,views in [
 ('turn-upper-authored',7.85,('vesna-feet-detail',)),
 ('ankle-walk-r',3.254166667,('feet','vesna-feet-detail')),
 ('ankle-walk-l',2.65,('vesna-feet-detail',)),
 ('ankle-brake',6.4375,('feet','vesna-feet-detail')),
 ('knee-walk-r',3.566666667,('front','three')),
 ('knee-walk-l',2.9625,('front','three')),
 ('elbow-inspect-l',13.158333333,('front','back','vesna-glass','vesna-glass-alt')),
 ('elbow-inspect-l-new-max',11.066666667,('front','back','vesna-glass','vesna-glass-alt')),
 ('elbow-blow-r',17.345833333,('front','back','vesna-pipe-alt')),
 ('elbow-blow-r-new-max',17.4875,('front','back','vesna-pipe','vesna-pipe-alt')),
 ('wrist-blow-r',16.25,('vesna-pipe','vesna-pipe-alt')),
 ('glass-primary',11.45,('vesna-glass','vesna-glass-alt')),
 ('glass-secondary',12.35,('vesna-glass-alt',)),
 ('glass-face-min',12.625,('vesna-glass-alt',)),
 ('glass-goggle-min',11.0375,('vesna-glass-alt',)),
 ('back-hair-min',11.291666667,('back',)),
 ('pipe-lip-min',15.791666667,('vesna-pipe','vesna-pipe-alt','vesna-pipe-wide')),
 ('pipe-breath',15.86,('vesna-pipe-wide',)),
 ('pipe-face-rim',16.0,('vesna-pipe-alt',)),
 ('pipe-nose-min',16.479166667,('vesna-pipe-alt',)),
 ('pipe-floor-min',3.025,('vesna-path','vesna-feet-path')),
 ('neutral',.7,('front','side','back'))]:
 targets.append(('main',label,t,views))
idx=[]
for variant,label,t,views in targets:
 for v in views:
  take=prefix+('opposite-' if variant=='turn_right' else '')+label+'-'+v
  subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),take,variant,v,'.25',str(t-.001),str(t)],check=True)
  e=R/'evidence'/take;rows=list(csv.DictReader((e/'frames.csv').open()))
  f=min(rows,key=lambda a:abs(float(a['source_sec'])-t));p=e/(f['frame'].zfill(5)+'.png');assert abs(float(f['source_sec'])-t)<.00101
  idx.append(dict(take=take,variant=variant,view=v,target=t,actual=float(f['source_sec']),frame=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),asset=rec['asset']))
  (D/'target-index.json').write_text(json.dumps({'scope':'exact Vesna R3 A native target only; no owner approval','identity':rec,'targets':idx},indent=2),'utf8')
print('Vesna A native exact targets',len(idx),'SHA256',hashlib.sha256((D/'target-index.json').read_bytes()).hexdigest(),flush=True)
