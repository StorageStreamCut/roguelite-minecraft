"""LAB-003 frozen runtime joint co-location, and local ray bounds. No game claim."""
import itertools,json,hashlib,sys,numpy as np
from pathlib import Path
pf,sf,mf=map(Path,sys.argv[1:4]);P=json.loads(pf.read_bytes());S=json.loads(sf.read_bytes());M=json.loads(mf.read_bytes());N=P['bones']
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert H(mf)==P['motionSHA256']
D=lambda p:np.array([-p[0],p[1],-p[2]])/16
unit=lambda a:a/max(np.linalg.norm(a),1e-12)
# Ruta's actual cuffs and split soles are distinct from Mara's.
regions={'knee':(('thigh','shin'),1.64,1.75,.065),'ankle':(('shin','shoe'),1.65,1.54,.065),'elbow':(('upper','lower'),1.40,1.64,.065)}
boxes=[]
valid={x+'_'+s for v in regions.values() for x in v[0] for s in ('r','l')}
for m in P['parts']:
 if N[m['bone']] not in valid:continue
 a=np.array(m['quads'])[:,:,:3];pts=np.unique(a.reshape(-1,3),axis=0);center=pts.mean(axis=0);axes=[]
 for face in a:
  v=unit(np.cross(face[1]-face[0],face[3]-face[0]))
  if all(abs(v@x)<.01 for x in axes) and len(axes)<3:axes.append(v)
 n=np.array(axes);h=np.max(np.abs((pts-center)@n.T),axis=0);boxes.append((m['name'],m['bone'],center,n,h))
rt={}; joints={}; maxj=0; rawPelvis=0
for name,clip in P['clips'].items():
 if not name.startswith('turn'):continue
 F=clip['frames'];T=np.array([f['t'] for f in F]);skin=np.array([f['skin'] for f in F]).reshape(-1,len(N),3,4)
 # Pelvis authored translation is the only intentional local position offset; test zero-offset pivots directly.
 joints[name]={}
 for n in N:
  par=S['N'][n]['parent']
  if par is None:continue
  p=np.r_[D(S['N'][n]['p']),1.];delta=skin[:,N.index(n)]@p-skin[:,N.index(par)]@p
  err=float(np.linalg.norm(delta,axis=1).max());joints[name][n]=err
  if n=='pelvis':rawPelvis=max(rawPelvis,err)
  else:maxj=max(maxj,err)
 rt[name]={}
 for region,((parent,child),hx,hz,limit) in regions.items():
  sec=np.array(list(itertools.product(np.linspace(-hx,hx,9)/16,np.linspace(-hz,hz,9)/16))); inner=np.array([max(abs(x)/hx,abs(z)/hz)<.8 for x,z in sec*16]);assert inner.sum()==49
  rt[name][region]={}
  for side in ('r','l'):
   b1,b2=[N.index(x+'_'+side) for x in (parent,child)]; pq=np.r_[D(S['N'][N[b2]]['p']),1];p=skin[:,b2]@pq
   U=skin[:,b1,:,1]+skin[:,b2,:,1];U/=np.linalg.norm(U,axis=1)[:,None];X=skin[:,b1,:,0]+skin[:,b2,:,0];X-=np.sum(U*X,axis=1)[:,None]*U;X/=np.linalg.norm(X,axis=1)[:,None];Z=np.cross(X,U)
   o=p[:,None,:]+X[:,None,:]*sec[None,:,0,None]+Z[:,None,:]*sec[None,:,1,None];loS=[];hiS=[];names=[]
   for n,b,cen,ax,h in boxes:
    if b not in (b1,b2):continue
    R=skin[:,b,:,:3];tr=skin[:,b,:,3];inv=np.linalg.inv(R);loc=np.einsum('tij,trj->tri',inv,o-tr[:,None,:])-cen
    O=np.einsum('ki,tri->trk',ax,loc);V=np.einsum('ki,ti->tk',ax,np.einsum('tij,tj->ti',inv,U))[:,None,:]
    parallel=np.abs(V)<1e-7;invalid=np.any(parallel & (np.abs(O)>h+1e-8),axis=-1);den=np.where(parallel,1.,V);aa=(-h-O)/den;bb=(h-O)/den
    lo=np.max(np.where(parallel,-1e9,np.minimum(aa,bb)),axis=2);hi=np.min(np.where(parallel,1e9,np.maximum(aa,bb)),axis=2);invalid|=(lo>hi)
    loS.append(np.where(invalid,1e9,lo));hiS.append(np.where(invalid,-1e9,hi));names.append(n)
   A=np.stack(loS,axis=2);B=np.stack(hiS,axis=2);order=np.argsort(A,axis=2);A=np.take_along_axis(A,order,axis=2);B=np.take_along_axis(B,order,axis=2);end=np.maximum.accumulate(B,axis=2)[:,:,:-1];start=A[:,:,1:]
   gap=np.where((start<1e8)&(end>-1e8)&(end<limit)&(start>-limit),np.maximum(start-end,0),0);w=gap.max(axis=2);fi,ri=np.unravel_index(w.argmax(),w.shape)
   ifi,iri0=np.unravel_index(w[:,inner].argmax(),w[:,inner].shape);iri=np.flatnonzero(inner)[iri0];gi=int(np.argmax(gap[ifi,iri]));bi=int(np.argmax(B[ifi,iri,:gi+1]));rt[name][region][side]=dict(samples=len(T),maxBoundedGapB=float(w.max()),inner49MaxBoundedGapB=float(w[:,inner].max()),innerWorstAtSec=float(T[ifi]),innerWorstOffsetD=list(sec[iri]*16),innerWorstParts=[names[order[ifi,iri,bi]],names[order[ifi,iri,gi+1]]],innerGapEndpointsB=[float(end[ifi,iri,gi]),float(start[ifi,iri,gi])],worstAtSec=float(T[fi]),worstOffsetD=list(sec[ri]*16),boxNames=names)
print(json.dumps(dict(scope='frozen Ruta geometry and authored pose; ray gaps are quantitative diagnostics, not rendered visibility. Pelvis local translation deliberate; other joint pivots coincide.',poseSHA256=H(pf),shapeSHA256=H(sf),motionSHA256=H(mf),samples=sum(len(c['frames']) for c in P['clips'].values()),maxRigidJointMismatchB=maxj,maxAuthoredPelvisOffsetB=rawPelvis,regions=regions,clips=rt,jointOffsetsB=joints),indent=2))
