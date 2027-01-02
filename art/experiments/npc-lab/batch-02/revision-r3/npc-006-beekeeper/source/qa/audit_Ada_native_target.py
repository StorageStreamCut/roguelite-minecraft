from pathlib import Path
import json,csv,hashlib,sys,numpy as np,math
from PIL import Image
r=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
s=r/'scratch/ada-R3-recovery-20270102'
stage=Path(sys.argv[1]) if len(sys.argv)>1 else s/'motion/capture-baseline'
bank=Path(sys.argv[2]) if len(sys.argv)>2 else r/'scratch/ada-R2-native-baseline-20270102/runtime/pose.json'
index=json.loads((stage/'target-index.json').read_bytes());rec=index['identity']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(bank)==rec['poseSHA256']
p=json.loads(bank.read_bytes());assert p['sourceBlendSHA256']==rec['sourceBlendSHA256'] and p['motionSHA256']==rec['motionSHA256']
ids={k:rec[k] for k in ['sourceBlendSHA256','motionSHA256','poseSHA256','atlasSHA256']}
csvkeys={'source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','pose_sha256':'poseSHA256','atlas_sha256':'atlasSHA256'}
M=p['landmarks'];ln=list(M);bones=np.array([v['bone'] for v in M.values()]);pts=np.array([v['point'] for v in M.values()])
clips={}
for name,clip in p['clips'].items():
 T=np.array([x['t'] for x in clip['frames']],dtype=np.float32);S=np.array([x['skin'] for x in clip['frames']],dtype=np.float32).reshape(-1,len(p['bones']),3,4)
 clips[name]=(T,S)
def marks(row):
 T,A=clips[row['clip']];t=float(row['clip_sec']);i=np.clip(np.searchsorted(T,t,'right')-1,0,len(T)-2);u=np.float32(np.clip((t-float(T[i]))/max(1e-7,float(T[i+1]-T[i])),0,1))
 def f(mat):return np.einsum('kij,kj->ki',mat[bones,:,:3],pts)+mat[bones,:,3]
 v=f(A[i])*(1-u)+f(A[i+1])*u
 yaw=math.radians(float(row['root_yaw']));co=math.cos(yaw);si=math.sin(yaw)
 W=v@np.array([[co,0,-si],[0,1,0],[si,0,co]])+np.array([float(row['root_'+k]) for k in 'xyz'])
 actual=np.array([[float(row[n+'_'+k]) for k in 'xyz'] for n in ln])
 return float(np.max(np.abs(W-actual)))
takes={x['take']:x for x in index['targets']}
warm=rec['takeKeyPrefix']+'warmup';takes[warm]=None
out={}
for key,entry in takes.items():
 d=r/'evidence'/key;I=json.loads((d/'identity.json').read_bytes());V=I['variant'];assert I['asset']==rec['asset'] and all(I[k]==v for k,v in ids.items())
 rows=list(csv.DictReader((d/'frames.csv').open(encoding='utf-8-sig',newline='')))
 fields=len(rows[0]);assert fields==26+3*len(M)
 S=list(csv.DictReader((r/'evidence'/(key+'-server.csv')).open(encoding='utf-8-sig',newline='')))
 assert rows and S and len(rows)==int((d/'status.txt').read_text().split()[1])
 assert len(set((x['entity_id'],x['epoch']) for x in rows))==1 and len(set((x['id'],x['epoch']) for x in S))==1
 assert (rows[0]['entity_id'],rows[0]['epoch'])==(S[0]['id'],S[0]['epoch'])
 assert all(x['asset']==rec['asset'] and x['variant']==V and all(x[k]==ids[key2] for k,key2 in csvkeys.items()) for x in rows+S)
 assert all(len(x)==fields for x in rows)
 png=sorted(d.glob('[0-9][0-9][0-9][0-9][0-9].png'));assert len(png)==len(rows)
 errs=[];pn=[]
 for i,(f,x) in enumerate(zip(png,rows),1):
  assert int(x['frame'])==i and f.name==f'{i:05d}.png'
  with Image.open(f) as im:assert im.size==(int(x['width']),int(x['height']));im.verify()
  pn.append(sha(f));errs.append(marks(x))
 assert max(errs)<3e-6,max(errs)
 with Image.open(png[0]) as im:raw=hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()
 assert raw==(d/'first-native-rgba-sha256.txt').read_text().strip()
 metrics=json.loads((d/'capture-metrics.json').read_bytes());assert metrics['framesCaptured']==len(rows) and metrics['writerErrors']==0
 ts=[float(x['source_sec']) for x in rows];assert all(a<b for a,b in zip(ts,ts[1:]))
 if entry:
  f=Path(entry['frame']);assert f.parent==d and sha(f)==entry['sha256']
  k=int(f.stem)-1;assert abs(ts[k]-float(entry['target']))<.00101
 out[key]={'frames':len(rows),'firstRaw':raw,'orderedPNGSHA256':hashlib.sha256(''.join(pn).encode()).hexdigest(),'firstPNG':pn[0],'lastPNG':pn[-1],'fields':fields,'markMaxAbsAxisError':max(errs),'sourceStart':ts[0],'sourceEnd':ts[-1],'actor':rows[0]['entity_id'],'epoch':rows[0]['epoch'],'variant':V,'serverRows':len(S),'framesCSVSHA256':sha(d/'frames.csv'),'serverCSVSHA256':sha(r/'evidence'/(key+'-server.csv'))}
final=dict(scope='Independent actual native target identity, PNG CRC/raw parity and runtime mark parity; not owner approval',identity=ids,asset=rec['asset'],targetTakes=len(takes),rawPngCount=sum(x['frames'] for x in out.values()),maxMarkError=max(x['markMaxAbsAxisError'] for x in out.values()),takes=out)
outpath=s/'qa'/('target-independent-'+rec['takeKeyPrefix'].rstrip('-')+'.json')
if outpath.exists():assert json.loads(outpath.read_bytes())==final
else:outpath.write_text(json.dumps(final,indent=2),encoding='utf-8')
print(str(outpath),sha(outpath),len(out),final['rawPngCount'],final['maxMarkError'])
