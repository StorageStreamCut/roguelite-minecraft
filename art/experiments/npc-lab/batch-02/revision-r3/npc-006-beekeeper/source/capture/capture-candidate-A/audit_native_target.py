"""Actual native CSV measurements only, verified against actor/epoch/bank identity. No synthetic frames."""
from pathlib import Path
import numpy as np,json,csv,hashlib,statistics,sys
from PIL import Image
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
C=json.loads((D.parent/'support-native-predeclared.json').read_text('utf8'));rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];pose=json.loads((R/'assets'/rec['asset']/'pose.json').read_text('utf8'))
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
folders=[p for p in (R/'evidence').glob(prefix+'*') if p.is_dir() and (p/'status.txt').exists()]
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
 raw=[]
 for f in fs:
  png=e/(f['frame'].zfill(5)+'.png')
  with Image.open(png) as im:im.verify()
  raw.append({'name':png.name,'sha256':sha(png),'sourceSec':float(f['source_sec'])})
 assert len(pose['landmarks'])==649
 for f in fs:
  assert all(np.isfinite(float(f[k+'_'+axis])) for k in pose['landmarks'] for axis in 'xyz')
 t=np.array([float(f['source_sec']) for f in fs]);gaps=np.diff(t);assert np.all(gaps>0)
 d={'take':e.name,'identity':identity,'frameCount':count,'firstRGBAEqualsPNG':True,'firstRgbaSha256':rgba,'frameCsvSha256':sha(e/'frames.csv'),'serverCsvSha256':sha(sv),'captureMetrics':metrics,'sourceSpan':[float(t[0]),float(t[-1])],'wallDurationSeconds':(float(fs[-1]['wall_ms'])-float(fs[0]['wall_ms']))/1000,'expectedPlaybackSpan':float((t[-1]-t[0])/identity['speed']),'maxSourceGap':float(max(gaps,default=0)),'medianSourceGap':float(np.median(gaps)) if len(gaps) else 0,'cameraPositionDistinct':len(set(tuple(f['cam_'+a] for a in 'xyz') for f in fs))}
 d['numberedRawPNGs']=raw;d['all649MarkRowsFinite']=True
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
  corners={f:['sole_bottom_'+f+'_'+str(i) for i in range(4)] for f in ('r','l')}
  floor=np.array([[min(v(f,k)[1]-91 for k in corners[s]) for s in ('r','l')] for f in fs])
  d['support']={'testedWindows':window,'undersampledWindows':missed,'minimumSoleVertexYAboveFloor':float(np.min(floor)),'maxLowestSupportYAboveFloor':float(np.max(np.min(floor,axis=1))),'maxFloorAbs':max((w['maxAbsFloor'] for w in window),default=0),'maxDrift':max((w['maxTotalAnchorDrift'] for w in window),default=0),'failedWindows':[w for w in window if not w['passes']]}
  def xyz(name):
   return np.array([v(f,name) for f in fs])
  def corners(name):
   return np.stack([xyz(name+'_corner_'+str(i)) for i in range(8)],axis=1)
  COMB=('comb_handle','comb_top','comb_bottom','comb_side_l','comb_side_r','comb_relief','comb_wax_edge','comb_peg','comb_wax_0','comb_wax_1','comb_wax_2','comb_wax_3','comb_wax_4','comb_pin')
  SMOKER=('smoker_handle','smoker_neck','smoker_cylinder','smoker_side_r','smoker_side_l','smoker_base','smoker_top_hoop','smoker_lid','smoker_spout','smoker_return','smoker_heat_guard','nozzle_lip','nozzle_rail_0','nozzle_rail_1','nozzle_rail_2','bellows_mount','hinge_rail','bellows_folded','bellows_cheek','bellows_paddle','bellows_lever','bellows_outer_rail','bellows_pleat_0','bellows_pleat_1','bellows_pleat_2')
  HEAD=('portrait','nose_bridge','nose_tip','cheek_l','cheek_r','veil_chin','veil_front_l','veil_front_r','veil_cheek_l','veil_cheek_r','brim_shelf','brim_front','brim_l','brim_r','hat_crown','hat_crown_mid','hat_crown_tip','veil_back','veil_rolled')
  RAILS=('nozzle_lip','nozzle_rail_0','nozzle_rail_1','nozzle_rail_2')

  cache={}
  def mesh(name):
   if name not in cache:cache[name]=corners(name)
   return cache[name]
  def pair_min(A,B):
   return np.stack([sat_many(mesh(a),mesh(b)) for a in A for b in B]).min(axis=0)
  def summary(v):return {'sampleCount':len(v),'minSignedSeparation':float(v.min()),'maxSignedSeparation':float(v.max()),'minimumSourceSec':float(t[v.argmin()]),'intersectingSamples':int((v< -1e-6).sum())}
  L=pair_min(('left_palm','left_thumb','left_fingers'),('comb_handle','comb_top'))
  G=pair_min(('right_palm','right_fingers'),('smoker_handle','smoker_neck','smoker_return'))
  combHead=pair_min(COMB,HEAD);smokerHead=pair_min(SMOKER,HEAD);smokerComb=pair_min(SMOKER,COMB)
  combFloor=np.concatenate([mesh(k) for k in COMB],axis=1)[:,:,1].min(axis=1)-91
  smokerFloor=np.concatenate([mesh(k) for k in SMOKER],axis=1)[:,:,1].min(axis=1)-91
  d['actualHeldCombGripSAT']=summary(L);d['actualRightGloveSmokerHandleSAT']=summary(G)
  d['actualCombHeadClearance']=summary(combHead);d['actualSmokerHeadClearance']=summary(smokerHead);d['actualSmokerCombClearance']=summary(smokerComb)
  d['actualCombMinimumVertexYBlocks']=float(combFloor.min());d['actualSmokerMinimumVertexYBlocks']=float(smokerFloor.min())
  tm=np.array([float(f['clip_sec']) for f in fs]);bf=np.array([f['clip']=='work_bellows' for f in fs])
  def unit(vv):return vv/np.linalg.norm(vv,axis=1)[:,None]
  a=mesh('bellows_cheek');b=mesh('bellows_mount')
  angle=np.degrees(np.arccos(np.clip((unit(a[:,2]-a[:,0])*unit(b[:,2]-b[:,0])).sum(axis=1),-1,1)))
  closure=11-angle;gap=np.linalg.norm(xyz('outer_board')-xyz('inner_board'),axis=1)
  contact=pair_min(('pump_thumb_pad',),('bellows_paddle',));proximal=pair_min(('pump_thumb_prox',),('bellows_paddle',))
  hinge=np.linalg.norm(xyz('bellows_pivot')-xyz('hinge_rail'),axis=1)
  hole=xyz('nozzle_hollow_axis');axis=unit(xyz('nozzle_forward_1D')-hole)
  rails=np.concatenate([mesh(k)[:,[2,3,6,7],:] for k in RAILS],axis=1)
  holeErr=np.linalg.norm(rails.mean(axis=1)-hole,axis=1)
  axisDot=(unit(mesh('nozzle_lip')[:,2]-mesh('nozzle_lip')[:,0])*axis).sum(axis=1)
  comb=(axis*unit(xyz('comb_work_face')-hole)).sum(axis=1);face=(axis*unit(xyz('face_witness')-hole)).sum(axis=1)
  pv=dict(closure=closure,boardGap=gap,thumbPaddleSAT=contact,proximalPaddleSAT=proximal,hingeDrift=hinge,hollowAxisDot=axisDot,actualRimHoleError=holeErr,nozzleDotComb=comb,nozzleDotFace=face)
  def vals(valid):
   return {'samples':int(valid.sum()),'measurements':{k:{'min':float(q[valid].min()),'max':float(q[valid].max()),'minSourceSec':float(t[valid][q[valid].argmin()]),'maxSourceSec':float(t[valid][q[valid].argmax()])} for k,q in pv.items()}}
  d['actualMechanism']=vals(np.ones(len(fs),dtype=bool))
  if bf.any():
   w={}
   for k in ('firstHold','secondHold','firstStroke','secondStroke'):
    a0,b0=C['pump'][k];valid=bf&(tm>=a0-1e-8)&(tm<=b0+1e-8)
    if valid.any():w[k]=vals(valid)
   valid=bf&(closure>1)
   if valid.any():w['actualClosingOver1Deg']=vals(valid)
   d['bellowsIntervals']=w
  d['root']={'clientDelta':[float(fs[-1]['root_'+q])-float(fs[0]['root_'+q]) for q in 'xyz'],'clientYawDelta':float(fs[-1]['root_yaw'])-float(fs[0]['root_yaw']),'serverDelta':[float(svr[-1][q])-float(svr[0][q]) for q in 'xyz'],'serverYawDelta':float(svr[-1]['yaw'])-float(svr[0]['yaw']),'serverTickRows':len(svr)}
  if 'path-' in e.name:
   distinct={float(f['sec']):f for f in svr};phaseMetrics=[]
   for phase,a,b in [('start',1.7,2.9),('walk',2.9,7.25),('brake',7.25,8.45),('turn',8.45,10.95)]:
    q=[(x,float(f['z']),float(f['yaw'])) for x,f in sorted(distinct.items()) if a-1e-8<=x<=b+1e-8]
    if len(q)<2:continue
    dt=np.diff([x[0] for x in q]);vel=np.diff([x[1] for x in q])/dt
    phaseMetrics.append({'phase':phase,'sampleCount':len(q),'sourceSpan':[q[0][0],q[-1][0]],'distanceZBlocks':q[-1][1]-q[0][1],'firstVelocityBlocksPerSourceSecond':float(vel[0]),'lastVelocityBlocksPerSourceSecond':float(vel[-1]),'minVelocity':float(np.min(vel)),'maxVelocity':float(np.max(vel)),'yawDeltaDeg':q[-1][2]-q[0][2]})
   d['serverMeasuredPhaseMotion']=phaseMetrics
 out[e.name]=d
target=D/'native-target-audit.json';assert not target.exists();target.write_text(json.dumps({'scope':'actual native CSV evidence; sparse windows disclosed; no synthetic frames','exactIdentity':rec,'takeCount':len(out),'takes':out},indent=2),'utf8')
print(target,sha(target),'takes',len(out))
for n,vv in out.items():
 if 'support' in vv:
  s=vv['support'];print(n,'frames',vv['frameCount'],'wall',vv['wallDurationSeconds'],'gap',vv['maxSourceGap'],'windows',len(s['testedWindows']),'undersampled',len(s['undersampledWindows']),'failed',len(s['failedWindows']),'floor',s['maxFloorAbs'],'drift',s['maxDrift'],'pump',list(vv.get('bellowsIntervals',{})),'root',vv['root'])

