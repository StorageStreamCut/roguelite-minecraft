import json,sys,hashlib,itertools,csv,numpy as n
from pathlib import Path
p=Path(sys.argv[1]); P=json.loads(p.read_bytes()); N=P['bones']; sides={s:[] for s in 'rl'}
for m in P['parts']:
 b=N[m['bone']]; s=b[-1:]; core=b.startswith(('shoe_','toe_','heel_')); upper=b.startswith('shin_')
 if not(core or upper):continue
 q=n.array(m['quads'])[:,:,:3]; v=n.unique(q.reshape(-1,3),axis=0); ax=[]
 for f in q:
  a=n.cross(f[1]-f[0],f[3]-f[0]);a/=n.linalg.norm(a)
  if len(ax)<3 and all(abs(a@x)<.01 for x in ax):ax.append(a)
 assert len(v)==8 and len(ax)==3
 sides[s].append((m['name'],m['bone'],v,n.array(ax),core))
def norm(a):
 d=n.linalg.norm(a,axis=-1,keepdims=True)
 return n.divide(a,d,out=n.zeros_like(a),where=d>1e-9)
def posed(entry,sk):
 name,b,v,axes,core=entry; R=sk[:,b,:,:3]; tr=sk[:,b,:,3]; V=n.einsum('tij,kj->tki',R,v)+tr[:,None,:]; E=norm(n.einsum('tij,kj->tki',R,axes)); F=norm(n.cross(E[:,[0,1,2],:],E[:,[1,2,0],:]));return name,V,E,F,core
def sep(a,b):
 _,v,e,f,_=a;_,w,g,h,_=b; z=norm(n.cross(e[:,:,None,:],g[:,None,:,:]).reshape(-1,9,3)); A=n.concatenate((f,h,z),axis=1); valid=n.linalg.norm(A,axis=2)>.5; x=n.einsum('tki,tji->tkj',v,A); y=n.einsum('tki,tji->tkj',w,A); gaps=n.maximum(y.min(1)-x.max(1),x.min(1)-y.max(1));return n.where(valid,gaps,-1e9).max(1)
# Read exact actual client timestamps, identity, raw frame set and landmarks.
ev=p.parents[3]/'evidence'
# pose path is .../Revision-R3/scratch/ruta-R3-recovery-20270102/stage.../runtime/pose.json
ev=p.parents[4]/'evidence'
T0={k:set() for k in P['clips']}; ids={}; takes={}; floorMin=1e9; floorSupportMax=-1e9; pivErr=0; total=0
for d in sorted(ev.glob('Marek-R3-A-e709ceae-*')):
 if not d.is_dir():continue
 status=(d/'status.txt').read_text().strip();assert status.startswith('complete'),(d,status)
 f=d/'frames.csv';rows=list(csv.DictReader(f.open()));ident=json.loads((d/'identity.json').read_bytes());count=int(status.split()[1]); assert len(rows)==count
 assert ident['atlasSHA256']=='80359f78124050368836aad2de82dfc538254a503e7c1602a59d935e08eed843' and ident['poseSHA256']=='43468c67136aee6fcbdc5e72c20900193e66dfba42bfc035caa76713df87d3bc' and ident['poseSHA256']==hashlib.sha256(p.read_bytes()).hexdigest() and ident['sourceBlendSHA256']==P['sourceBlendSHA256'] and ident['motionSHA256']==P['motionSHA256']
 nfiles=sum(1 for x in d.glob('*.png') if x.stem.isdigit());assert nfiles==count,(d,nfiles,count)
 takes[d.name]=count;total+=count
 for r in rows:
  assert r['pose_sha256']==ident['poseSHA256'] and r['atlas_sha256']==ident['atlasSHA256'] and r['source_blend_sha256']==ident['sourceBlendSHA256'] and r['motion_sha256']==ident['motionSHA256']
  t=float(r['clip_sec']); k=r['clip'];T0[k].add(t);ids.setdefault((k,t),(d.name,r['frame']))
  feet=[min(float(r[f'{a}_{s}_{i}_y']) for a in ('welt_bottom',) for i in range(4))-91 for s in 'rl']
  floorMin=min(floorMin,*feet);floorSupportMax=max(floorSupportMax,min(feet))
  for j in ('shoulder','knee','ankle','elbow','wrist','heel','toe'):
   for s in 'rl':
    dist=sum((float(r[f'{j}_{s}_parent_{a}'])-float(r[f'{j}_{s}_child_{a}']))**2 for a in 'xyz')**.5;pivErr=max(pivErr,dist)
print('takes',len(takes),'allNativeFrames',total,'uniqueTimes',sum(map(len,T0.values())),'floorMinB',floorMin,'maxClosestSoleHeightB',floorSupportMax,'maxNativeJointMismatchB',pivErr)

def interval(name,clip):
 fs=clip['frames'];tt=n.array([f['t'] for f in fs]); ts=n.array(sorted(T0[name])); k=n.clip(n.searchsorted(tt,ts,'right')-1,0,len(tt)-2); u=n.clip((ts-tt[k])/(tt[k+1]-tt[k]),0,1); a=n.array([f['skin'] for f in fs]).reshape(-1,len(N),3,4);sk=a[k]+(a[k+1]-a[k])*u[:,None,None,None]; return ts,sk
for name,clip in P['clips'].items():
 T,sk=interval(name,clip); r=[posed(x,sk) for x in sides['r']];l=[posed(x,sk) for x in sides['l']]; results=[]
 for kind in ('shoe','allBoot'):
  pairs=[(a,b) for a,b in itertools.product(r,l) if kind!='shoe' or (a[-1] and b[-1])]; best=n.full(len(T),1e9); worst=(1e9,'','',0)
  for a,b in pairs:
   d=sep(a,b); best=n.minimum(best,d);i=d.argmin()
   if d[i]<worst[0]:worst=(float(d[i]),a[0],b[0],float(T[i]))
  results.append((kind,len(pairs),int((best<-1e-6).sum()),*worst,'nativeWitness',ids[(name,worst[3])]))
 floor={s:min(float(x[1][:,:,1].min()) for x in rr if x[0].endswith(' welt')) for s,rr in [('r',r),('l',l)]}
 print(name,len(T),results,'minFloor',floor)
print('pose SHA256',hashlib.sha256(p.read_bytes()).hexdigest(),'parts',[(s,len(sides[s])) for s in 'rl'])
