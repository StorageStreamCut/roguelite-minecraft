"""Actual authored hand/prop cuboids; positive SAT separation is noncontact lower bound."""
from pathlib import Path
import numpy as np,json,hashlib,sys
D=Path(__file__).resolve().parent
bank=Path(sys.argv[1]);out=Path(sys.argv[2]);P=json.loads(bank.read_text('utf8'));parts={p['name']:p for p in P['parts']};assert not out.exists()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
hands={'r':['palm r','thumb r'],'l':['palm l','thumb l']}
props={'r':['brush handle','brush ferrule'],'l':['visible wooden last','quarters','workpiece / vamp']}
sel=[x for f in ('r','l') for x in hands[f]+props[f]];data={n:(parts[n]['bone'],np.concatenate([np.array(parts[n]['quads'])[:,:,:3],np.ones((6,4,1))],axis=2)) for n in sel}
def shape(n,skin):
 b,v=data[n];p=v@skin[b].T
 edges=np.array([p[i,(j+1)%4]-p[i,j] for i,j in [(0,0),(0,1),(2,0),(2,1),(4,0),(4,1)]])
 edges=edges[np.linalg.norm(edges,axis=1)>1e-8];edges/=np.linalg.norm(edges,axis=1)[:,None]
 normals=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,1]);normals/=np.linalg.norm(normals,axis=1)[:,None]
 return p.reshape(-1,3),edges,normals
def sep(a,b):
 p,e,n=a;q,f,m=b
 z=np.cross(e[:,None,:],f[None,:,:]).reshape(-1,3);axes=np.concatenate([n,m,z],axis=0);axes=axes[np.linalg.norm(axes,axis=1)>1e-7];axes/=np.linalg.norm(axes,axis=1)[:,None]
 x=p@axes.T;y=q@axes.T
 return float(np.max(np.maximum(y.min(axis=0)-x.max(axis=0),x.min(axis=0)-y.max(axis=0))))
result={}
for name,clip in P['clips'].items():
 fs=clip['frames'];ts=np.array([p['t'] for p in fs]);d=clip['duration'];res={s:[] for s in ('r','l')}
 for t in np.linspace(0,d,round(120*d)+1):
  lo=max(0,min(np.searchsorted(ts,t,side='right')-1,len(fs)-2));a,b=fs[lo],fs[lo+1];u=np.clip((t-a['t'])/(b['t']-a['t']),0,1);skin=(np.array(a['skin'])*(1-u)+np.array(b['skin'])*u).reshape(-1,3,4)
  sh={n:shape(n,skin) for n in sel}
  for s in ('r','l'):
   pairs=sorted((sep(sh[h],sh[p]),h,p) for h in hands[s] for p in props[s]);best=pairs[0]
   res[s].append((float(t),best[0],best[1:]))
 result[name]={s:{'samples':len(vals),'overlapSamples':sum(v[1]<=0 for v in vals),'within005Samples':sum(v[1]<=.005 for v in vals),'worstSATLowerBound':max(v[1] for v in vals),'worstTimePairs':max(vals,key=lambda v:v[1])} for s,vals in res.items()}
out.write_text(json.dumps({'scope':'runtime source-only actual cuboid SAT at 120Hz; overlap means contact not penetration intent; positive is separation lower bound','poseSHA256':sha(bank),'clips':result},indent=2),'utf8')
print(json.dumps(result))
