"""Actual native CSV measurements only, verified against actor/epoch/bank identity. No synthetic frames."""
from pathlib import Path
import numpy as np,json,csv,hashlib,statistics,sys
from PIL import Image
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
C=json.loads((D.parent/'support-predeclared-edge.json').read_text('utf8'));rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];pose=json.loads((R/'assets'/rec['asset']/'pose.json').read_text('utf8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(R/'assets'/rec['asset']/'pose.json')==rec['poseSHA256']
identity_map={'source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','pose_sha256':'poseSHA256','atlas_sha256':'atlasSHA256'}
def v(r,k):return [float(r[k+'_x']),float(r[k+'_y']),float(r[k+'_z'])]
def sat_many(A,B):
 def shape_batch(v):
  c=v.mean(axis=1);e=np.stack([v[:,4]-v[:,0],v[:,2]-v[:,0],v[:,1]-v[:,0]],axis=1)*.5
  n=np.stack([np.cross(e[:,1],e[:,2]),np.cross(e[:,2],e[:,0]),np.cross(e[:,0],e[:,1])],axis=1)
  return c,e,n
 a,e,n=shape_batch(A);b,f,m=shape_batch(B)
 axes=np.concatenate([n,m,np.cross(e[:,:,None,:],f[:,None,:,:]).reshape(len(A),9,3)],axis=1);lens=np.linalg.norm(axes,axis=2);valid=lens>1e-10;axes/=np.where(valid,lens,1.)[:,:,None]
 g=np.abs(np.einsum('nai,ni->na',axes,b-a))-np.abs(np.einsum('nai,nei->nae',axes,e)).sum(axis=2)-np.abs(np.einsum('nai,nei->nae',axes,f)).sum(axis=2);g[~valid]=-1e8
 return g.max(axis=1)

out={}
folders=[p for p in (R/'evidence').glob(prefix+'*') if p.is_dir() and (p/'status.txt').exists() and 'elbow-check-r-flicker-' in p.name]
for e in sorted(folders):
 identity=json.loads((e/'identity.json').read_text('utf8'));status=(e/'status.txt').read_text().split();assert status[0]=='complete'
 count=int(status[1]);fs=list(csv.DictReader((e/'frames.csv').open()));sv=e.with_name(e.name+'-server.csv');svr=list(csv.DictReader(sv.open()))
 assert count==len(fs)==len(list(e.glob('[0-9][0-9][0-9][0-9][0-9].png')))
 for f in fs+svr:
  assert f['asset']==rec['asset'] and f['variant']==identity['variant'] and all(f[k]==rec[x] for k,x in identity_map.items())
 assert set(f['epoch'] for f in fs)==set(f['epoch'] for f in svr) and set(f['entity_id'] for f in fs)==set(f['id'] for f in svr)
 metrics=json.loads((e/'capture-metrics.json').read_text('utf8'));assert metrics['framesCaptured']==count and metrics['writerErrors']==0
 with Image.open(e/'00001.png') as im:rgba=hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()
 assert rgba==(e/'first-native-rgba-sha256.txt').read_text().strip()
 t=np.array([float(f['source_sec']) for f in fs]);gaps=np.diff(t);assert np.all(gaps>0)
 d={'take':e.name,'identity':identity,'frameCount':count,'firstRGBAEqualsPNG':True,'firstRgbaSha256':rgba,'frameCsvSha256':sha(e/'frames.csv'),'serverCsvSha256':sha(sv),'captureMetrics':metrics,'sourceSpan':[float(t[0]),float(t[-1])],'wallDurationSeconds':(float(fs[-1]['wall_ms'])-float(fs[0]['wall_ms']))/1000,'expectedPlaybackSpan':float((t[-1]-t[0])/identity['speed']),'maxSourceGap':float(max(gaps,default=0)),'medianSourceGap':float(np.median(gaps)) if len(gaps) else 0,'cameraPositionDistinct':len(set(tuple(f['cam_'+a] for a in 'xyz') for f in fs))}
 # Only full native timed takes are included in support/contact coverage; targeted stills remain visual diagnostics.
 if identity['until']-identity['from']>.1:
  window=[];missed=[]
  for c,at,end in C['globalMainSequence']:
   name='turn_right' if c=='turn' and identity['variant']=='turn_right' else c
   duration=pose['clips'][name]['duration']
   for w in C['windows'].get(name,[]):
    a,b=[at+v*duration for v in w['normalized']];b=min(b,end)
    if a>t[-1] or b<t[0] or b<a:continue
    marks=C['marks'][w['foot']][w['kind']]
    selected=[f for f in fs if f['clip']==name and a-1e-8<=float(f['source_sec'])<=b+1e-8]
    label=dict(clip=name,segmentStart=at,foot=w['foot'],kind=w['kind'],range=[a,b],sampleCount=len(selected))
    if len(selected)<2:missed.append(label);continue
    q=np.array([[v(f,m) for m in marks] for f in selected]);floor=float(np.max(np.abs(q[:,:,1]-91)));drift=float(np.max(np.linalg.norm(q-q[0],axis=2)))
    window.append(dict(label,maxAbsFloor=floor,maxTotalAnchorDrift=drift,passes=floor<=C['maximumAbsoluteFloorErrorBlocks'] and drift<=C['maximumTotalAnchorDisplacementBlocks']))
  corners={f:['welt_bottom_'+f+'_'+str(i) for i in range(4)] for f in ('r','l')}
  floor=np.array([[min(v(f,k)[1]-91 for k in corners[s]) for s in ('r','l')] for f in fs])
  d['support']={'testedWindows':window,'undersampledWindows':missed,'minimumSoleVertexYAboveFloor':float(np.min(floor)),'maxLowestSupportYAboveFloor':float(np.max(np.min(floor,axis=1))),'maxFloorAbs':max((w['maxAbsFloor'] for w in window),default=0),'maxDrift':max((w['maxTotalAnchorDrift'] for w in window),default=0),'failedWindows':[w for w in window if not w['passes']]}
  def xyz(name):
   return np.array([v(f,name) for f in fs])
  def corners(name):
   return np.stack([xyz(name+'_corner_'+str(i)) for i in range(8)],axis=1)
  grip=np.stack([sat_many(corners(h),corners(o)) for h in ('left_palm','left_thumb') for o in ('wax_tie','stem')]).min(axis=0)
  d['actualHeldSpecimenGripSAT']={'sampleCount':len(grip),'overlapSamples':int((grip<=0).sum()),'maxSignedGap':float(grip.max())}
  af=np.array([f['clip']=='assess_specimen' for f in fs]);tm=np.array([float(f['clip_sec']) for f in fs])
  if af.any():
   q=xyz('sample_leaf')-xyz('optical_aperture');axis=xyz('optical_forward_1D')-xyz('optical_aperture');axis/=np.linalg.norm(axis,axis=1)[:,None];fwd=np.sum(q*axis,axis=1);lat=np.linalg.norm(q-axis*fwd[:,None],axis=1)
   nose=np.stack([sat_many(corners(o),corners(n)) for o in ('sample_leaf5','sample_flower1') for n in ('nose_bridge','nose_tip','painted_face')]).min(axis=0)
   d['optical']={'leafFlowerNoseClearanceMin':float(nose[af].min()),'intersectingSamples':int((nose[af]<0).sum()),'windows':{}}
   for k in ('focus','second'):
    a0,b0=C['optical'][k];valid=af&(tm>=a0-1e-8)&(tm<=b0+1e-8)
    if valid.any():d['optical']['windows'][k]={'sampleCount':int(valid.sum()),'minForward':float(fwd[valid].min()),'maxForward':float(fwd[valid].max()),'maxLateral':float(lat[valid].max()),'passes':bool(fwd[valid].min()>=C['optical']['minimumForwardBlocks'] and lat[valid].max()<=C['optical']['maxLateralBlocks'])}
  vf=np.array([f['clip']=='check_vial' for f in fs])
  if vf.any():
   h=corners('vial1_cork');thumb=corners('right_thumb')
   a=h[:,2];ex=h[:,6]-a;ez=h[:,3]-a;le=np.linalg.norm(ex,axis=1);lz=np.linalg.norm(ez,axis=1);nx=ex/le[:,None];nz=ez/lz[:,None];n=np.cross(nx,nz);n/=np.linalg.norm(n,axis=1)[:,None];n*=np.sign(np.sum(n*(a-h[:,0]),axis=1))[:,None]
   dx=thumb-a[:,None,:];x=np.einsum('nki,ni->nk',dx,nx);z=np.einsum('nki,ni->nk',dx,nz);y=np.einsum('nki,ni->nk',dx,n)
   xo=np.maximum(np.maximum(-x,x-le[:,None]),0);zo=np.maximum(np.maximum(-z,z-lz[:,None]),0);dist=np.sqrt(xo*xo+zo*zo+y*y);k=dist.argmin(axis=1);r=np.arange(len(fs));best=dist[r,k];signed=y[r,k];inside=(xo[r,k]<1e-7)&(zo[r,k]<1e-7)
   d['actualThumbCork1TopContact']={}
   for label in ('press','twist'):
    a0,b0=C['cork'][label];valid=vf&(tm>=a0-1e-8)&(tm<=b0+1e-8)
    if valid.any():d['actualThumbCork1TopContact'][label]={'sampleCount':int(valid.sum()),'minFiniteTopGap':float(best[valid].min()),'maxFiniteTopGap':float(best[valid].max()),'within005':int((best[valid]<=.005).sum()),'contactingCornerIndices':sorted(map(int,set(k[valid]))),'insideTopFaceCount':int(inside[valid].sum()),'signedNormalMin':float(signed[valid].min()),'signedNormalMax':float(signed[valid].max())}
  d['root']={'clientDelta':[float(fs[-1]['root_'+q])-float(fs[0]['root_'+q]) for q in 'xyz'],'clientYawDelta':float(fs[-1]['root_yaw'])-float(fs[0]['root_yaw']),'serverDelta':[float(svr[-1][q])-float(svr[0][q]) for q in 'xyz'],'serverYawDelta':float(svr[-1]['yaw'])-float(svr[0]['yaw']),'serverTickRows':len(svr)}
  if 'path-' in e.name:
   distinct={float(f['sec']):f for f in svr};phaseMetrics=[]
   for phase,a,b in [('start',1.7,2.75),('walk',2.75,6.8),('brake',6.8,7.85),('turn',7.85,10)]:
    q=[(x,float(f['z']),float(f['yaw'])) for x,f in sorted(distinct.items()) if a-1e-8<=x<=b+1e-8]
    if len(q)<2:continue
    dt=np.diff([x[0] for x in q]);vel=np.diff([x[1] for x in q])/dt
    phaseMetrics.append({'phase':phase,'sampleCount':len(q),'sourceSpan':[q[0][0],q[-1][0]],'distanceZBlocks':q[-1][1]-q[0][1],'firstVelocityBlocksPerSourceSecond':float(vel[0]),'lastVelocityBlocksPerSourceSecond':float(vel[-1]),'minVelocity':float(np.min(vel)),'maxVelocity':float(np.max(vel)),'yawDeltaDeg':q[-1][2]-q[0][2]})
   d['serverMeasuredPhaseMotion']=phaseMetrics
 out[e.name]=d
target=D/'native-elbow-supplement-audit.json';assert not target.exists();target.write_text(json.dumps({'scope':'actual native CSV evidence; sparse windows disclosed; no synthetic frames','exactIdentity':rec,'takeCount':len(out),'takes':out},indent=2),'utf8')
print(target,sha(target),'takes',len(out))
for n,vv in out.items():
 if 'support' in vv:
  s=vv['support'];print(n,'frames',vv['frameCount'],'wall',vv['wallDurationSeconds'],'gap',vv['maxSourceGap'],'windows',len(s['testedWindows']),'undersampled',len(s['undersampledWindows']),'failed',len(s['failedWindows']),'floor',s['maxFloorAbs'],'drift',s['maxDrift'],'optical',vv.get('optical'),'cork',vv.get('actualThumbCork1TopContact'),'root',vv['root'])

