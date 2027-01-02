"""LAB-006 exact original R2 target-only native baseline, no game approval."""
from pathlib import Path
import subprocess,sys,json,csv,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
targets=[
 ('turn-sole-worst',9.3875,('feet','ada-feet-detail','ada-path')),
 ('turn-approach',9.25,('feet','ada-feet-detail')),
 ('turn-separation',9.7,('feet','ada-feet-detail')),
 ('walk-knee-r',4.066666667,('front','three','feet')),
 ('walk-knee-l',3.345833333,('front','three','feet')),
 ('ankle-walk-r',3.983333333,('feet','ada-feet-detail')),
 ('ankle-walk-l',3.275,('feet','ada-feet-detail')),
 ('ankle-brake-l',7.75,('feet','ada-feet-detail')),
 ('ankle-turn-r',9.866666667,('feet','ada-feet-detail')),
 ('ankle-turn-l',10.554166667,('feet','ada-feet-detail')),
 ('elbow-inspect-l',12.254166667,('front','back','ada-comb','ada-comb-alt')),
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
]
if __name__=='__main__':
 rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];assert prefix=='Ada-R2-d26ff060-' and rec['poseSHA256']=='3d66bb25f471ca7d5c28ab4277dfcb65be5952d9536cd8fb9a8210e2c68f1425'
 idx=[]
 for label,t,views in targets:
  for v in views:
   take=prefix+label+'-'+v
   subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),take,'main',v,'.25',str(t-.001),str(t)],check=True)
   e=R/'evidence'/take;rows=list(csv.DictReader((e/'frames.csv').open()))
   f=min(rows,key=lambda a:abs(float(a['source_sec'])-t));p=e/(f['frame'].zfill(5)+'.png');assert abs(float(f['source_sec'])-t)<.00101
   idx.append(dict(take=take,variant='main',view=v,target=t,actual=float(f['source_sec']),frame=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),asset=rec['asset']))
   (D/'target-index.json').write_text(json.dumps({'scope':'exact Ada R2 native original baseline only; no R3 approval','identity':rec,'targets':idx},indent=2),'utf8')
 print('Ada R2 native exact targets',len(idx),'SHA256',hashlib.sha256((D/'target-index.json').read_bytes()).hexdigest(),flush=True)

