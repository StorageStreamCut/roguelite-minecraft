"""Copy native screenshots unchanged, with source take/time and exact SHA."""
from pathlib import Path
import csv,json,hashlib,shutil,sys
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3').resolve()
D=Path(__file__).resolve().parent
key=sys.argv[1];assert key.startswith('Ada-R3-A-') and key.replace('-','').isalnum()
e=R/'evidence'/key
rows=list(csv.DictReader((e/'frames.csv').open()))
identity=json.loads((e/'identity.json').read_text('utf8'))
assert len(rows)>0 and identity['take']==key
if 'comb-detail' in key: targets=[('prepare',11.1),('raise',12.15),('primary',12.75),('new-cuff',12.516666667),('edge-on',13.33),('clear-face',14.7),('return',15.0),('end',15.95)]
elif 'pump-detail' in key: targets=[('approach',16.65),('open',17.0),('thumb-raise',17.458333333),('first-maximum',17.77),('thumb-strongest',18.075),('between',18.36),('second-maximum',18.86),('open-final',19.55),('release',20)]
elif 'smoker-wide' in key: targets=[('prepare',16.1),('aim',17.0),('first-maximum',17.77),('between',18.36),('second-maximum',18.86),('left-elbow',19.45),('release',20.5),('end',20.75)]
elif 'feet-walk' in key: targets=[('start-plant',1.8),('start-step',2.4),('right-heel',3.0),('left-toe',3.0),('ankle-l',3.275),('knee-l',3.345833333),('ankle-r',3.983333333),('knee-r',4.066666667),('walk-two',5.35)]
elif 'feet-brake' in key: targets=[('last-gait',7.2),('ankle-brake',7.75),('stop-flat',8.4),('turn-first',8.9),('old-sole-worst',9.3875),('turn-ankle-r',9.866666667),('turn-last',10.554166667),('end',10.95)]
elif 'body' in key: targets=[('neutral',.7),('start',2.4),('walk',3.983333333),('stop',7.75),('turn',9.3875),('comb-primary',12.75),('comb-edge',13.33),('pump-open',17.0),('pump-first',17.77),('pump-second',18.86),('release',20.25),('idle',22.0)]
elif 'path' in key: targets=[('idle',.7),('start-step',2.4),('right-heel',3.0),('left-toe',3.0),('walk-two',5.35),('walk-three',6.9),('brake',7.75),('stop-flat',8.4),('turn-first',8.9),('old-min',9.3875),('turn-mid',9.866666667),('turn-last',10.554166667),('end',10.95)]
else: raise ValueError('Specify path, feet, body or work take')
out=D/'review-frames'/key;assert not out.exists();out.mkdir(parents=True)
report=[]
for name,t in targets:
    r=min(rows,key=lambda x:abs(float(x['source_sec'])-t))
    sr=e/(f'{int(r["frame"]):05d}.png')
    dest=out/(name+'-'+sr.name);shutil.copy2(sr,dest)
    sha=hashlib.sha256(dest.read_bytes()).hexdigest()
    report.append(dict(label=name,targetTime=t,actualSourceTime=float(r['source_sec']),frame=int(r['frame']),file=dest.name,original=sr.name,sha256=sha,sourceDelta=abs(float(r['source_sec'])-t)))
(out/'index.json').write_text(json.dumps({'take':key,'identity':identity,'selection':'nearest captured native source time; not exactly target time','frames':report},indent=2),'utf8')
print(str(out))
