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
marks=list(P['landmarks']); markbi=n.array([P['landmarks'][k]['bone'] for k in marks]); markpts=n.array([P['landmarks'][k]['point'] for k in marks]); markcols=[f'{k}_{a}' for k in marks for a in 'xyz']
markmax=0.; markworst=None; lipmin=1e9; lipwitness=None; gatherfloor=1e9; lipaxis=None; gripdmax=[0.,0.]
def skinat(k,ts):
 fs=P['clips'][k]['frames'];tt=n.array([a['t'] for a in fs]); ii=n.clip(n.searchsorted(tt,ts,'right')-1,0,len(tt)-2); ff=n.clip((ts-tt[ii])/(tt[ii+1]-tt[ii]),0,1); skins=n.array([a['skin'] for a in fs]).reshape(-1,len(N),3,4);return skins[ii]+(skins[ii+1]-skins[ii])*ff[:,None,None,None]
for d in sorted(ev.glob('Vesna-R3-A-7ee65658-*')):
 if not d.is_dir():continue
 status=(d/'status.txt').read_text().strip();assert status.startswith('complete'),(d,status)
 f=d/'frames.csv';rows=list(csv.DictReader(f.open()));ident=json.loads((d/'identity.json').read_bytes());count=int(status.split()[1]); assert len(rows)==count
 assert ident['atlasSHA256']=='284d69ee1c41889d117c04100d404ba443dcd01d1f9c299787a3ee561e8c24d9' and ident['poseSHA256']=='b2a10f0cf558a8ddd0011ea3d3551c789e58544c45ab503172fc1974379c2ff7' and ident['poseSHA256']==hashlib.sha256(p.read_bytes()).hexdigest() and ident['sourceBlendSHA256']==P['sourceBlendSHA256'] and ident['motionSHA256']==P['motionSHA256']
 nfiles=sum(1 for x in d.glob('*.png') if x.stem.isdigit());assert nfiles==count,(d,nfiles,count)
 takes[d.name]=count;total+=count
 assert all(k in rows[0] for k in markcols)
 for clipname in set(x['clip'] for x in rows):
  rr=[x for x in rows if x['clip']==clipname]
  for a in range(0,len(rr),128):
   sub=rr[a:a+128];ts=n.array([float(x['clip_sec']) for x in sub]);sk=skinat(clipname,ts);skm=sk[:,markbi];local=n.einsum('twij,wj->twi',skm[:,:,:,:3],markpts)+skm[:,:,:,3]; yaw=n.radians([float(x['root_yaw']) for x in sub]);co=n.cos(yaw)[:,None];si=n.sin(yaw)[:,None]; world=n.stack((co*local[:,:,0]+si*local[:,:,2],local[:,:,1],-si*local[:,:,0]+co*local[:,:,2]),axis=2);world+=n.array([[float(x['root_'+u]) for u in 'xyz'] for x in sub])[:,None,:];actual=n.array([[float(x[k]) for k in markcols] for x in sub]).reshape(len(sub),len(marks),3);error=n.linalg.norm(world-actual,axis=2);f,m=n.unravel_index(error.argmax(),error.shape)
   if error[f,m]>markmax:markmax=float(error[f,m]);markworst=(d.name,sub[f]['frame'],marks[m],float(ts[f]))
   def q(k):return actual[:,marks.index(k),:]
   gatherfloor=min(gatherfloor,min(float(q(f'pipe_hot_gather_corner_{i}')[:,1].min())-91 for i in range(8)))
   gripdmax[0]=max(gripdmax[0],float(n.linalg.norm(q('right_glove_contact')-q('pipe_wrap'),axis=1).max()));gripdmax[1]=max(gripdmax[1],float(n.linalg.norm(q('left_fingers')-q('bottle_neck'),axis=1).max()))
   if clipname=='blow_test':
    lip=n.linalg.norm(q('lips')-q('open_mouthpiece'),axis=1);f=int(lip.argmin())
    if lip[f]<lipmin:
     lipmin=float(lip[f]);lipwitness=(d.name,sub[f]['frame'],sub[f]['source_sec']);u=q('mouthpiece_forward_1D')[f]-q('open_mouthpiece')[f];v=q('lips_forward_1D')[f]-q('lips')[f];lipaxis=float(u@v/n.linalg.norm(u)/n.linalg.norm(v))
 for r in rows:
  assert r['pose_sha256']==ident['poseSHA256'] and r['atlas_sha256']==ident['atlasSHA256'] and r['source_blend_sha256']==ident['sourceBlendSHA256'] and r['motion_sha256']==ident['motionSHA256']
  t=float(r['clip_sec']); k=r['clip'];T0[k].add(t);ids.setdefault((k,t),(d.name,r['frame']))
  feet=[min(float(r[f'{a}_{s}_{i}_y']) for a in ('welt_bottom',) for i in range(4))-91 for s in 'rl']
  floorMin=min(floorMin,*feet);floorSupportMax=max(floorSupportMax,min(feet))
  for j in ('shoulder','knee','ankle','elbow','wrist'):
   for s in 'rl':
    dist=sum((float(r[f'{j}_{s}_parent_{a}'])-float(r[f'{j}_{s}_child_{a}']))**2 for a in 'xyz')**.5;pivErr=max(pivErr,dist)
print('allMarkWorldParity',len(marks),total*len(marks),markmax,markworst,'lipMin',lipmin,lipwitness,'lipAxisDot',lipaxis,'gatherFloor',gatherfloor,'gripMarkerMax',gripdmax)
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
 floor={s:min(float(x[1][:,:,1].min()) for x in rr if x[0].endswith('welt')) for s,rr in [('r',r),('l',l)]}
 print(name,len(T),results,'minFloor',floor)
print('pose SHA256',hashlib.sha256(p.read_bytes()).hexdigest(),'parts',[(s,len(sides[s])) for s in 'rl'])
