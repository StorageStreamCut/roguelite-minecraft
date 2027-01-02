"""Vectorized separating axis on all actual footwear cuboids in frozen runtime bank at 240Hz."""
from pathlib import Path
import numpy as np,json,hashlib,sys,itertools
D=Path(__file__).resolve().parent
bank=Path(sys.argv[1]);out=Path(sys.argv[2]);P=json.loads(bank.read_text('utf8'));parts={v['name']:v for v in P['parts']};assert not out.exists()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
names={s:[p['name'] for p in P['parts'] if P['bones'][p['bone']] in ('shoe_'+s,'shin_'+s)] for s in ('r','l')}
assert len(names['r'])==len(names['l'])
def init(s):
 cs=[];es=[];bs=[]
 for n in names[s]:
  p=parts[n];q=np.array(p['quads'])[:,:,:3];c=q.mean(axis=(0,1));e=np.array([q[0,1]-q[0,0],q[0,3]-q[0,0],q[1].mean(axis=0)-q[0].mean(axis=0)])*.5
  vv=c+np.array(list(itertools.product([-1,1],repeat=3)))@e
  assert np.max(np.min(np.linalg.norm(vv[:,None,:]-q.reshape(-1,3)[None,:,:],axis=2),axis=1))<2e-6,n
  cs.append(np.r_[c,1.]);es.append(e);bs.append(p['bone'])
 return np.array(cs),np.array(es),np.array(bs)
data={s:init(s) for s in ('r','l')}
def transform(s,skin):
 c,e,b=data[s];M=skin[b];return np.einsum('nij,nj->ni',M,c),np.einsum('nij,nkj->nki',M[:,:,:3],e)
def normal(e):return np.stack([np.cross(e[:,1],e[:,2]),np.cross(e[:,2],e[:,0]),np.cross(e[:,0],e[:,1])],axis=1)
def sat(skin):
 c,e=transform('r',skin);d,f=transform('l',skin);nr,nl=len(c),len(d)
 axes=np.concatenate([np.broadcast_to(normal(e)[:,None],(nr,nl,3,3)),np.broadcast_to(normal(f)[None,:],(nr,nl,3,3)),np.cross(e[:,None,:,None,:],f[None,:,None,:,:]).reshape(nr,nl,9,3)],axis=2)
 n=np.linalg.norm(axes,axis=3);ok=n>1e-10;axes/=np.where(ok,n,1.)[:,:,:,None]
 radius=np.abs(np.einsum('ijak,iek->ijae',axes,e)).sum(axis=3)+np.abs(np.einsum('ijak,jek->ijae',axes,f)).sum(axis=3)
 delta=np.einsum('ijak,ijk->ija',axes,d[None,:,:]-c[:,None,:]);g=np.abs(delta)-radius;g[~ok]=-1e8
 return g.max(axis=2)
def sample(clip,t):
 fs=clip['frames'];ts=np.array([p['t'] for p in fs]);lo=max(0,min(np.searchsorted(ts,t,side='right')-1,len(fs)-2));a,b=fs[lo],fs[lo+1];u=np.clip((t-a['t'])/(b['t']-a['t']),0,1);skin=(np.array(a['skin'])*(1-u)+np.array(b['skin'])*u).reshape(-1,3,4)
 return skin
results={}
for name in P['clips']:
 clip=P['clips'][name];d=clip['duration'];ts=np.unique(np.r_[np.linspace(0,d,round(d*240)+1),[f["t"] for f in clip["frames"]],np.linspace(0,d,round(d*40)+1)]);margins=[];w=None;intersect=0;pairs=0
 for t in ts:
  g=sat(sample(clip,t));i,j=np.unravel_index(g.argmin(),g.shape);minval=float(g[i,j]);margins.append(minval);c=int((g< -1e-6).sum());intersect+=int(c>0);pairs+=c
  if w is None or minval<w['gap']:
   w={'localSec':float(t),'gap':minval,'parts':[names['r'][i],names['l'][j]],'intersectionPairs':c}
 exact={}
 for t in ((.8,.9375,.9416666666666667,.9541666666666667,1.416666666666667,2.104166666666667) if name.startswith('turn') else (.4166666666666667,) if name=='stop' else ()):
  g=sat(sample(clip,t));i,j=np.unravel_index(g.argmin(),g.shape);exact[str(t)]={'gap':float(g[i,j]),'parts':[names['r'][i],names['l'][j]],'intersectionPairs':int((g< -1e-6).sum())}
 results[name]={'samples':len(ts),'testedPairsPerSample':len(names['r'])*len(names['l']),'intersectingSamples':intersect,'intersectionPairsOverAllSamples':pairs,'worst':w,'exactFormerNativeTargets':exact}
out.write_text(json.dumps({'scope':'exact runtime exported all actual shin+shoe footwear cuboids per side, 240Hz plus actual baked and original 40Hz authored timestamps, source math only; SAT positive separation lower bound','poseSHA256':sha(bank),'motionSHA256':P['motionSHA256'],'results':results},indent=2),'utf8')
print(json.dumps(results));print('SHA256',sha(out))
