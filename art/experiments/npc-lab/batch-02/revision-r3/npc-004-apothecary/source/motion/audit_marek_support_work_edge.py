"""LAB-004 exact exported bank, 240Hz predeclared sole support and actual optical/cork/grip landmarks; no native claim."""
from pathlib import Path
import numpy as np,json,hashlib,sys
D=Path(__file__).resolve().parent
bank=Path(sys.argv[1]);out=Path(sys.argv[2]);P=json.loads(bank.read_text('utf8'));C=json.loads((D/'support-predeclared-edge.json').read_text('utf8'))
assert not out.exists()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
M=P['landmarks'];names=list(M);B=np.array([v['bone'] for v in M.values()]);pts=np.array([v['point']+[1.] for v in M.values()])
assert len(M)>=223 and all(n in M for f in C['marks'].values() for seq in f.values() for n in seq)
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
def top_contact(p):
 h=corners(p,'vial1_cork');b=corners(p,'right_thumb');a=h[2];ex=h[6]-a;ez=h[3]-a;nx=ex/np.linalg.norm(ex);nz=ez/np.linalg.norm(ez);n=np.cross(nx,nz);n/=np.linalg.norm(n);n*=np.sign(np.dot(n,a-h[0]))
 x=(b-a)@nx;z=(b-a)@nz;y=(b-a)@n;xout=np.maximum(np.maximum(-x,x-np.linalg.norm(ex)),0);zout=np.maximum(np.maximum(-z,z-np.linalg.norm(ez)),0);dist=np.sqrt(xout*xout+zout*zout+y*y);k=int(np.argmin(dist));return float(dist[k]),float(y[k]),k,bool(xout[k]==0 and zout[k]==0)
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
 grip=np.stack([sat_many(corners_many(m,h),corners_many(m,o)) for h in ('left_palm','left_thumb') for o in ('wax_tie','stem')]).min(axis=0).tolist()
 R[n]=dict(samples=len(ts),allMarksFinite=True,maxPairedJointPivotMismatch=float(max(paired)),minSoleY=float(min(np.min(floor[0]),np.min(floor[1]))),maxLowestSupportY=float(np.max(np.minimum(floor[0],floor[1]))),rootStart=rr[0].tolist(),rootEnd=rr[-1].tolist(),windows=W,actualHeldSpecimenGripSAT={'samples':len(grip),'overlapSamples':int(sum(x<=0 for x in grip)),'worstSignedGap':max(grip)})
 if n=='assess_specimen':
  q=m[:,index('sample_leaf')]-m[:,index('optical_aperture')];axis=m[:,index('optical_forward_1D')]-m[:,index('optical_aperture')];axis/=np.linalg.norm(axis,axis=1)[:,None];fwd=np.sum(q*axis,axis=1);lat=np.linalg.norm(q-axis*fwd[:,None],axis=1)
  optical={}
  for k in ('focus','second'):
   a,b=C['optical'][k];v=(ts>=a-1e-8)&(ts<=b+1e-8);optical[k]={'samples':int(v.sum()),'minForward':float(fwd[v].min()),'maxForward':float(fwd[v].max()),'maxLateral':float(lat[v].max()),'passes':bool(fwd[v].min()>=C['optical']['minimumForwardBlocks'] and lat[v].max()<=C['optical']['maxLateralBlocks'])}
  nose=np.stack([sat_many(corners_many(m,o),corners_many(m,nose)) for o in ('sample_leaf5','sample_flower1') for nose in ('nose_bridge','nose_tip','painted_face')]).min(axis=0).tolist()
  R[n]['optical']=optical;R[n]['leafAndFlowerToFaceSAT']={'sampleCount':len(nose),'minSignedSeparation':min(nose),'intersectingSamples':sum(x<0 for x in nose)}
 if n=='check_vial':
  contact={}
  for k in ('press','twist'):
   a,b=C['cork'][k];v=(ts>=a-1e-8)&(ts<=b+1e-8);d=[top_contact(p) for p in m[v]];contact[k]={'samples':len(d),'minFiniteTopGap':min(x[0] for x in d),'maxFiniteTopGap':max(x[0] for x in d),'within005':sum(x[0]<=.005 for x in d),'contactingCornerIndices':sorted(set(x[2] for x in d)),'insideTopFaceCount':sum(x[3] for x in d),'signedNormalMin':min(x[1] for x in d),'signedNormalMax':max(x[1] for x in d)}
  R[n]['thumbActualCork1TopContact']=contact
bad=[(n,w) for n,v in R.items() for w in v['windows'] if not w['passes']]
result={'scope':'actual exported bank source math240Hz, no game claim','poseSHA256':sha(bank),'motionSHA256':P['motionSHA256'],'predeclaredSHA256':sha(D/'support-predeclared-edge.json'),'landmarkCount':len(M),'clips':R,'maxDeclaredWindowFloorError':max(w['maxFloorAbs'] for v in R.values() for w in v['windows']),'maxDeclaredWindowDrift':max(w['maxAnchorDrift'] for v in R.values() for w in v['windows']),'failedDeclaredWindows':bad}
out.write_text(json.dumps(result,indent=2),'utf8')
print(json.dumps({k:v for k,v in result.items() if k!='clips'}));print(json.dumps(R['assess_specimen']));print(json.dumps(R['check_vial']['thumbActualCork1TopContact']));print('SHA256',sha(out))
