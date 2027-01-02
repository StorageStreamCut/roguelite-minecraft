from pathlib import Path
import numpy as np,json,csv,hashlib,math,sys
r=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
s=r/'scratch/ada-R3-recovery-20270102';stage=s/'motion/capture-candidate-A'
p=s/'stage-ada-r3-A-b52/runtime/pose.json'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
P=json.loads(p.read_bytes());C=json.loads((s/'motion/support-predeclared.json').read_bytes());rec=json.loads((stage/'install-receipt.json').read_bytes())
assert sha(p)==rec['poseSHA256']=='78ab8bed4b304ab843643965d31fedc5dae64c265d1790aa4c9d99bd2ddeb419'
assert P['sourceBlendSHA256']==rec['sourceBlendSHA256'] and P['motionSHA256']==rec['motionSHA256']
prefix=rec['takeKeyPrefix'];names=list(P['landmarks']);idx={n:i for i,n in enumerate(names)};B=np.array([v['bone'] for v in P['landmarks'].values()]);pts=np.array([v['point'] for v in P['landmarks'].values()])
assert len(names)==649
clips={}
for n,c in P['clips'].items():
 T=np.array([x['t'] for x in c['frames']],float);M=np.array([x['skin'] for x in c['frames']],float).reshape(-1,len(P['bones']),3,4);root=np.array([x['root'] for x in c['frames']]);clips[n]=(T,M,root)
def interp(n,t):
 T,M,R=clips[n];i=np.clip(np.searchsorted(T,t,'right')-1,0,len(T)-2);u=np.clip((t-T[i])/(T[i+1]-T[i]),0,1)
 return M[i]*(1-u[:,None,None,None])+M[i+1]*u[:,None,None,None], R[i]*(1-u[:,None])+R[i+1]*u[:,None]
def compose(a,b):
 c=np.cos(np.deg2rad(a[3]));d=np.sin(np.deg2rad(a[3]));return b@np.array([[c,0,-d,0],[0,1,0,0],[d,0,c,0],[0,0,0,1]])+a
def schedule(variant):
 out=[];t=0.;root=np.zeros(4)
 for st in P['playlist']:
  n='turn_right' if variant=='turn_right' and st['clip']=='turn' else st['clip'];dur=min(st.get('duration',P['clips'][n]['duration']),P['clips'][n]['duration'])
  for i in range(st.get('repeat',1)):
   out.append((n,t,t+dur,root.copy()));t+=dur;root=compose(root,interp(n,np.array([dur]))[1])[0]
 return out
def expected_root(t,variant):
 result=np.empty((len(t),4));assigned=np.zeros(len(t),bool);sch=schedule(variant)
 for i,(n,a,b,base) in enumerate(sch):
  sel=(t>=a-1e-7)&(t<b-1e-8 if i<len(sch)-1 else t<=b+1e-6)&~assigned
  if sel.any():result[sel]=compose(base,interp(n,t[sel]-a)[1]);assigned|=sel
 assert assigned.all(),t[~assigned]
 return result
def unit(x):return x/np.linalg.norm(x,axis=-1)[...,None]
def corners(m,n):return m[:,[idx[n+'_corner_'+str(i)] for i in range(8)]]
def box(v):
 e=np.stack([v[:,i]-v[:,0] for i in [1,2,4]],axis=1)*.5
 return v.mean(1),e,np.cross(e[:,[1,2,0]],e[:,[2,0,1]])
def sat(a,b):
 c,e,n=a;d,f,k=b;A=np.concatenate([n,k,np.cross(e[:,:,None,:],f[:,None,:,:]).reshape(len(c),9,3)],axis=1);l=np.linalg.norm(A,axis=2);v=l>1e-10;A=A/np.where(v,l,1)[:,:,None]
 g=np.abs(np.einsum('tki,ti->tk',A,d-c))-np.abs(np.einsum('tki,tji->tkj',A,e)).sum(2)-np.abs(np.einsum('tki,tji->tkj',A,f)).sum(2)
 return np.where(v,g,-np.inf).max(1)
COMB=('comb_handle','comb_top','comb_bottom','comb_side_l','comb_side_r','comb_relief','comb_wax_edge','comb_peg','comb_wax_0','comb_wax_1','comb_wax_2','comb_wax_3','comb_wax_4','comb_pin')
SMOKER=('smoker_handle','smoker_neck','smoker_cylinder','smoker_side_r','smoker_side_l','smoker_base','smoker_top_hoop','smoker_lid','smoker_spout','smoker_return','smoker_heat_guard','nozzle_lip','nozzle_rail_0','nozzle_rail_1','nozzle_rail_2','bellows_mount','hinge_rail','bellows_folded','bellows_cheek','bellows_paddle','bellows_lever','bellows_outer_rail','bellows_pleat_0','bellows_pleat_1','bellows_pleat_2')
HEAD=('portrait','nose_bridge','nose_tip','cheek_l','cheek_r','veil_chin','veil_front_l','veil_front_r','veil_cheek_l','veil_cheek_r','brim_shelf','brim_front','brim_l','brim_r','hat_crown','hat_crown_mid','hat_crown_tip','veil_back','veil_rolled')
PALM=('left_palm','left_thumb','left_fingers','right_palm','right_fingers','pump_thumb_pad','pump_thumb_prox')
allgroups=set(COMB+SMOKER+HEAD+PALM)
def pmin(boxes,A,B):
 g=np.full(len(next(iter(boxes.values()))[0]),np.inf)
 for a in A:
  for b in B:g=np.minimum(g,sat(boxes[a],boxes[b]))
 return g
def stats(v):return {'min':float(v.min()),'max':float(v.max())}
def pump(m,boxes):
 a=corners(m,'bellows_cheek');b=corners(m,'bellows_mount')
 angle=11-np.degrees(np.arccos(np.clip(np.sum(unit(a[:,2]-a[:,0])*unit(b[:,2]-b[:,0]),1),-1,1)))
 V=lambda n:m[:,idx[n]]
 center=V('nozzle_hollow_axis');direction=unit(V('nozzle_forward_1D')-center)
 dot=lambda n:np.sum(direction*unit(V(n)-center),1)
 return dict(closure=angle,boardGap=np.linalg.norm(V('outer_board')-V('inner_board'),axis=1),thumbSAT=sat(boxes['pump_thumb_pad'],boxes['bellows_paddle']),hinge=np.linalg.norm(V('bellows_pivot_parent')-V('bellows_pivot_child'),axis=1),dotComb=dot('comb_work_face'),dotFace=dot('face_witness'))
def floor_windows(m,t,clip,local,variant):
 result=[];groups=np.round(t-local,4)
 for n,g in set(zip(clip,groups)):
  dur=P['clips'][n]['duration']
  for w in C['windows'][n]:
   a,b=np.array(w['normalized'])*dur;v=(clip==n)&(groups==g)&(local>=a-1e-8)&(local<=b+1e-8)
   if not v.any():continue
   marks=[idx[k] for k in C['marks'][w['foot']][w['kind']]];q=m[v][:,marks,:];drift=float(np.linalg.norm(q-q[0],axis=2).max());floor=float(abs(q[:,:,1]-91).max())
   assert floor<=C['maximumAbsoluteFloorErrorBlocks'] and drift<=C['maximumTotalAnchorDisplacementBlocks'],(n,g,w,floor,drift)
   result.append(dict(w,clip=n,section=float(g),frames=len(q),maxFloor=floor,maxDrift=drift))
 return result
def inspect(label):
 d=r/'evidence'/(prefix+label);I=json.loads((d/'identity.json').read_bytes());variant=I['variant']
 assert I['asset']==rec['asset'] and all(I[k]==rec[k] for k in ('sourceBlendSHA256','motionSHA256','poseSHA256','atlasSHA256'))
 rows=[];M=[]
 with (d/'frames.csv').open(encoding='utf-8-sig',newline='') as f:
  rd=csv.reader(f);header=next(rd);assert len(header)==1973
  assert header[26:]==[n+'_'+k for n in names for k in 'xyz']
  for row in rd:
   assert len(row)==1973
   rows.append(dict(zip(header[:26],row[:26])));M.append(np.fromstring(','.join(row[26:]),sep=',').reshape(649,3))
 m=np.array(M);assert np.isfinite(m).all()
 t=np.array([float(x['source_sec']) for x in rows]);local=np.array([float(x['clip_sec']) for x in rows]);clip=np.array([x['clip'] for x in rows])
 actual_root=np.array([[float(x['root_'+a]) for a in ('x','y','z','yaw')] for x in rows])
 root=expected_root(t,variant)+np.array([.5,91,.5,0]);rooterr=float(np.max(abs(root[:,:3]-actual_root[:,:3])));yawerr=float(np.max(abs(root[:,3]-actual_root[:,3])));assert rooterr<3e-6 and yawerr<1e-4,(rooterr,yawerr)
 parity=0.
 for n in set(clip):
  indices=np.flatnonzero(clip==n)
  for start in range(0,len(indices),300):
   ix=indices[start:start+300];S,_=interp(n,local[ix]);SB=S[:,B];V=np.einsum('tmij,mj->tmi',SB[:,:,:,:3],pts)+SB[:,:,:,3]
   a=np.deg2rad(actual_root[ix,3]);c=np.cos(a)[:,None];z=np.sin(a)[:,None]
   W=np.stack([c*V[:,:,0]+z*V[:,:,2],V[:,:,1],-z*V[:,:,0]+c*V[:,:,2]],axis=2)+actual_root[ix,None,:3]
   parity=max(parity,float(abs(W-m[ix]).max()))
 assert parity<3e-6,parity
 keys={'source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','pose_sha256':'poseSHA256','atlas_sha256':'atlasSHA256'}
 sr=list(csv.DictReader((r/'evidence'/(prefix+label+'-server.csv')).open(encoding='utf-8-sig')))
 assert len(set((x['entity_id'],x['epoch']) for x in rows))==1 and len(set((x['id'],x['epoch']) for x in sr))==1
 assert (rows[0]['entity_id'],rows[0]['epoch'])==(sr[0]['id'],sr[0]['epoch'])
 assert all(x['asset']==rec['asset'] and x['variant']==variant and all(x[k]==rec[v] for k,v in keys.items()) for x in rows+sr)
 st=np.array([float(x['sec']) for x in sr]);Sroot=np.array([[float(x[k]) for k in ('x','y','z','yaw')] for x in sr]);sexp=expected_root(st,variant);sexp[:,3]*=-1;sexp+=np.array([.5,91,.5,0])
 serr=float(abs(sexp[:,:3]-Sroot[:,:3]).max());syawerr=float(abs(sexp[:,3]-Sroot[:,3]).max());assert serr<3e-6 and syawerr<1e-4,(serr,syawerr)
 windows=floor_windows(m,t,clip,local,variant)
 soles=[m[:,[idx['sole_bottom_'+f+'_'+str(i)] for i in range(4)],1].min(1)-91 for f in ('r','l')]
 V=lambda n:m[:,idx[n]]
 paired=max(float(np.linalg.norm(V(k)-V(k.replace('_parent','_child')),axis=1).max()) for k in names if k.endswith('_parent') and k.replace('_parent','_child') in idx)
 boxes={n:box(corners(m,n)) for n in allgroups}
 left=pmin(boxes,PALM[:3],('comb_handle','comb_top'));right=pmin(boxes,PALM[3:5],('smoker_handle','smoker_neck','smoker_return'))
 assert left.max()<0 and right.max()<0
 ch=pmin(boxes,COMB,HEAD);sh=pmin(boxes,SMOKER,HEAD);sc=pmin(boxes,SMOKER,COMB)
 assert min(ch.min(),sh.min(),sc.min())>0
 combFloor=min(float(corners(m,n)[:,:,1].min()-91) for n in COMB);smokFloor=min(float(corners(m,n)[:,:,1].min()-91) for n in SMOKER);assert min(combFloor,smokFloor)>0
 pv=pump(m,boxes);assert (pv['thumbSAT']<0).all() and pv['hinge'].max()<1e-5
 active=(clip=='work_bellows')&(pv['closure']>1)
 if active.any():assert pv['dotComb'][active].min()>=.93 and pv['dotFace'][active].max()<=.8
 pumpstats={k:stats(q) for k,q in pv.items()}
 activeStats={k:stats(q[active]) for k,q in pv.items()} if active.any() else {}
 intervals={}
 for n in ['firstHold','secondHold','firstStroke','secondStroke']:
  a,b=C['pump'][n];sel=(clip=='work_bellows')&(local>=a)&(local<=b)
  if sel.any():intervals[n]={'samples':int(sel.sum()),'measurements': {k:stats(q[sel]) for k,q in pv.items()}}
 cameras=np.array([[float(x['cam_'+a]) for a in 'xyz'] for x in rows]);cam=float(np.linalg.norm(cameras-cameras[0],axis=1).max())
 if label.startswith('path-'):assert cam<1e-7 and abs(actual_root[-1,2]-actual_root[0,2]-2.646)<1e-5 and abs(actual_root[-1,3])==54
 metrics=json.loads((d/'capture-metrics.json').read_bytes());assert metrics['framesCaptured']==len(t) and metrics['writerErrors']==0
 assert (np.diff(t)>0).all()
 wall=float(rows[-1]['wall_ms'])/1000;speed=float(I['speed'])
 res={'identity':I,'frames':len(rows),'fields':len(header),'markMaxWorldAxisError':parity,'rootMaxAxisErrorBlocks':rooterr,'rootYawErrorDegrees':yawerr,'serverRootMaxAxisErrorBlocks':serr,'serverYawErrorDegrees':syawerr,'pairedPivotMax':paired,'nativeSourceStart':float(t[0]),'nativeSourceEnd':float(t[-1]),'maxSourceGap':float(np.diff(t).max()),'nativeWallSpan':wall,'speed':speed,'cameraMaxDisplacement':cam,'rootDelta':(actual_root[-1]-actual_root[0]).tolist(),'serverRootDelta':(Sroot[-1]-Sroot[0]).tolist(),'supportWindows':windows,'soleMinFloor':float(min(x.min() for x in soles)),'maxLowestSupport':float(np.minimum(*soles).max()),'leftGripSAT':stats(left),'rightGripSAT':stats(right),'combHeadSAT':stats(ch),'smokerHeadSAT':stats(sh),'smokerCombSAT':stats(sc),'combFloorMin':combFloor,'smokerFloorMin':smokFloor,'mechanism':pumpstats,'activePumpRows':int(active.sum()),'activePump':activeStats,'pumpIntervals':intervals,'framesCSVSHA256':sha(d/'frames.csv'),'serverCSVSHA256':sha(r/'evidence'/(prefix+label+'-server.csv'))}
 out=s/'qa'/('native-independent-telemetry-'+label+'.json')
 if out.exists():assert json.loads(out.read_bytes())==res
 else:out.write_text(json.dumps(res,indent=2),encoding='utf-8')
 print(label,len(t),'world',parity,'route',res['rootDelta'],'support',len(windows),'grips',left.max(),right.max(),'prop min',ch.min(),sh.min(),sc.min(),'active',active.sum(),'receipt',sha(out),flush=True)
labels=['path-main-1x','path-opposite-1x','body-main-1x','path-main-025x','path-opposite-025x','body-main-025x','feet-walk-025x','feet-brake-turn-main-025x','feet-brake-turn-opposite-025x','comb-detail-1x','comb-detail-025x','smoker-wide-1x','smoker-wide-025x','pump-detail-1x','pump-detail-025x']
for label in sys.argv[1:] or labels:assert label in labels;inspect(label)
