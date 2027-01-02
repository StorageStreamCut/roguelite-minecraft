import json,sys,hashlib,itertools,csv,numpy as n
from pathlib import Path
p=Path(sys.argv[1]); P=json.loads(p.read_bytes()); N=P['bones']; parts=[]
for m in P['parts']:
 b=N[m['bone']]; s=b[-1:]; core=b.startswith(('shoe_','toe_','heel_')); upper=b.startswith('shin_')
 
 q=n.array(m['quads'])[:,:,:3]; v=n.unique(q.reshape(-1,3),axis=0); ax=[]
 for f in q:
  a=n.cross(f[1]-f[0],f[3]-f[0]);a/=n.linalg.norm(a)
  if len(ax)<3 and all(abs(a@x)<.01 for x in ax):ax.append(a)
 assert len(v)==8 and len(ax)==3
 parts.append((m['name'],m['bone'],v,n.array(ax),core))
def norm(a):
 d=n.linalg.norm(a,axis=-1,keepdims=True)
 return n.divide(a,d,out=n.zeros_like(a),where=d>1e-9)
def posed(entry,sk):
 name,b,v,axes,core=entry; R=sk[:,b,:,:3]; tr=sk[:,b,:,3]; V=n.einsum('tij,kj->tki',R,v)+tr[:,None,:]; E=norm(n.einsum('tij,kj->tki',R,axes)); F=norm(n.cross(E[:,[0,1,2],:],E[:,[1,2,0],:]));return name,V,E,F,core
def sep(a,b):
 _,v,e,f,_=a;_,w,g,h,_=b; z=norm(n.cross(e[:,:,None,:],g[:,None,:,:]).reshape(-1,9,3)); A=n.concatenate((f,h,z),axis=1); valid=n.linalg.norm(A,axis=2)>.5; x=n.einsum('tki,tji->tkj',v,A); y=n.einsum('tki,tji->tkj',w,A); gaps=n.maximum(y.min(1)-x.max(1),x.min(1)-y.max(1));return n.where(valid,gaps,-1e9).max(1)
def interval(name,clip):
 fs=clip['frames'];tt=n.array([f['t'] for f in fs]); ts=n.array(sorted(T0[name])); k=n.clip(n.searchsorted(tt,ts,'right')-1,0,len(tt)-2);u=n.clip((ts-tt[k])/(tt[k+1]-tt[k]),0,1); q=n.array([f['skin'] for f in fs]).reshape(-1,len(N),3,4);return ts,q[k]+(q[k+1]-q[k])*u[:,None,None,None]
T0={k:set() for k in P['clips']}; ids={}; total=0
for d in sorted((p.parents[4]/'evidence').glob('Ada-R3-A-c2ed94b4-*')):
 if not d.is_dir():continue
 status=(d/'status.txt').read_text().strip();assert status.startswith('complete'),(d,status)
 with open(d/'frames.csv') as f:
  rr=csv.reader(f);cols=next(rr);ix=[cols.index(k) for k in ('pose_sha256','clip','clip_sec','frame')];count=0
  for r in rr:
   h,k,st,frame=[r[i] for i in ix];assert h=='78ab8bed4b304ab843643965d31fedc5dae64c265d1790aa4c9d99bd2ddeb419';t=float(st);T0[k].add(t);ids.setdefault((k,t),(d.name,frame));count+=1
  assert count==int(status.split()[1]);total+=count
print('all native frames',total,'unique timestamps',sum(map(len,T0.values())))
for clipname,clip in P['clips'].items():
 if len(sys.argv)>2 and clipname not in sys.argv[2].split(','):continue
 T,sk=interval(clipname,clip); ps=[(N[x[1]],posed(x,sk)) for x in parts]
 def choose(pred):return [z for b,z in ps if pred(b,z[0])]
 comb=choose(lambda b,s:b=='comb_frame'); smoker=choose(lambda b,s:b=='smoker'); bellows=choose(lambda b,s:b=='bellows'); thumb=choose(lambda b,s:b=='pump_thumb'); paddle=choose(lambda b,s:b=='bellows' and 'paddle' in s)
 head=choose(lambda b,s:b in ('head','headwear')); body=choose(lambda b,s:b in ('torso','pelvis','belt','back','thigh_r','thigh_l','shin_r','shin_l','shoe_r','shoe_l'))
 rightarm=choose(lambda b,s:b in ('upper_r','lower_r')); leftarm=choose(lambda b,s:b in ('upper_l','lower_l'))
 rightgrip=choose(lambda b,s:b=='grip_r');leftgrip=choose(lambda b,s:b=='grip_l')
 combgrip=choose(lambda b,s:b=='comb_frame' and s in ('frame_grip','frame hand-to-top peg')); hanger=choose(lambda b,s:b=='smoker' and s in ('iron_hanger','smoker handle return','hanger_neck')); cuff=choose(lambda b,s:b=='lower_r' and any(v in s for v in ('cuff','gauntlet')))
 groups={'comb-head':(comb,head),'comb-body':(comb,body),'comb-own-arm':(comb,leftarm),'comb-other-arm':(comb,rightarm+rightgrip+thumb),'smoker-head':(smoker+bellows,head),'smoker-body':(smoker+bellows,body),'smoker-own-arm':(smoker+bellows,rightarm),'smoker-other-arm':(smoker+bellows,leftarm+leftgrip),'comb-smoker':(comb,smoker+bellows),'comb-grip':(combgrip,leftgrip),'smoker-grip':(hanger,rightgrip),'thumb-paddle':(thumb,paddle),'thumb-cuff':(thumb,cuff)}
 print(clipname,len(T))
 for key,(a,b) in groups.items():
  best=n.full(len(T),1e9);worst=(1e9,'','',0,'');exactCount=0;broadCount=0
  for A,B in itertools.product(a,b):
   va,vb=A[1],B[1]; g=n.maximum(vb.min(1)-va.max(1),va.min(1)-vb.max(1));d=g.max(1); cand=d<=1e-8
   # Face/rail and designated critical pair provide exact SAT at every native time even if AABB-disjoint.
   if key in ('comb-grip','smoker-grip','thumb-paddle','thumb-cuff'):cand[:]=True
   exactCount+=int(cand.sum());broadCount+=int((~cand).sum())
   if cand.any():
    sub=lambda x:(x[0],x[1][cand],x[2][cand],x[3][cand],x[4])
    d[cand]=sep(sub(A),sub(B))
   best=n.minimum(best,d);i=d.argmin()
   if d[i]<worst[0]:worst=(float(d[i]),A[0],B[0],float(T[i]),'exactSAT' if cand[i] else 'AABB-sep')
  print(key,len(a)*len(b),int((best<-1e-6).sum()),*worst,'nativeWitness',ids[(clipname,worst[3])],'maxNearestSEPORLower',float(best.max()),'SATpairs',exactCount,'AABBseparatedPairs',broadCount)
 print('prop-floor',min(float(z[1][:,:,1].min()) for z in smoker+bellows),min(float(z[1][:,:,1].min()) for z in comb))
print('pose SHA256',hashlib.sha256(p.read_bytes()).hexdigest())
