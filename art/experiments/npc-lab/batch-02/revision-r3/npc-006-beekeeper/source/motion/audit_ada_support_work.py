"""LAB-006 exact exported bank, 240Hz predeclared sole support and actual articulated bellows/comb/grip clearance landmarks; no native claim."""
from pathlib import Path
import numpy as np,json,hashlib,sys
D=Path(__file__).resolve().parent
bank=Path(sys.argv[1]);out=Path(sys.argv[2]);P=json.loads(bank.read_text('utf8'));C=json.loads((D/'support-predeclared.json').read_text('utf8'))
assert not out.exists()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
M=P['landmarks'];names=list(M);B=np.array([v['bone'] for v in M.values()]);pts=np.array([v['point']+[1.] for v in M.values()])
assert len(M)>=649 and all(n in M for f in C['marks'].values() for seq in f.values() for n in seq)
def index(n):return names.index(n)
def sample(clip,t):
 fs=clip['frames'];ts=np.array([x['t'] for x in fs]);lo=max(0,min(np.searchsorted(ts,t,side='right')-1,len(fs)-2));a,b=fs[lo],fs[lo+1];u=np.clip((t-a['t'])/(b['t']-a['t']),0,1)
 skin=(np.array(a['skin'])*(1-u)+np.array(b['skin'])*u).reshape(len(P['bones']),3,4);root=np.array(a['root'])*(1-u)+np.array(b['root'])*u
 marks=np.einsum('mij,mj->mi',skin[B],pts);ang=np.deg2rad(root[3]);co,si=np.cos(ang),np.sin(ang);R=np.array([[co,0,si],[0,1,0],[-si,0,co]])
 return marks@R.T+root[:3],root
def corners(p,n):return p[[index(n+'_corner_'+str(i)) for i in range(8)]]
def shape(v):
 c=v.mean(axis=0);e=np.array([v[4]-v[0],v[2]-v[0],v[1]-v[0]])*.5
 n=np.array([np.cross(e[1],e[2]),np.cross(e[2],e[0]),np.cross(e[0],e[1])])
 return c,e,n
def sat(A,B):
 a,e,n=shape(A);b,f,m=shape(B);axes=np.concatenate([n,m,np.cross(e[:,None,:],f[None,:,:]).reshape(9,3)]);lens=np.linalg.norm(axes,axis=1);axes=axes[lens>1e-10]/lens[lens>1e-10,None]
 return float(np.max(np.abs(axes@(b-a))-np.abs(axes@e.T).sum(axis=1)-np.abs(axes@f.T).sum(axis=1)))
def sat_many(A,B):
 def shape_batch(v):
  c=v.mean(axis=1);e=np.stack([v[:,4]-v[:,0],v[:,2]-v[:,0],v[:,1]-v[:,0]],axis=1)*.5
  n=np.stack([np.cross(e[:,1],e[:,2]),np.cross(e[:,2],e[:,0]),np.cross(e[:,0],e[:,1])],axis=1)
  return c,e,n
 a,e,n=shape_batch(A);b,f,m=shape_batch(B)
 axes=np.concatenate([n,m,np.cross(e[:,:,None,:],f[:,None,:,:]).reshape(len(A),9,3)],axis=1);lens=np.linalg.norm(axes,axis=2);valid=lens>1e-10;axes/=np.where(valid,lens,1.)[:,:,None]
 g=np.abs(np.einsum('nai,ni->na',axes,b-a))-np.abs(np.einsum('nai,nei->nae',axes,e)).sum(axis=2)-np.abs(np.einsum('nai,nei->nae',axes,f)).sum(axis=2);g[~valid]=-1e8
 return g.max(axis=1)
def corners_many(p,n):return p[:,[index(n+'_corner_'+str(i)) for i in range(8)]]
COMB=('comb_handle','comb_top','comb_bottom','comb_side_l','comb_side_r','comb_relief','comb_wax_edge','comb_peg','comb_wax_0','comb_wax_1','comb_wax_2','comb_wax_3','comb_wax_4','comb_pin')
SMOKER=('smoker_handle','smoker_neck','smoker_cylinder','smoker_side_r','smoker_side_l','smoker_base','smoker_top_hoop','smoker_lid','smoker_spout','smoker_return','smoker_heat_guard','nozzle_lip','nozzle_rail_0','nozzle_rail_1','nozzle_rail_2','bellows_mount','hinge_rail','bellows_folded','bellows_cheek','bellows_paddle','bellows_lever','bellows_outer_rail','bellows_pleat_0','bellows_pleat_1','bellows_pleat_2')
HEAD=('portrait','nose_bridge','nose_tip','cheek_l','cheek_r','veil_chin','veil_front_l','veil_front_r','veil_cheek_l','veil_cheek_r','brim_shelf','brim_front','brim_l','brim_r','hat_crown','hat_crown_mid','hat_crown_tip','veil_back','veil_rolled')
RAILS=('nozzle_lip','nozzle_rail_0','nozzle_rail_1','nozzle_rail_2')
def pair_min(p,A,B):
 return np.stack([sat_many(corners_many(p,a),corners_many(p,b)) for a in A for b in B]).min(axis=0)
def summary(v,ts):
 i=int(v.argmin());return {'sampleCount':len(v),'minSignedSeparation':float(v.min()),'maxSignedSeparation':float(v.max()),'minimumTime':float(ts[i]),'intersectingSamples':int((v< -1e-6).sum())}
def unitrows(v):return v/np.linalg.norm(v,axis=1)[:,None]
def pump_values(m):
 a=corners_many(m,'bellows_cheek');b=corners_many(m,'bellows_mount')
 angle=np.degrees(np.arccos(np.clip((unitrows(a[:,2]-a[:,0])*unitrows(b[:,2]-b[:,0])).sum(axis=1),-1,1)))
 closure=11-angle
 gap=np.linalg.norm(m[:,index('outer_board')]-m[:,index('inner_board')],axis=1)
 contact=pair_min(m,('pump_thumb_pad',),('bellows_paddle',))
 proximal=pair_min(m,('pump_thumb_prox',),('bellows_paddle',))
 hinge=np.linalg.norm(m[:,index('bellows_pivot')]-m[:,index('hinge_rail')],axis=1)
 hole=m[:,index('nozzle_hollow_axis')];axis=unitrows(m[:,index('nozzle_forward_1D')]-hole)
 rails=np.concatenate([corners_many(m,k)[:,[2,3,6,7],:] for k in RAILS],axis=1)
 actualHole=rails.mean(axis=1);holeErr=np.linalg.norm(hole-actualHole,axis=1)
 actualAxis=unitrows(corners_many(m,'nozzle_lip')[:,2]-corners_many(m,'nozzle_lip')[:,0])
 axisDot=(actualAxis*axis).sum(axis=1)
 comb=(axis*unitrows(m[:,index('comb_work_face')]-hole)).sum(axis=1)
 face=(axis*unitrows(m[:,index('face_witness')]-hole)).sum(axis=1)
 return dict(closure=closure,boardGap=gap,thumbPaddleSAT=contact,proximalPaddleSAT=proximal,hingeDrift=hinge,hollowAxisDot=axisDot,actualRimHoleError=holeErr,nozzleDotComb=comb,nozzleDotFace=face)
def vals(pv,v,t):
 return {k:{'min':float(q[v].min()),'max':float(q[v].max()),'minTime':float(t[v][q[v].argmin()]),'maxTime':float(t[v][q[v].argmax()])} for k,q in pv.items()}
R={}

for n,clip in P['clips'].items():
 d=clip['duration'];ts=np.unique(np.r_[np.linspace(0,d,round(d*240)+1),[f['t'] for f in clip['frames']]]);m=[];roots=[]
 for t in ts:
  a,r=sample(clip,t);m.append(a);roots.append(r)
 m=np.array(m);rr=np.array(roots);assert np.isfinite(m).all()
 floor=[m[:,[index('sole_bottom_'+f+'_'+str(i)) for i in range(4)],1].min(axis=1) for f in ('r','l')]
 W=[]
 for w in C['windows'].get(n,[]):
  a,b=np.array(w['normalized'])*d;valid=(ts>=a-1e-8)&(ts<=b+1e-8);ix=[index(k) for k in C['marks'][w['foot']][w['kind']]];q=m[valid][:,ix,:];assert len(q)>1
  dev=np.max(np.linalg.norm(q-q[0],axis=2));fy=np.max(np.abs(q[:,:,1]));W.append(dict(w,samples=len(q),maxAnchorDrift=float(dev),maxFloorAbs=float(fy),passes=bool(dev<=C['maximumTotalAnchorDisplacementBlocks'] and fy<=C['maximumAbsoluteFloorErrorBlocks'])))
 paired=[np.linalg.norm(m[:,index(k)]-m[:,index(k.replace('_parent','_child'))],axis=1).max() for k in names if k.endswith('_parent') and k.replace('_parent','_child') in M]
 L=pair_min(m,('left_palm','left_thumb','left_fingers'),('comb_handle','comb_top'))
 G=pair_min(m,('right_palm','right_fingers'),('smoker_handle','smoker_neck','smoker_return'))
 combHead=pair_min(m,COMB,HEAD);smokerHead=pair_min(m,SMOKER,HEAD);smokerComb=pair_min(m,SMOKER,COMB)
 combFloor=np.concatenate([corners_many(m,k) for k in COMB],axis=1)[:,:,1].min(axis=1)
 smokerFloor=np.concatenate([corners_many(m,k) for k in SMOKER],axis=1)[:,:,1].min(axis=1)
 pv=pump_values(m)
 R[n]=dict(samples=len(ts),allMarksFinite=True,maxPairedJointPivotMismatch=float(max(paired)),minSoleY=float(min(np.min(floor[0]),np.min(floor[1]))),maxLowestSupportY=float(np.max(np.minimum(floor[0],floor[1]))),rootStart=rr[0].tolist(),rootEnd=rr[-1].tolist(),windows=W,actualHeldCombGripSAT=summary(L,ts),actualRightGloveSmokerHandleSAT=summary(G,ts),actualCombHeadClearance=summary(combHead,ts),actualSmokerHeadClearance=summary(smokerHead,ts),actualSmokerCombClearance=summary(smokerComb,ts),actualCombMinimumVertexYBlocks=float(combFloor.min()),actualCombMinimumTime=float(ts[combFloor.argmin()]),actualSmokerMinimumVertexYBlocks=float(smokerFloor.min()),actualSmokerMinimumTime=float(ts[smokerFloor.argmin()]),actualMechanism=vals(pv,np.ones(len(ts),dtype=bool),ts))
 if n=='work_bellows':
  W={}
  for k in ['firstHold','secondHold','firstStroke','secondStroke']:
   a,b=C['pump'][k];v=(ts>=a-1e-8)&(ts<=b+1e-8);W[k]={'samples':int(v.sum()),'measurements':vals(pv,v,ts)}
  v=pv['closure']>1;W['actualClosingOver1Deg']={'samples':int(v.sum()),'measurements':vals(pv,v,ts)}
  R[n]['bellowsIntervals']=W
 print(n,'samples',len(ts),'all windows',sum(w['passes'] for w in R[n]['windows']),'/',len(R[n]['windows']), 'grip',L.max(),G.max(),'comb/head',combHead.min(),'smoker/head',smokerHead.min(),'smokerComb',smokerComb.min(),flush=True)

bad=[(n,w) for n,v in R.items() for w in v['windows'] if not w['passes']]
result={'scope':'actual exported Ada 649 marks source math240Hz plus authored bake times, NOT game claim','poseSHA256':sha(bank),'motionSHA256':P['motionSHA256'],'predeclaredSHA256':sha(D/'support-predeclared.json'),'landmarkCount':len(M),'clips':R,'maxDeclaredWindowFloorError':max(w['maxFloorAbs'] for v in R.values() for w in v['windows']),'maxDeclaredWindowDrift':max(w['maxAnchorDrift'] for v in R.values() for w in v['windows']),'failedDeclaredWindows':bad}
out.write_text(json.dumps(result,indent=2),'utf8')
print(json.dumps({k:v for k,v in result.items() if k!='clips'}));print(json.dumps(R['work_bellows']['bellowsIntervals']));print('SHA256',sha(out))

