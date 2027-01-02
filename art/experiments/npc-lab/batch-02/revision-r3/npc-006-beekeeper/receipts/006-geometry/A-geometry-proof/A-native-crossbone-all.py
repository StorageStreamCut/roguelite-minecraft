import json,sys,numpy as n,itertools,csv,hashlib
from pathlib import Path
p=Path(sys.argv[1]); P=json.loads((p/'runtime/pose.json').read_bytes()); S=json.loads((p/'inputs/shape-uv.json').read_bytes()); N=P['bones']; D=lambda a:n.array([-a[0],a[1],-a[2]])/16
unit=lambda a:a/max(n.linalg.norm(a),1e-12)
boxes=[]
for m in P['parts']:
 q=n.array(m['quads'])[:,:,:3]; pts=n.unique(q.reshape(-1,3),axis=0); c=pts.mean(axis=0); a=[]
 for f in q:
  v=unit(n.cross(f[1]-f[0],f[3]-f[0]))
  if len(a)<3 and all(abs(v@x)<.01 for x in a):a.append(v)
 ax=n.array(a); h=n.max(n.abs((pts-c)@ax.T),axis=0); boxes.append((m['name'],m['bone'],c,ax,h))
types={'knee':('thigh','shin',1.50,1.45,('breeches','legging')),'elbow':('upper','lower',1.22,1.26,('sleeve_','sleeve_binding','buff_gauntlet','gauntlet cuff roll')),'ankle':('shin','shoe',1.36,1.42,('legging','wrapped_gaiter','weathered_boot','welt','sole','ankle_pull','boot tongue','broad_toecap')),'wrist':('lower','grip',.95,1.10,('gauntlet','glove_hand','thumb','holding finger'))}
T0={k:set() for k in P['clips']}; ids={}; total=0
for d in sorted((p.parents[2]/'evidence').glob('Ada-R3-A-c2ed94b4-*')):
 if not d.is_dir():continue
 status=(d/'status.txt').read_text().strip(); assert status.startswith('complete'),(d,status)
 with open(d/'frames.csv') as f:
  rr=csv.reader(f);cols=next(rr);ix=[cols.index(k) for k in ('pose_sha256','clip','clip_sec','frame')];count=0
  for r in rr:
   h,k,st,frame=[r[i] for i in ix];assert h=='78ab8bed4b304ab843643965d31fedc5dae64c265d1790aa4c9d99bd2ddeb419';t=float(st);T0[k].add(t);ids.setdefault((k,t),(d.name,frame));count+=1
  assert count==int(status.split()[1]);total+=count
print('all native frames',total,'unique timestamps',sum(map(len,T0.values())))

for which in ('knee','ankle','elbow','wrist'):
 print('JOINT',which)
 a,b,sx,sz,parts=types[which]; sec=n.array(list(itertools.product(n.linspace(-sx,sx,9)/16,n.linspace(-sz,sz,9)/16))); inner=n.max(n.abs(sec*16/n.array([sx,sz])),axis=1)<.8
 for name,clip in P['clips'].items():
  frames=clip['frames'];tt=n.array([f['t'] for f in frames]);T=n.array(sorted(T0[name]));k=n.clip(n.searchsorted(tt,T,'right')-1,0,len(tt)-2);u=n.clip((T-tt[k])/(tt[k+1]-tt[k]),0,1);q=n.array([f['skin'] for f in frames]).reshape(-1,len(N),3,4);sk=q[k]+(q[k+1]-q[k])*u[:,None,None,None]
  for side in 'rl':
   i,j=[N.index(x+'_'+side) for x in (a,b)]; pq=n.r_[D(S['N'][N[j]]['p']),1]; pc=sk[:,j]@pq; joint=n.linalg.norm(pc-sk[:,i]@pq,axis=1).max(); U=sk[:,i,:,1]+sk[:,j,:,1]; U/=n.linalg.norm(U,axis=1)[:,None]; X=sk[:,i,:,0]+sk[:,j,:,0]; X-=n.sum(U*X,axis=1)[:,None]*U; X/=n.linalg.norm(X,axis=1)[:,None]; Z=n.cross(X,U); o=pc[:,None,:]+X[:,None,:]*sec[None,:,0,None]+Z[:,None,:]*sec[None,:,1,None]; low=[];high=[];nm=[];bn=[]
   for k,bi,c,ax,h in boxes:
    if bi not in (i,j) or not any(w in k for w in parts):continue
    R=sk[:,bi,:,:3]; tr=sk[:,bi,:,3]; inv=n.linalg.inv(R); loc=n.einsum('tij,trj->tri',inv,o-tr[:,None,:])-c; O=n.einsum('ki,tri->trk',ax,loc); V=n.einsum('ki,ti->tk',ax,n.einsum('tij,tj->ti',inv,U))[:,None,:]; par=n.abs(V)<1e-7; bad=n.any(par&(n.abs(O)>h+1e-8),axis=-1); den=n.where(par,1,V); aa=(-h-O)/den;bb=(h-O)/den;lo=n.max(n.where(par,-1e9,n.minimum(aa,bb)),axis=2);hi=n.min(n.where(par,1e9,n.maximum(aa,bb)),axis=2);bad|=lo>hi;low.append(n.where(bad,1e9,lo));high.append(n.where(bad,-1e9,hi));nm.append(k);bn.append(bi)
   A=n.stack(low,axis=2);B=n.stack(high,axis=2);order=n.argsort(A,axis=2);A=n.take_along_axis(A,order,axis=2);B=n.take_along_axis(B,order,axis=2);end=n.maximum.accumulate(B,axis=2)[:,:,:-1];start=A[:,:,1:];g=n.where((start<1e8)&(end>-1e8)&(end<.065)&(start>-.065),n.maximum(start-end,0),0);botidx=n.maximum.accumulate(n.arange(B.shape[2])*n.isclose(B,n.maximum.accumulate(B,axis=2)),axis=2)[:,:,:-1]; bs=n.array(bn)[order]; bb=n.take_along_axis(bs,botidx,axis=2); g=n.where(bb!=bs[:,:,1:],g,0); w=g.max(axis=2); z=n.where(inner[None,:],w,0); fi,ri=n.unravel_index(z.argmax(),z.shape);gi=int(g[fi,ri].argmax());bot=int(B[fi,ri,:gi+1].argmax());center=n.max(n.abs(sec*16/n.array([sx,sz])),axis=1)<=.5;print(name,side,round(float(z.max()),6),round(float(w[:,center].max()),6),round(float(w[:,40].max()),6),round(float(T[fi]),4),sec[ri]*16,round(float(end[fi,ri,gi]),5),round(float(start[fi,ri,gi]),5),nm[order[fi,ri,bot]],nm[order[fi,ri,gi+1]], 'joint',joint,'nativeWitness',ids[(name,float(T[fi]))])
 
 