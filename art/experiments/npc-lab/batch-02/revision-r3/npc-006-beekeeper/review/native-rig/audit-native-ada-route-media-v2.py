"""Independent Ada A native fixed-world route and declared actual strokes, paired with raw and final media. No game launch."""
from pathlib import Path
import hashlib,json,csv,math,numpy as np,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
E=json.loads((D/'native-A-full-rig.json').read_bytes());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
M=D.parent/'motion/capture-candidate-A'
exact=E['identity'];prefix='Ada-R3-A-c2ed94b4-'
labels=['path-main-1x','path-opposite-1x','body-main-1x','path-main-025x','path-opposite-025x','body-main-025x','feet-walk-025x','feet-brake-turn-main-025x','feet-brake-turn-opposite-025x','comb-detail-1x','comb-detail-025x','smoker-wide-1x','smoker-wide-025x','pump-detail-1x','pump-detail-025x']
rows={v['take']:v for v in E['records']};timed=[];routes=[]
for label in labels:
    key=prefix+label;v=rows[key];p=R/'evidence'/key
    I=v['identity'];client=list(csv.DictReader((p/'frames.csv').open()));sv=list(csv.DictReader(p.with_name(key+'-server.csv').open()))
    assert v['count']==len(client)==len(list(p.glob('[0-9][0-9][0-9][0-9][0-9].png')))
    assert H(p/'frames.csv')==v['frameCSVSHA256'];assert H(p.with_name(key+'-server.csv'))==v['serverCSVSHA256']
    secs=np.array([float(r['source_sec']) for r in client]);assert np.all(np.diff(secs)>0)
    status=(p/'status.txt').read_text().split();assert status[0]=='complete' and int(status[1])==len(client)
    wall=(float(client[-1]['wall_ms'])-float(client[0]['wall_ms']))/1000
    vx={'take':key,'count':len(client),'nativeSpeed':I['speed'],'sourceRange':[float(secs[0]),float(secs[-1])],'wallDurationSec':wall,'expectedPlaybackSec':float(secs[-1]-secs[0])/I['speed'],'nativeMedianGap':float(np.median(np.diff(secs))),'nativeMaxGap':float(np.diff(secs).max()),'framesCSVSHA256':v['frameCSVSHA256'],'serverCSVSHA256':v['serverCSVSHA256']}
    if label.startswith('path-'):
      uniq={float(r['sec']):r for r in sv};rs=[(t,r) for t,r in sorted(uniq.items())];dist=float(rs[-1][1]['z'])-float(rs[0][1]['z']);yaw=float(rs[-1][1]['yaw'])-float(rs[0][1]['yaw'])
      dx=float(rs[-1][1]['x'])-float(rs[0][1]['x']);dy=float(rs[-1][1]['y'])-float(rs[0][1]['y'])
      cams=len(set((r['cam_x'],r['cam_y'],r['cam_z']) for r in client))
      phases=[]
      for kind,a,b in [('start',1.7,2.9),('gait',2.9,7.25),('brake',7.25,8.45),('turn',8.45,10.95)]:
        q=[(t,float(r['z']),float(r['yaw'])) for t,r in rs if a-1e-8<=t<=b+1e-8]
        assert len(q)>1
        z=np.array([v[1] for v in q]);t=np.array([v[0] for v in q]);vel=np.diff(z)/np.diff(t)
        phases.append(dict(phase=kind,n=len(q),sourceRange=[float(t[0]),float(t[-1])],distanceZ=float(z[-1]-z[0]),firstVelocity=float(vel[0]),lastVelocity=float(vel[-1]),minimumVelocity=float(vel.min()),maximumVelocity=float(vel.max()),yawDelta=float(q[-1][2]-q[0][2])))
      assert cams==1 and abs(dist-2.646)<.001 and abs(dx)<.001 and abs(dy)<.001 and abs(yaw-(54 if I['variant']=='turn_right' else -54))<.001
      routes.append(dict(take=key,serverDelta=[dx,dy,dist],yawDeltaServerEntityConvention=yaw,yawDeltaClientRoot=float(client[-1]['root_yaw'])-float(client[0]['root_yaw']),fixedCameraPositions=cams,serverSamples=len(rs),nativeClientDelta=[float(client[-1]['root_'+k])-float(client[0]['root_'+k]) for k in 'xyz'],phases=phases))
    if v['pump']:
      active=[q for q in v['pump'] if q['angle']>1.]
      vx['pumpActual']={'samples':len(v['pump']),'activeRows':len(active),'activeAimPassRows':sum(q['aim']>=.93 and q['aimFace']<=.8 for q in active),'minThumbSAT':min(q['pad'] for q in v['pump']),'maxThumbSAT':max(q['pad'] for q in v['pump']),'maxHingeB':max(q['hinge'] for q in v['pump']),'actualBoardOpenAndClosedGapRangeB':[min(q['board'] for q in v['pump']),max(q['board'] for q in v['pump'])]}
      for k,(a,b) in dict(firstHold=(1.68,1.91),secondHold=(2.77,3.02),firstOpen=(1.05,1.29),between=(2.32,2.51),lastOpen=(3.36,3.6)).items():
        z=[q for q in v['pump'] if a<=q['local']<=b]
        if z:vx['pumpActual'][k]={'samples':len(z),'maxAngle':max(q['angle'] for q in z),'minAngle':min(q['angle'] for q in z),'minBoardB':min(q['board'] for q in z),'maxBoardB':max(q['board'] for q in z)}
    media=M/'media';video=media/(key+'.mp4');meta=media/(key+'.encode.json')
    if video.exists() and meta.exists():
      cap=json.loads(meta.read_bytes());assert cap['identity']==I and cap['nativeFrameCount']==cap['decodedFrames']==len(client)
      assert cap['videoSHA256']==H(video);h=hashlib.sha256()
      for i in range(len(client)):h.update(bytes.fromhex(H(p/f'{i+1:05d}.png')))
      assert cap['nativePngSequenceHashSha256OfOrderedFileHashes']==h.hexdigest()
      vx['media']={'videoSHA256':H(video),'encodeReceiptSHA256':H(meta),'orderedRawPngHashesSHA256':h.hexdigest(),'decodedFrames':cap['decodedFrames'],'PTSMaxDeviationMs':cap['maxDecodedPTSDeviationMs'],'verifiedExactOrderedRawAndVideo':True}
    else:vx['media']=None
    timed.append(vx)
    print('ROUTE/MEDIA',key,'frame',len(client),'media',[bool(vx['media'])],flush=True)
result=dict(scope='Independent exact native fixed path, actual world mechanism support and direct raw/MP4 hash correspondence; decode-count/timing from actual encoder receipt, not synthesized.',identity=exact,rigAuditSHA256=H(D/'native-A-full-rig.json'),takes=timed,verifiedMedia=sum(v['media'] is not None for v in timed),routes=routes)
o=D/'native-A-full-route-media-rig.json';assert not o.exists();o.write_text(json.dumps(result,indent=2));print('RESULT',H(o),'MEDIA',result['verifiedMedia']);print(json.dumps(routes,indent=2))
