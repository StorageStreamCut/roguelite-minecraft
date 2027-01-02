"""Independent exact A target identity, native originals and actual landmark-source parity. No renderer mutation."""
from pathlib import Path
import numpy as np,csv,json,hashlib,math,re
from PIL import Image
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3');S=R/'scratch/vesna-R3-recovery-20270102';P=json.loads((S/'stage-vesna-r3-A-b52/runtime/pose.json').read_text());H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
M=list(P['landmarks']);pt=np.array([v['point']+[1.]for v in P['landmarks'].values()]);bi=[v['bone']for v in P['landmarks'].values()]
ev=R/'evidence';i=S/'motion/capture-candidate-A/target-index.json';D=json.loads(i.read_text());I=D['identity'];keys={'asset':'asset','variant':'variant','source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','pose_sha256':'poseSHA256','atlas_sha256':'atlasSHA256'}
assert len(D['targets'])==80;targets={x['take']:x for x in D['targets']};targets[I['takeKeyPrefix']+'warmup']=None
n=0;maxgap=0;epochs=set();actors=set();parity=0;results={}
for k,T in targets.items():
 d=ev/k;J=json.loads((d/'identity.json').read_text());F=list(csv.DictReader((d/'frames.csv').open()));A=sorted(f for f in d.iterdir()if re.fullmatch(r'\d{5}\.png',f.name));SV=list(csv.DictReader((ev/(k+'-server.csv')).open()));K=json.loads((d/'capture-metrics.json').read_text())
 assert len(A)==len(F) and len(A)>0
 if T:assert T['frame'].endswith(A[-1].name) and H(A[-1])==T['sha256'] and abs(float(F[-1]['source_sec'])-T['target'])<.00101 and T['variant']==J['variant']
 assert all(J[z]==I[z]for z in keys.values()if z!='variant')
 assert all(all(v[x]==J[y]for x,y in keys.items())for v in F+SV)
 assert all(len(v)==1163 and all(math.isfinite(float(z))for z in list(v.values())[26:])for v in F)
 assert set(v['entity_id']for v in F)==set(v['id']for v in SV) and len(set(v['entity_id']for v in F))==1;actors.update(v['entity_id']for v in F)
 assert set(v['epoch']for v in F)==set(v['epoch']for v in SV);epochs.update(v['epoch']for v in F)
 maxerr=0
 for a,v in zip(A,F):
  with Image.open(a)as x:x.verify()
  with Image.open(a)as x:
   assert x.size==(int(v['width']),int(v['height']))
   if a==A[0]:assert hashlib.sha256(x.convert('RGBA').tobytes()).hexdigest()==(d/'first-native-rgba-sha256.txt').read_text().strip()
  assert int(a.stem)==int(v['frame'])
  fr=P['clips'][v['clip']]['frames'];ts=np.array([x['t']for x in fr]);t=float(v['clip_sec']);j=np.clip(np.searchsorted(ts,t)-1,0,len(fr)-2);u=np.clip((t-ts[j])/(ts[j+1]-ts[j]),0,1)
  mat=(np.array(fr[j]['skin'])*(1-u)+np.array(fr[j+1]['skin'])*u).reshape(len(P['bones']),3,4);W=np.einsum('mij,mj->mi',mat[bi],pt);root=np.array([float(v[x])for x in ('root_x','root_y','root_z','root_yaw')]);co,si=np.cos(np.deg2rad(root[3])),np.sin(np.deg2rad(root[3]));W=W@np.array([[co,0,-si],[0,1,0],[si,0,co]])+root[:3]
  actual=np.array([float(v[x+'_'+y])for x in M for y in 'xyz']).reshape(-1,3)
  err=float(np.abs(W-actual).max());assert err<1e-5,(k,err);maxerr=max(maxerr,err)
 assert all(float(a['source_sec'])<float(b['source_sec'])for a,b in zip(F,F[1:])) and K['writerErrors']==0
 n+=len(A);parity=max(parity,maxerr)
 if T:maxgap=max(maxgap,abs(float(F[-1]['source_sec'])-T['target']))
 results[k]={'frames':len(A),'firstSha256':H(A[0]),'lastSha256':H(A[-1]),'firstSource':float(F[0]['source_sec']),'lastSource':float(F[-1]['source_sec']),'maxLandmarkAbsError':maxerr,'framesCsvSHA256':H(d/'frames.csv'),'serverCsvSHA256':H(ev/(k+'-server.csv'))}
out=S/'qa/target-independent-A.json';assert not out.exists();out.write_text(json.dumps({'scope':'exact targeted native QA only','poseSHA256':I['poseSHA256'],'indexSHA256':H(i),'takes':len(targets),'nativePNGs':n,'epochs':len(epochs),'actors':len(actors),'maxTerminalTimeError':maxgap,'maxLandmarkAbsParityError':parity,'results':results},indent=2),encoding='utf8')
print('PASS',len(targets),n,'epochs',len(epochs),'actors',len(actors),'max terminal error',maxgap,'parity',parity,'index',H(i),'audit',H(out))
