"""LAB-006 focused A target plan generator. Finalized after exact exported source SAT; does not launch."""
from pathlib import Path
import json,hashlib,ast
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
MOTION='675aba1bdd640c2e6525e2c31ff6e3f8b05d3915ec808e96d7f83ed28e34d35b'
A=json.loads((D.parent/'footwear-audit-A.json').read_text('utf8'));assert A['motionSHA256']==MOTION
assert set(A['results'])=={'idle','start','walk','stop','turn','turn_right','inspect_comb','work_bellows'} and all(x['intersectingSamples']==0 for x in A['results'].values())
targets=[]
for var in ('main','turn_right'):
 for label,t,views in [
 ('turn-sole-worst-original',9.3875,('feet','ada-feet-detail','ada-path')),
 ('turn-approach',9.25,('feet','ada-feet-detail')),
 ('turn-separation',9.7,('feet','ada-feet-detail')),
 ('ankle-turn-r',9.866666667,('feet','ada-feet-detail')),
 ('ankle-turn-l',10.554166667,('feet','ada-feet-detail')),
 ]: targets.append((var,label,t,views))
 n='turn' if var=='main' else var
 t=8.45+A['results'][n]['worst']['localSec']
 targets.append((var,'turn-new-minimum',t,('feet','ada-feet-detail','ada-path')))
for label,t,views in [
 ('walk-knee-r',4.066666667,('front','three','feet')),
 ('walk-knee-l',3.345833333,('front','three','feet')),
 ('ankle-walk-r',3.983333333,('feet','ada-feet-detail')),
 ('ankle-walk-l',3.275,('feet','ada-feet-detail')),
 ('ankle-brake-l',7.75,('feet','ada-feet-detail')),
 ('elbow-inspect-l-original',12.254166667,('front','back','ada-comb','ada-comb-alt')),
 ('elbow-inspect-l-new',12.516666667,('front','back','ada-comb','ada-comb-alt')),
 ('elbow-work-l',19.45,('front','back','ada-smoker','ada-smoker-alt')),
 ('elbow-work-r',17.241666667,('front','back','ada-smoker','ada-smoker-alt')),
 ('elbow-gait-r',2.9625,('front','back','three')),
 ('wrist-work-r',17.458333333,('ada-smoker','ada-smoker-alt','ada-pump','ada-pump-alt')),
 ('wrist-inspect-l',13.595833333,('ada-comb','ada-comb-alt','back')),
 ('comb-own-arm',11.033333333,('ada-comb','ada-comb-alt')),
 ('comb-body-min',12.745833333,('ada-comb','ada-comb-alt','back')),
 ('comb-head-min',14.7,('ada-comb','ada-comb-alt')),
 ('comb-primary',12.75,('ada-comb','ada-comb-alt')),
 ('comb-edge-on',13.33,('ada-comb','ada-comb-alt')),
 ('comb-return',14.72,('ada-comb','ada-comb-alt')),
 ('smoker-own-arm',17.0625,('ada-smoker','ada-smoker-alt','ada-pump')),
 ('pump-open-before',17.0,('ada-smoker','ada-smoker-alt','ada-pump','ada-pump-alt')),
 ('pump-first-maximum',17.77,('ada-smoker','ada-smoker-alt','ada-pump','ada-pump-alt')),
 ('pump-thumb-strongest',18.075,('ada-pump','ada-pump-alt')),
 ('pump-between',18.36,('ada-smoker','ada-smoker-alt','ada-pump','ada-pump-alt')),
 ('pump-second-maximum',18.86,('ada-smoker','ada-smoker-alt','ada-pump','ada-pump-alt')),
 ('pump-cuff-contact',19.429166667,('ada-smoker','ada-pump','ada-pump-alt')),
 ('pump-final-open',19.55,('ada-smoker','ada-smoker-alt','ada-pump','ada-pump-alt')),
 ('neutral',.7,('front','side','back','three')),
 ]:targets.append(('main',label,t,views))
# Keep all original stills and exact new limits, but don't duplicate same geometry angle/time.
seen=set();final=[]
for var,label,t,views in targets:
 keep=[]
 for v in views:
  k=(var,round(t,7),v)
  if k not in seen:seen.add(k);keep.append(v)
 if keep:final.append((var,label,t,tuple(keep)))

plan=D/'target-plan.json';assert not plan.exists()
plan.write_text(json.dumps({'scope':'Ada A stills only, exact exported runtime source, prior witnesses plus exact new extrema and opposite turn','poseSHA256':A['poseSHA256'],'motionSHA256':MOTION,'footwearAuditSHA256':sha(D.parent/'footwear-audit-A.json'),'targetCount':len(seen),'targets':final},indent=2),'utf8')
script="""\"""LAB-006 focused exact R3-A target-only native proof; no full or approval.\"""
from pathlib import Path
import subprocess,sys,json,csv,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\\LastCitadel-NPC-Lab-GameTest\\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix']
assert prefix.startswith('Ada-R3-A-') and rec['motionSHA256']==%r and rec['poseSHA256']==%r
targets=%r
assert sum(len(v) for _,_,_,v in targets)==%d
idx=[]
for variant,label,t,views in targets:
 for v in views:
  take=prefix+('opposite-' if variant=='turn_right' else '')+label+'-'+v
  subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),take,variant,v,'.25',str(t-.001),str(t)],check=True)
  e=R/'evidence'/take;rows=list(csv.DictReader((e/'frames.csv').open()))
  f=min(rows,key=lambda a:abs(float(a['source_sec'])-t));p=e/(f['frame'].zfill(5)+'.png');assert abs(float(f['source_sec'])-t)<.00101
  idx.append(dict(take=take,variant=variant,view=v,target=t,actual=float(f['source_sec']),frame=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),asset=rec['asset']))
  (D/'target-index.json').write_text(json.dumps({'scope':'exact Ada R3 A native target only; no owner approval','identity':rec,'targets':idx},indent=2),'utf8')
print('Ada A native exact targets',len(idx),'SHA256',hashlib.sha256((D/'target-index.json').read_bytes()).hexdigest(),flush=True)
"""%(MOTION,A['poseSHA256'],final,len(seen))
ast.parse(script);p=D/'target_candidate.py';assert not p.exists();p.write_text(script,'utf8')
print(json.dumps({'targets':len(seen),'planSHA256':sha(plan),'scriptSHA256':sha(p),'minima':{n:A['results'][n]['worst'] for n in ('turn','turn_right')},'poseSHA256':A['poseSHA256']}))

