"""Copy native screenshots unchanged, with source take/time and exact SHA."""
from pathlib import Path
import csv,json,hashlib,shutil,sys
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3').resolve()
D=Path(__file__).resolve().parent
key=sys.argv[1];assert key.startswith('Vesna-R3-A-') and key.replace('-','').isalnum()
e=R/'evidence'/key
rows=list(csv.DictReader((e/'frames.csv').open()))
identity=json.loads((e/'identity.json').read_text('utf8'))
assert len(rows)>0 and identity['take']==key
if 'glass-detail' in key: targets=[('prepare',9.5),('raise',10.65),('primary',11.45),('goggle-min',11.0375),('secondary',12.35),('min-face',12.625),('return',13.1583333),('end',14)]
elif 'pipe-detail' in key: targets=[('raise',14.8),('lip-min',15.7916667),('breath',15.86),('rim-plane',16.0),('roll',16.35),('nose-min',16.47916667),('release',17.3458333),('end',17.90)]
elif 'pipe-wide' in key: targets=[('prepare',14.1),('raise',14.72),('lip-min',15.7916667),('breath',15.86),('roll',16.35),('nose-min',16.47916667),('release',17.3458333),('end',18.05)]
elif 'feet-walk' in key: targets=[('start-plant',1.55),('start-step',2.1),('right-heel',2.45),('left-toe',2.45),('hot-floor-min',3.025),('ankle-r',3.254166667),('knee-r',3.566666667),('walk-two',4.4)]
elif 'feet-brake' in key: targets=[('last-gait',5.95),('ankle-brake',6.4375),('stop-flat',7.04),('turn-first',7.35),('old-upper-worst',7.8625),('ankle-turn-l',8.295833333),('old-sole-worst',8.508333333),('ankle-turn-r',8.8625),('end',9.25)]
elif 'body' in key: targets=[('neutral',.7),('start',2.1),('walk',3.025),('stop',6.4375),('turn',7.8625),('glass-primary',11.45),('glass-secondary',12.35),('pipe-breath',15.86),('pipe-roll',16.35),('release',17.3458333),('idle',19)]
elif 'path' in key: targets=[('idle',.7),('start-step',2.1),('right-heel',2.45),('left-toe',2.45),('hot-floor-min',3.025),('walk-two',4.4),('walk-three',5.7),('brake',6.4375),('stop-flat',7.04),('turn-first',7.35),('turn-mid',8.508333333),('turn-last',8.8625),('end',9.25)]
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
