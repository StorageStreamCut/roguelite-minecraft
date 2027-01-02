"""Unique take keys under Revision-R3; existing owned IPC server only."""
from pathlib import Path
import hashlib,json,time,sys,csv,math
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3').resolve()
D=Path(__file__).resolve().parent
rec=json.loads((D/'install-receipt.json').read_text('utf8')); asset=rec['asset']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for side in ('client','server'):assert sha(R/side/'mods/lastcitadel-0.1.0.jar')==rec['jarSHA256']
for key,name in [('poseSHA256','pose.json'),('atlasSHA256','atlas.png')]:assert sha(R/'assets'/asset/name)==rec[key]
key,variant,view,rate,t0,t1,*args=sys.argv[1:]
assert key.startswith(rec['takeKeyPrefix']) and key.replace('-','').isalnum() and variant in ('main','turn_right') and view in ('front','side','back','three','body','feet','walk-fixed','feet-fixed','vesna-path','vesna-feet-path','vesna-feet-detail','vesna-glass','vesna-glass-alt','vesna-pipe','vesna-pipe-alt','vesna-pipe-wide')
speed=float(rate); begin=float(t0);end=float(t1);assert speed in (1.,.25) and 0<=begin<end<=19.5
still='still' in args
out=R/'evidence'/key;serverCsv=out.with_name(out.name+'-server.csv')
assert not out.exists() and not serverCsv.exists()
assert (R/'logs/server.ready').exists() and (R/'evidence/client-process.json').exists()
conf=dict(key=key,asset=asset,variant=variant,view=view,speed=speed,**{'from':begin,'until':end},still=still)
p=R/'take.json';tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(conf),'utf8');tmp.replace(p)
q=R/'server-actions';p=q/(str(time.time_ns())+'-vesna-A-capture.txt');tmp=p.with_suffix('.tmp')
tmp.write_text('execute as LabPlayer at @s run npcsandbox clear\nexecute positioned 0.5 91 0.5 run npcsandbox actor ivra 0\n','utf8');tmp.rename(p)
print('take submitted',key,variant,view,speed,begin,end,flush=True)
wait=time.monotonic()+max(40,(end-begin)/speed+50)
while time.monotonic()<wait:
    if (out/'status.txt').exists():
        s=(out/'status.txt').read_text('utf8').strip()
        if s.startswith('failed'): raise RuntimeError('Native capture finish failed; preserve evidence')
        if s.startswith('complete '):
            n=int(s.split()[1]);assert n>0
            identity=json.loads((out/'identity.json').read_text('utf8'))
            for field in ('sourceBlendSHA256','motionSHA256','poseSHA256','atlasSHA256'):assert identity[field]==rec[field]
            assert identity['asset']==asset and identity['variant']==variant
            rows=list(csv.DictReader((out/'frames.csv').open()))
            assert len(rows)==n and len(list(out.glob('[0-9][0-9][0-9][0-9][0-9].png')))==n
            for row in rows:
                assert row['asset']==asset and row['variant']==variant
                for field,field2 in [('source_blend_sha256','sourceBlendSHA256'),('motion_sha256','motionSHA256'),('pose_sha256','poseSHA256'),('atlas_sha256','atlasSHA256')]:assert row[field]==rec[field2]
            from PIL import Image
            native=(out/'first-native-rgba-sha256.txt').read_text('utf8').strip()
            with Image.open(out/'00001.png') as im: decoded=hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()
            assert native==decoded,('Native RGBA differs from decoded PNG',native,decoded)
            metrics=json.loads((out/'capture-metrics.json').read_text('utf8'));assert metrics['framesCaptured']==n and metrics['writerErrors']==0
            print(json.dumps({'take':key,'nativeRGBAEqualsDecodedPNG':True,'rgbaSHA256':native,'captureMetrics':metrics}),flush=True)
            t=[float(x['source_sec']) for x in rows]
            assert all(a<b for a,b in zip(t,t[1:]))
            print(json.dumps({'take':key,'variant':variant,'frames':n,'sourceSpan':[t[0],t[-1]],'maxSourceGap':max((b-a for a,b in zip(t,t[1:])),default=0),'identity':identity,'nativeVisualApproval':False}),flush=True)
            if not still and (t[0]>begin+.15 or t[-1]<end-.001):raise RuntimeError('Partial native take; preserve evidence')
            break
    if (out/'write-error.txt').exists():raise RuntimeError('Native screenshot write failure')
    time.sleep(.5)
else:raise TimeoutError('No completed native take; preserve existing evidence')
