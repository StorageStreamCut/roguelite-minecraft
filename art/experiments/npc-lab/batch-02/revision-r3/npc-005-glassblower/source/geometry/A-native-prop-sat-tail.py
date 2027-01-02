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
 fs=clip['frames'];tt=n.array([f['t'] for f in fs]); ts=n.array(sorted(T0[name])); k=n.clip(n.searchsorted(tt,ts,'right')-1,0,len(tt)-2); u=n.clip((ts-tt[k])/(tt[k+1]-tt[k]),0,1); a=n.array([f['skin'] for f in fs]).reshape(-1,len(N),3,4);sk=a[k]+(a[k+1]-a[k])*u[:,None,None,None]; return ts,sk

T0={k:set() for k in P['clips']}; ids={}; total=0
for d in sorted((p.parents[4]/'evidence').glob('Vesna-R3-A-7ee65658-*')):
 if not d.is_dir():continue
 status=(d/'status.txt').read_text().strip();assert status.startswith('complete'),(d,status)
 rows=list(csv.DictReader((d/'frames.csv').open()));assert len(rows)==int(status.split()[1]);total+=len(rows)
 for r in rows:
  assert r['pose_sha256']=='b2a10f0cf558a8ddd0011ea3d3551c789e58544c45ab503172fc1974379c2ff7'
  k=r['clip'];t=float(r['clip_sec']);T0[k].add(t);ids.setdefault((k,t),(d.name,r['frame']))
print('all native frames',total,'unique timestamps',sum(map(len,T0.values())))
for clipname,clip in P['clips'].items():
 if clipname not in ('blow_test','turn_right'):continue
 T,sk=interval(clipname,clip); ps=[(N[x[1]],posed(x,sk)) for x in parts]
 def choose(pred):return [z for b,z in ps if pred(b,z[0])]
 pipe=choose(lambda b,s:b=='work_pipe');rail=choose(lambda b,s:b=='work_pipe' and 'mouthpiece rail' in s); otherpipe=choose(lambda b,s:b=='work_pipe' and 'mouthpiece rail' not in s)
 vessel=choose(lambda b,s:b=='vessel');head=choose(lambda b,s:b=='head');face=choose(lambda b,s:b=='head' and s=='face');headnotface=choose(lambda b,s:b=='head' and s!='face'); backtube=choose(lambda b,s:b=='back' and s in ('blowpipe','back mouthpiece','punty_rod','mouthpiece'))
 body=choose(lambda b,s:b in ('torso','pelvis','belt','back','upper_r','upper_l','lower_l','thigh_r','thigh_l','shin_r','shin_l','shoe_r','shoe_l'))
 rightforearm=choose(lambda b,s:b=='lower_r'); leftforearm=choose(lambda b,s:b=='lower_l')
 glove=choose(lambda b,s:b=='grip_r' and any(v in s for v in ['hand','thumb','gripping fingers'])); leftgrip=choose(lambda b,s:b=='grip_l' and any(v in s for v in ['hand','thumb','neck fingers']))
 wrap=choose(lambda b,s:b=='work_pipe' and 'grip wrap' in s); neck=choose(lambda b,s:b=='vessel' and s in ('neck','rolled_lip'))
 apronr=choose(lambda b,s:b=='thigh_r' and any(v in s for v in ('apron','tasset','fold'))); apronl=choose(lambda b,s:b=='thigh_l' and any(v in s for v in ('apron','tasset','fold')))
 bodyv=choose(lambda b,s:b in ('torso','pelvis','belt','back','upper_r','upper_l','lower_r','thigh_r','thigh_l','shin_r','shin_l','shoe_r','shoe_l'))
 changed=choose(lambda b,s:any(x in s for x in ('rolled_work_sleeve','rolled_linen_cuff','seam_on_cuff','elbow inner bridge')))
 groups={'pipe-changed-sleeves':(pipe,changed),'glass-changed-sleeves':(vessel,changed),'backtubes-changed-sleeves':(backtube,changed),'pipe-nonrim-head':(otherpipe,head),'pipe-rim-face':(rail,face),'pipe-rim-otherhead':(rail,headnotface),'pipe-body':(pipe,body),'pipe-rightforearm':(pipe,rightforearm),'glass-head':(vessel,head),'glass-body':(vessel,bodyv),'glass-leftforearm':(vessel,leftforearm),'glass-pipe':(vessel,pipe),'backtube-head':(backtube,head),'glove-wrap-contact':(glove,wrap),'left-neck-contact':(leftgrip,neck),'apron-cross':(apronr,apronl)}
 print(clipname,len(T))
 for key,(a,b) in groups.items():
  best=n.full(len(T),1e9);worst=(1e9,'','',0,'');exactCount=0;broadCount=0
  for A,B in itertools.product(a,b):
   va,vb=A[1],B[1]; g=n.maximum(vb.min(1)-va.max(1),va.min(1)-vb.max(1));d=g.max(1); cand=d<=1e-8
   # Face/rail and designated critical pair provide exact SAT at every native time even if AABB-disjoint.
   if key in ('pipe-rim-face','pipe-rim-otherhead','pipe-nonrim-head','glove-wrap-contact','left-neck-contact') or (A[0]=='work_pipe hot gather' and B[0] in ('boot shaft side guard r','shoe_r toe_box')):cand[:]=True
   exactCount+=int(cand.sum());broadCount+=int((~cand).sum())
   if cand.any():
    sub=lambda x:(x[0],x[1][cand],x[2][cand],x[3][cand],x[4])
    d[cand]=sep(sub(A),sub(B))
   best=n.minimum(best,d);i=d.argmin()
   if d[i]<worst[0]:worst=(float(d[i]),A[0],B[0],float(T[i]),'exactSAT' if cand[i] else 'AABB-sep')
  print(key,len(a)*len(b),int((best<-1e-6).sum()),*worst,'nativeWitness',ids[(clipname,worst[3])],'maxNearestSEPORLower',float(best.max()),'SATpairs',exactCount,'AABBseparatedPairs',broadCount)
 print('prop-floor',min(float(z[1][:,:,1].min()) for z in pipe),min(float(z[1][:,:,1].min()) for z in vessel))
print('pose SHA256',hashlib.sha256(p.read_bytes()).hexdigest())
