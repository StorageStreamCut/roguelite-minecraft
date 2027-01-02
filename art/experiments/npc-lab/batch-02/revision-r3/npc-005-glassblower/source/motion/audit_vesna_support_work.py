"""LAB-005 exact exported bank, 240Hz predeclared sole support and actual glass/pipe/grip clearance landmarks; no native claim."""
from pathlib import Path
import numpy as np,json,hashlib,sys
D=Path(__file__).resolve().parent
bank=Path(sys.argv[1]);out=Path(sys.argv[2]);P=json.loads(bank.read_text('utf8'));C=json.loads((D/'support-predeclared.json').read_text('utf8'))
assert not out.exists()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
M=P['landmarks'];names=list(M);B=np.array([v['bone'] for v in M.values()]);pts=np.array([v['point']+[1.] for v in M.values()])
assert len(M)>=379 and all(n in M for f in C['marks'].values() for seq in f.values() for n in seq)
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
BOTTLE=('bottle_foot','bottle_body','bottle_shoulder','bottle_neck','bottle_rim','bottle_east','bottle_west')
HAIR=('hair_bun','hair_crown','hair_side_part','hair_nape','hairpin','hair_bun_fold')
BACK=('back_blowpipe','back_mouthpiece_0','back_punty','back_mouthpiece_1')
PIPE=('pipe_wrap','pipe_shaft','pipe_throat','pipe_hot_gather','pipe_hot_collar','pipe_tip_ferrule','pipe_glass_facet')
RAILS=tuple('mouth_rail_'+str(i) for i in range(4))
def pair_min(p,A,B):
 return np.stack([sat_many(corners_many(p,a),corners_many(p,b)) for a in A for b in B]).min(axis=0)
def summary(v):return {'sampleCount':len(v),'minSignedSeparation':float(v.min()),'maxSignedSeparation':float(v.max()),'intersectingSamples':int((v< -1e-6).sum())}
def window_summary(p,t,a,b):
 v=(t>=a-1e-8)&(t<=b+1e-8);assert v.any()
 openp=p[:,index('open_mouthpiece')];lip=p[:,index('lips')]
 axis=p[:,index('mouthpiece_forward_1D')]-openp;axis/=np.linalg.norm(axis,axis=1)[:,None]
 out=p[:,index('lips_forward_1D')]-lip;out/=np.linalg.norm(out,axis=1)[:,None]
 delta=np.linalg.norm(openp-lip,axis=1);dot=(axis*out).sum(axis=1)
 rails=np.concatenate([corners_many(p,r)[:,[2,3,6,7],:] for r in RAILS],axis=1)
 hole=rails.mean(axis=1);holeError=np.linalg.norm(hole-openp,axis=1)
 plane=np.einsum('nki,ni->nk',rails-lip[:,None,:],out).min(axis=1)
 return {'samples':int(v.sum()),'openingToLipMin':float(delta[v].min()),'openingToLipMax':float(delta[v].max()),'axisDotMin':float(dot[v].min()),'axisDotMax':float(dot[v].max()),'actualRailTopCenterErrorMax':float(holeError[v].max()),'closestRailRimPlaneMin':float(plane[v].min()),'closestRailRimPlaneMax':float(plane[v].max()),'passes':bool(delta[v].max()<=C['blow']['maxOpeningToLipsBlocks'] and dot[v].max()<=C['blow']['maximumNormalDot'] and plane[v].min()>=-C['blow']['maxShallowRimFacePlanePenetrationBlocks'] and plane[v].max()<=C['blow']['maximumRimPlaneGapBlocks'])}
R={}
for n,clip in P['clips'].items():
 d=clip['duration'];ts=np.linspace(0,d,round(d*240)+1);m=[];roots=[]
 for t in ts:
  a,r=sample(clip,t);m.append(a);roots.append(r)
 m=np.array(m);rr=np.array(roots);assert np.isfinite(m).all()
 floor=[m[:,[index('welt_bottom_'+f+'_'+str(i)) for i in range(4)],1].min(axis=1) for f in ('r','l')]
 W=[]
 for w in C['windows'].get(n,[]):
  a,b=np.array(w['normalized'])*d;valid=(ts>=a-1e-8)&(ts<=b+1e-8);ix=[index(k) for k in C['marks'][w['foot']][w['kind']]];q=m[valid][:,ix,:];assert len(q)>1
  dev=np.max(np.linalg.norm(q-q[0],axis=2));fy=np.max(np.abs(q[:,:,1]));W.append(dict(w,samples=len(q),maxAnchorDrift=float(dev),maxFloorAbs=float(fy),passes=bool(dev<=C['maximumTotalAnchorDisplacementBlocks'] and fy<=C['maximumAbsoluteFloorErrorBlocks'])))
 paired=[np.linalg.norm(m[:,index(k)]-m[:,index(k.replace('_parent','_child'))],axis=1).max() for k in names if k.endswith('_parent') and k.replace('_parent','_child') in M]
 L=pair_min(m,('left_palm','left_thumb','left_fingers'),('bottle_neck','bottle_rim'))
 G=pair_min(m,('right_palm','right_thumb','right_glove'),('pipe_wrap',))
 glassHead=pair_min(m,BOTTLE,('face','nose')+HAIR)
 backHair=pair_min(m,BACK,HAIR)
 pipeHead=pair_min(m,PIPE,('face','nose')+HAIR)
 railsNose=pair_min(m,RAILS,('nose',)+HAIR)
 pipeFloor=np.concatenate([corners_many(m,k) for k in PIPE+RAILS],axis=1)[:,:,1].min(axis=1)
 R[n]=dict(samples=len(ts),allMarksFinite=True,maxPairedJointPivotMismatch=float(max(paired)),minSoleY=float(min(np.min(floor[0]),np.min(floor[1]))),maxLowestSupportY=float(np.max(np.minimum(floor[0],floor[1]))),rootStart=rr[0].tolist(),rootEnd=rr[-1].tolist(),windows=W,actualHeldVesselGripSAT=summary(L),actualRightGlovePipeWrapSAT=summary(G),actualBottleHeadClearance=summary(glassHead),actualBackTubesHairClearance=summary(backHair),actualPipeNonMouthHeadClearance=summary(pipeHead),actualMouthRailsNoseHairClearance=summary(railsNose),actualPipeMinimumVertexYBlocks=float(pipeFloor.min()))
 if n=='inspect_glass':
  R[n]['heldGlassFocus']={}
  for k in ('primary','secondary'):
   a,b=C['inspect'][k];v=(ts>=a-1e-8)&(ts<=b+1e-8);R[n]['heldGlassFocus'][k]=summary(glassHead[v])
 if n=='blow_test':
  R[n]['mouthpieceContact']={k:window_summary(m,ts,*C['blow'][k]) for k in ('contact','breath','roll')}

bad=[(n,w) for n,v in R.items() for w in v['windows'] if not w['passes']]
result={'scope':'actual exported bank source math240Hz, no game claim','poseSHA256':sha(bank),'motionSHA256':P['motionSHA256'],'predeclaredSHA256':sha(D/'support-predeclared.json'),'landmarkCount':len(M),'clips':R,'maxDeclaredWindowFloorError':max(w['maxFloorAbs'] for v in R.values() for w in v['windows']),'maxDeclaredWindowDrift':max(w['maxAnchorDrift'] for v in R.values() for w in v['windows']),'failedDeclaredWindows':bad}
out.write_text(json.dumps(result,indent=2),'utf8')
print(json.dumps({k:v for k,v in result.items() if k!='clips'}));print(json.dumps({n:{k:v for k,v in rr.items() if k not in ('windows',)} for n,rr in R.items()}));print('SHA256',sha(out))
