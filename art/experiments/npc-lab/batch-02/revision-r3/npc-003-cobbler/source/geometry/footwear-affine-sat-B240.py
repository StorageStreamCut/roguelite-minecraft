import json,sys,hashlib,itertools,numpy as n
from pathlib import Path
p=Path(sys.argv[1]); P=json.loads(p.read_bytes()); N=P['bones']; sides={s:[] for s in 'rl'}
for m in P['parts']:
 b=N[m['bone']]; s=b[-1:]; core=b in ('shoe_r','shoe_l'); upper=m['name'].startswith(('boot quarter','turned cuff'))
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
def interval(clip):
 fs=clip['frames'];tt=n.array([f['t'] for f in fs]); ts=n.unique(n.r_[n.linspace(0,clip['duration'],round(clip['duration']*240)+1),tt,([.95833333,1.0625,1.1458333,1.2708333,1.8333333] if clip['duration']==2.25 else [])]); k=n.clip(n.searchsorted(tt,ts,'right')-1,0,len(tt)-2); u=n.clip((ts-tt[k])/(tt[k+1]-tt[k]),0,1); a=n.array([f['skin'] for f in fs]).reshape(-1,len(N),3,4);sk=a[k]+(a[k+1]-a[k])*u[:,None,None,None]; return ts,sk
for name,clip in P['clips'].items():
 T,sk=interval(clip); r=[posed(x,sk) for x in sides['r']];l=[posed(x,sk) for x in sides['l']]; results=[]
 for kind in ('shoe','allBoot'):
  pairs=[(a,b) for a,b in itertools.product(r,l) if kind!='shoe' or (a[-1] and b[-1])]; best=n.full(len(T),1e9); worst=(1e9,'','',0)
  for a,b in pairs:
   d=sep(a,b); best=n.minimum(best,d);i=d.argmin()
   if d[i]<worst[0]:worst=(float(d[i]),a[0],b[0],float(T[i]))
  checks=[(float(t),float(best[n.argmin(abs(T-t))])) for t in [.95833333,1.0625,1.1458333,1.2708333,1.8333333]] if name.startswith('turn') else []; results.append((kind,len(pairs),int((best<-1e-6).sum()),*worst,'targetGaps',checks))
 floor={s:min(float(x[1][:,:,1].min()) for x in rr if x[0].startswith(('fore sole','separate heel'))) for s,rr in [('r',r),('l',l)]}
 print(name,len(T),results,'minFloor',floor)
print('pose SHA256',hashlib.sha256(p.read_bytes()).hexdigest(),'parts',[(s,len(sides[s])) for s in 'rl'])
