"""Mara 81-ray live knee witness; disjoint material intervals only, never confuse a non-intersecting silhouette ray with an opening. Units blocks. Does not replace close-up native captures."""
from pathlib import Path
import json,sys,hashlib,itertools,numpy as np
fp,sp,op=map(Path,sys.argv[1:]);P=json.loads(fp.read_bytes());S=json.loads(sp.read_bytes());N=P['bones'];D=lambda p:np.array([-p[0],p[1],-p[2]])/16;unit=lambda a:a/max(np.linalg.norm(a),1e-12); boxes=[]
for m in P['parts']:
 q=np.array(m['quads'])[:,:,:3];pts=np.unique(q.reshape((-1,3)),axis=0);center=pts.mean(axis=0); axes=[]
 for face in q:
  v=unit(np.cross(face[1]-face[0],face[3]-face[0]));
  if len(axes)<3 and all(abs(v@x)<.01 for x in axes):axes.append(v)
 n=np.array(axes);h=np.max(np.abs((pts-center)@n.T),axis=0);boxes.append((m['name'],m['bone'],center,n,h))
rt={}; maxj=0;sec=np.array(list(itertools.product(np.linspace(-1.43,1.43,9)/16,np.linspace(-1.62,1.62,9)/16)));inner=np.array([max(abs(x)/1.43,abs(z)/1.62)<.8 for x,z in sec*16]);assert inner.sum()==49
for name,clip in P['clips'].items():
 F=clip['frames'];T=np.array([f['t'] for f in F]);skin=np.array([f['skin'] for f in F]).reshape(len(F),len(N),3,4);rt[name]={}
 for side in ['r','l']:
  b1,b2,b3=[N.index(n+'_'+side) for n in ('thigh','shin','shoe')];pq=np.r_[D(S['N'][N[b2]]['p']),1];pa=np.r_[D(S['N'][N[b3]]['p']),1];p=skin[:,b2]@pq;d1=float(np.linalg.norm(p-skin[:,b1]@pq,axis=1).max());d2=float(np.linalg.norm(skin[:,b3]@pa-skin[:,b2]@pa,axis=1).max());maxj=max(maxj,d1,d2);U=skin[:,b1,:,1]+skin[:,b2,:,1];U/=np.linalg.norm(U,axis=1)[:,None];X=skin[:,b1,:,0]+skin[:,b2,:,0];X-=np.sum(U*X,axis=1)[:,None]*U;X/=np.linalg.norm(X,axis=1)[:,None];Z=np.cross(X,U);o=p[:,None,:]+X[:,None,:]*sec[None,:,0,None]+Z[:,None,:]*sec[None,:,1,None];low=[];high=[];names=[]
  for n,b,cen,ax,h in boxes:
   if b not in (b1,b2):continue
   R=skin[:,b,:,:3];tr=skin[:,b,:,3];cen2=np.einsum('tij,j->ti',R,cen)+tr;axes=np.einsum('tij,kj->tki',R,ax);O=np.einsum('tki,tri->trk',axes,o-cen2[:,None,:]);V=np.einsum('tki,ti->tk',axes,U)[:,None,:];parallel=np.abs(V)<1e-7;invalid=np.any(parallel & (np.abs(O)>h+1e-8),axis=-1);den=np.where(parallel,1.,V);aa=(-h-O)/den;bb=(h-O)/den;lo=np.max(np.where(parallel,-1e9,np.minimum(aa,bb)),axis=2);hi=np.min(np.where(parallel,1e9,np.maximum(aa,bb)),axis=2);invalid|=(lo>hi);low.append(np.where(invalid,1e9,lo));high.append(np.where(invalid,-1e9,hi));names.append(n)
  A=np.stack(low,axis=2);B=np.stack(high,axis=2);sort=np.argsort(A,axis=2);A=np.take_along_axis(A,sort,axis=2);B=np.take_along_axis(B,sort,axis=2);end=np.maximum.accumulate(B,axis=2)[:,:,:-1];start=A[:,:,1:];gap=np.where((start<1e8)&(end>-1e8)&(end<.065)&(start>-.065),np.maximum(start-end,0),0);w=gap.max(axis=2);fidx,ridx=np.unravel_index(w.argmax(),w.shape);gi=int(np.argmax(gap[fidx,ridx]));bottom=int(np.argmax(B[fidx,ridx,:gi+1]));rt[name][side]={'frames':len(F),'hingeCoincidenceBlockMax':d1,'ankleCoincidenceBlockMax':d2,'maxBoundedGapBlock':round(float(w.max()),7),'inner49MaxBoundedGapBlock':round(float(w[:,inner].max()),7),'worstBoundaryParts':([names[sort[fidx,ridx,bottom]],names[sort[fidx,ridx,gi+1]]] if w.max()>0.00000005 else []),'worstAtSeconds':float(T[fidx]),'worstRayOffsetD':list(sec[ridx]*16)}
op.write_text(json.dumps({'sourcePoseSHA256':hashlib.sha256(fp.read_bytes()).hexdigest(),'sourceShapeSHA256':hashlib.sha256(sp.read_bytes()).hexdigest(),'method':'81 bisecting-axis rays over 2.86 x 3.24 source units, actual posed oriented cuboid union; bounded void intersecting knee +-0.065 block; excludes outer silhouette. Measures internal geometry, not visible shading.','maxJointErrorBlock':maxj,'clips':rt,'gameCheck':False},indent=2)+'\n');print({k:max(x['maxBoundedGapBlock'] for x in v.values())for k,v in rt.items()},'maxjoint',maxj)
