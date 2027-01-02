"""Actual native CSV measurements only, verified against actor/epoch/bank identity. No synthetic frames."""
from pathlib import Path
import numpy as np,json,csv,hashlib,statistics,sys
from PIL import Image
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
C=json.loads((D.parent/'support-predeclared-B.json').read_text('utf8'));rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];pose=json.loads((R/'assets'/rec['asset']/'pose.json').read_text('utf8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(R/'assets'/rec['asset']/'pose.json')==rec['poseSHA256']
identity_map={'source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','pose_sha256':'poseSHA256','atlas_sha256':'atlasSHA256'}
def v(r,k):return [float(r[k+'_x']),float(r[k+'_y']),float(r[k+'_z'])]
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
  corners={f:['fore_sole_bottom_'+f+'_'+str(i) for i in range(4)]+['heel_bottom_'+f+'_'+str(i) for i in range(4)] for f in ('r','l')}
  floor=np.array([[min(v(f,k)[1]-91 for k in corners[s]) for s in ('r','l')] for f in fs])
  d['support']={'testedWindows':window,'undersampledWindows':missed,'minimumSoleVertexYAboveFloor':float(np.min(floor)),'maxLowestSupportYAboveFloor':float(np.max(np.min(floor,axis=1))),'maxFloorAbs':max((w['maxAbsFloor'] for w in window),default=0),'maxDrift':max((w['maxTotalAnchorDrift'] for w in window),default=0),'failedWindows':[w for w in window if not w['passes']]}
  touch=[]
  for f in fs:
   if f['clip']!='buff_heel' or not .97-1e-8<=float(f['clip_sec'])<=2.97+1e-8:continue
   h=np.array([v(f,'workpiece_heel_corner_'+str(i)) for i in range(8)]);b=np.array([v(f,'dauber_bristle_corner_'+str(i)) for i in range(8)])
   a=h[1];ex=h[5]-a;ey=h[3]-a;ez=h[0]-a;ax=ex/np.linalg.norm(ex);ay=ey/np.linalg.norm(ey);az=ez/np.linalg.norm(ez)
   n=np.cross(ax,ay);n/=np.linalg.norm(n);n*=np.sign(np.dot(n,-az));dz=(b-a)@n;i=int(np.argmin(dz));x=float((b[i]-a)@ax);y=float((b[i]-a)@ay)
   touch.append(dict(source=float(f['source_sec']),clip=float(f['clip_sec']),frame=int(f['frame']),corner=i,signedGap=float(dz[i]),xy=[x,y],insideFaceBounds=bool(-.0002<=x<=np.linalg.norm(ex)+.0002 and -.0002<=y<=np.linalg.norm(ey)+.0002)))
  if touch:
   d['brushHeelContact']={'samples':touch,'sampleCount':len(touch),'insideFaceCount':sum(x['insideFaceBounds'] for x in touch),'within005Count':sum(abs(x['signedGap'])<=.005 and x['insideFaceBounds'] for x in touch),'minGap':min(x['signedGap'] for x in touch),'maxGap':max(x['signedGap'] for x in touch),'perStroke':[{'clipRange':[a,b],'nativeSamples':sum(a<=x['clip']<=b for x in touch)} for a,b in C['brushHeel']['threeUnequalStrokeWindowsLocalSeconds']]}
  d['gripLandmarkDistance']={f:{'max':float(max(np.linalg.norm(np.array(v(row,'palm_center_'+f))-np.array(v(row,mark))) for row in fs)),'min':float(min(np.linalg.norm(np.array(v(row,'palm_center_'+f))-np.array(v(row,mark))) for row in fs))} for f,mark in [('r','brush_handle_center'),('l','workpiece_quarters_center')]}
  d['root']={'clientDelta':[float(fs[-1]['root_'+q])-float(fs[0]['root_'+q]) for q in 'xyz'],'clientYawDelta':float(fs[-1]['root_yaw'])-float(fs[0]['root_yaw']),'serverDelta':[float(svr[-1][q])-float(svr[0][q]) for q in 'xyz'],'serverYawDelta':float(svr[-1]['yaw'])-float(svr[0]['yaw']),'serverTickRows':len(svr)}
  if 'path-' in e.name:
   distinct={float(f['sec']):f for f in svr};phaseMetrics=[]
   for phase,a,b in [('start',1.5,2.5),('walk',2.5,6.25),('brake',6.25,7.25),('turn',7.25,9.5)]:
    q=[(x,float(f['z']),float(f['yaw'])) for x,f in sorted(distinct.items()) if a-1e-8<=x<=b+1e-8]
    if len(q)<2:continue
    dt=np.diff([x[0] for x in q]);vel=np.diff([x[1] for x in q])/dt
    phaseMetrics.append({'phase':phase,'sampleCount':len(q),'sourceSpan':[q[0][0],q[-1][0]],'distanceZBlocks':q[-1][1]-q[0][1],'firstVelocityBlocksPerSourceSecond':float(vel[0]),'lastVelocityBlocksPerSourceSecond':float(vel[-1]),'minVelocity':float(np.min(vel)),'maxVelocity':float(np.max(vel)),'yawDeltaDeg':q[-1][2]-q[0][2]})
   d['serverMeasuredPhaseMotion']=phaseMetrics
 out[e.name]=d
target=D/'native-motion-audit.json';assert not target.exists();target.write_text(json.dumps({'scope':'actual native CSV evidence; sparse windows disclosed; no synthetic frames','exactIdentity':rec,'takeCount':len(out),'takes':out},indent=2),'utf8')
print(target,sha(target),'takes',len(out))
for n,vv in out.items():
 if 'support' in vv:
  s=vv['support'];print(n,'frames',vv['frameCount'],'wall',vv['wallDurationSeconds'],'gap',vv['maxSourceGap'],'windows',len(s['testedWindows']),'undersampled',len(s['undersampledWindows']),'failed',len(s['failedWindows']),'floor',s['maxFloorAbs'],'drift',s['maxDrift'],'brush',vv.get('brushHeelContact',{}).get('sampleCount'),vv.get('brushHeelContact',{}).get('within005Count'),'root',vv['root'])

