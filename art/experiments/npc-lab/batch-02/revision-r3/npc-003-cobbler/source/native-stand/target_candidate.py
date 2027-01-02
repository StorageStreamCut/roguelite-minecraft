"""LAB-003 frozen B targeted retest of former true turn collisions, support/ankle and unchanged work."""
from pathlib import Path
import subprocess,sys,json,csv,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];assert prefix=='Ruta-R3-B-74af1c52-' and rec['motionSHA256']=='9cbe75a4228285b4251fcefb9e430ce0c665df2e70ef4325391ea26233a540de'
S=json.loads((D.parent/'footwear-audit-B.json').read_text('utf8'));assert S['poseSHA256']==rec['poseSHA256']
targets=[]
for variant in ('main','turn_right'):
 for label,t in [('former-boot-worst',8.208333333333333),('former-sole-worst',8.770833333333333),('prior-opposite',8.3125),('prior-ankle',8.520833333333333),('knee-turn-inner',7.75),('knee-turn-apron',7.8125),('knee-turn-opposite',8.395833333333333),('new-minimum',7.25+S['results']['turn_right' if variant=='turn_right' else 'turn']['worst']['localSec'])]:
  targets.append((label,variant,t,('feet','ruta-feet-detail')))
targets += [('knee-r-walk','main',3.4791667,('three','side')),('knee-l-walk','main',2.8541667,('three','front')),('ankle-brake','main',6.6666667,('feet','ruta-feet-detail')),('inspect-held','main',11.5,('ruta-inspect',)),('buff-contact','main',15.51,('ruta-buff',)),('buff-pause','main',16.97,('ruta-buff',))]
assert sum(len(v) for _,_,_,v in targets)==41
idx=[]
for label,variant,t,views in targets:
 for view in views:
  take=prefix+label+'-'+variant.replace('_','-')+'-'+view
  subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),take,variant,view,'.25',str(t-.001),str(t)],check=True)
  e=R/'evidence'/take;rows=list(csv.DictReader((e/'frames.csv').open()))
  f=min(rows,key=lambda a:abs(float(a['source_sec'])-t));p=e/(f['frame'].zfill(5)+'.png');assert abs(float(f['source_sec'])-t)<.00101
  idx.append(dict(take=take,variant=variant,view=view,target=t,actual=float(f['source_sec']),frame=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),asset=rec['asset']))
  (D/'target-index.json').write_text(json.dumps({'scope':'exact B targeted visual comparison; full and owner approval pending','identity':rec,'targets':idx},indent=2),'utf8')
print('B exact targets',len(idx),'SHA256',hashlib.sha256((D/'target-index.json').read_bytes()).hexdigest(),flush=True)

