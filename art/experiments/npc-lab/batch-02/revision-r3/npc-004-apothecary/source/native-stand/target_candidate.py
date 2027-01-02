"""LAB-004 exact R3-A target-only native proof; no full or approval."""
from pathlib import Path
import subprocess,sys,json,csv,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix']
assert prefix.startswith('Marek-R3-A-') and rec['motionSHA256']=='abe10f6d8a8a8ee21ed42be52141aad23a7f4cb75cd123a03dd3aaa35dae4bfd'
audit=json.loads((D.parent/'footwear-audit-A.json').read_text('utf8'));assert audit['poseSHA256']==rec['poseSHA256']
targets=[]
for variant in ('main','turn_right'):
 clip='turn' if variant=='main' else variant
 for label,t,views in [
  ('turn-upper-authored',8.65,('feet','marek-feet-detail')),
  ('turn-upper-export',8.6625,('feet','marek-feet-detail','marek-path')),
  ('turn-sole-worst',9.2875,('feet','marek-feet-detail')),
  ('turn-min-clearance',7.85+audit['results'][clip]['worst']['localSec'],('feet','marek-feet-detail')),
  ('ankle-turn-core-residual',8.7666667,('feet','marek-feet-detail','marek-path')),
  ('ankle-turn-r',9.0583333,('feet','marek-feet-detail')),
  ('ankle-turn-l',9.6,('feet','marek-feet-detail'))]:
  targets.append((variant,label,t,views))
for label,t,views in [
 ('ankle-brake',7.2375,('feet','marek-feet-detail')),
 ('ankle-walk-r',3.75,('feet','marek-feet-detail')),
 ('ankle-walk-l',3.0625,('feet','marek-feet-detail')),
 ('elbow-assess-l',12.0208333,('front','back','marek-optics-alt')),
 ('elbow-assess-l-central',11.375,('front','back','marek-optics-alt')),
 ('elbow-check-r',16.05,('front','back','marek-vial')),
 ('elbow-check-r-broad',17.425,('front','back','marek-vial-alt')),
 ('wrist-assess-l',14.3125,('front','marek-optics-alt')),
 ('wrist-check-r',17.5083333,('front','marek-vial')),
 ('optics-focus',12.1,('marek-optics','marek-optics-alt')),
 ('optics-second',13.0,('marek-optics','marek-optics-alt')),
 ('vial-press',16.55,('marek-vial','marek-vial-alt')),
 ('vial-twist',16.95,('marek-vial','marek-vial-alt')),
 ('neutral',.7,('front','side','back')),
 ('hem-gait',3.4,('three','back'))]:
 targets.append(('main',label,t,views))
idx=[]
for variant,label,t,views in targets:
 for v in views:
  take=prefix+('right-' if variant=='turn_right' else '')+label+'-'+v
  subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),take,variant,v,'.25',str(t-.001),str(t)],check=True)
  e=R/'evidence'/take;rows=list(csv.DictReader((e/'frames.csv').open()))
  f=min(rows,key=lambda a:abs(float(a['source_sec'])-t));p=e/(f['frame'].zfill(5)+'.png');assert abs(float(f['source_sec'])-t)<.00101
  idx.append(dict(take=take,variant=variant,view=v,target=t,actual=float(f['source_sec']),frame=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),asset=rec['asset']))
  (D/'target-index.json').write_text(json.dumps({'scope':'exact Marek R3 A native target only; no owner approval','identity':rec,'targets':idx},indent=2),'utf8')
print('Marek A native exact targets',len(idx),'SHA256',hashlib.sha256((D/'target-index.json').read_bytes()).hexdigest(),flush=True)
