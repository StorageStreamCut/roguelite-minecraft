"""Independent Marek A native rig evidence. Frozen geometry SAT at exact observed native clocks; 223 actual world landmarks."""
import csv,hashlib,math,json,numpy as np,itertools
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent
S=D.parent/'stage-marek-r3-A-b52';R=D.parents[2]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=json.loads((S/'runtime/pose.json').read_bytes()); B=P['bones']
shape=json.loads((S/'inputs/shape-uv.json').read_bytes())
C=json.loads((D.parent/'motion/support-predeclared-edge.json').read_bytes())
E=dict(source_blend_sha256=H(S/'out/npc-004-r3.blend'),motion_sha256=H(S/'inputs/motion.json'),atlas_sha256=H(S/'runtime/atlas.png'),pose_sha256=H(S/'runtime/pose.json'))
assert list(E.values())==['e709ceae4cbeb880a055371d28f3d5b118282dfb9869e60fa29ed9aff7f3d7f0','abe10f6d8a8a8ee21ed42be52141aad23a7f4cb75cd123a03dd3aaa35dae4bfd','80359f78124050368836aad2de82dfc538254a503e7c1602a59d935e08eed843','43468c67136aee6fcbdc5e72c20900193e66dfba42bfc035caa76713df87d3bc']
marks=list(P['landmarks']);idx={n:i for i,n in enumerate(marks)};assert len(marks)==223
bind=np.array([P['landmarks'][n]['point']+[1.] for n in marks])
mb=[P['landmarks'][n]['bone'] for n in marks]
M={n:np.array([f['skin'] for f in c['frames']]).reshape(-1,len(B),3,4) for n,c in P['clips'].items()}
T={n:np.array([f['t'] for f in c['frames']]) for n,c in P['clips'].items()}
J=[n for n in B if shape['N'][n]['parent'] is not None and n!='pelvis']
jp=np.array([[-shape['N'][n]['p'][0]/16,shape['N'][n]['p'][1]/16,-shape['N'][n]['p'][2]/16,1] for n in J])
jc=[B.index(n) for n in J];ja=[B.index(shape['N'][n]['parent']) for n in J]
parts={p['name']:p for p in P['parts']};names={s:[p['name'] for p in P['parts'] if B[p['bone']] in ('shoe_'+s,'shin_'+s)] for s in ('r','l')}
assert len(names['r'])==len(names['l'])==11
def pack(names):
    cs=[];es=[];bs=[]
    for n in names:
        p=parts[n];q=np.array(p['quads'])[:,:,:3];c=q.mean(axis=(0,1))
        e=np.array([q[0,1]-q[0,0],q[0,3]-q[0,0],q[1].mean(axis=0)-q[0].mean(axis=0)])*.5
        v=c+np.array(list(itertools.product([-1,1],repeat=3)))@e
        assert np.max(np.min(np.linalg.norm(v[:,None,:]-q.reshape(-1,3)[None,:,:],axis=2),axis=1))<2e-6,n
        cs.append(np.r_[c,1.]);es.append(e);bs.append(p['bone'])
    return np.array(cs),np.array(es),np.array(bs)
packs={s:pack(names[s]) for s in ('r','l')}
def transform(data,F):
    c,e,b=data;m=F[b]
    return np.einsum('nij,nj->ni',m,c),np.einsum('nij,nkj->nki',m[:,:,:3],e)
def sat(a,b):
    # general affine parallelepiped SAT, actual transformed half edges
    x,e=a;y,f=b;nx,ny=len(x),len(y)
    normal=lambda v:np.cross(v,np.roll(v,1,axis=1))
    axes=np.concatenate([np.broadcast_to(normal(e)[:,None],(nx,ny,3,3)),np.broadcast_to(normal(f)[None,:],(nx,ny,3,3)),np.cross(e[:,None,:,None,:],f[None,:,None,:,:]).reshape(nx,ny,9,3)],axis=2)
    ln=np.linalg.norm(axes,axis=3);ok=ln>1e-10
    axes/=np.where(ok,ln,1.)[:,:,:,None]
    radius=np.abs(np.einsum('ijak,iek->ijae',axes,e)).sum(axis=3)+np.abs(np.einsum('ijak,jek->ijae',axes,f)).sum(axis=3)
    margin=np.abs(np.einsum('ijak,ijk->ija',axes,y[None,:,:]-x[:,None,:]))-radius
    margin[~ok]=-1e8
    return margin.max(axis=2)
def rect(q,names):
    v=np.array([q[[idx[n+'_corner_'+str(i)] for i in range(8)]] for n in names])
    return v.mean(axis=1),np.stack([v[:,4]-v[:,0],v[:,2]-v[:,0],v[:,1]-v[:,0]],axis=1)/2.
cache={}
def sample(n,t):
    key=n,t
    if key in cache:return cache[key]
    ts=T[n];i=min(max(0,np.searchsorted(ts,t,'right')-1),len(ts)-2);u=np.clip((t-ts[i])/(ts[i+1]-ts[i]),0,1)
    f=M[n][i]*(1-u)+M[n][i+1]*u
    v=np.einsum('kij,kj->ki',f[mb],bind)
    p=np.einsum('kij,kj->ki',f[jc],jp)-np.einsum('kij,kj->ki',f[ja],jp)
    piv=float(np.linalg.norm(p,axis=1).max())
    sep=sat(transform(packs['r'],f),transform(packs['l'],f));ij=np.unravel_index(sep.argmin(),sep.shape)
    ang={}
    for joint,parent,child in [('ankle','shin','shoe'),('knee','thigh','shin'),('elbow','upper','lower'),('wrist','lower','grip')]:
      for s in ('r','l'):
        a=f[B.index(parent+'_'+s),:,1];b=f[B.index(child+'_'+s),:,1]
        ang[joint+'_'+s]=math.degrees(math.acos(np.clip(a@b/(np.linalg.norm(a)*np.linalg.norm(b)),-1.,1.)))
    result=v,piv,float(sep[ij]),[names['r'][ij[0]],names['l'][ij[1]]],ang
    cache[key]=result
    return result
def tel(r):return np.array([[float(r[n+'_'+a]) for a in 'xyz'] for n in marks])
def corner(p,n):return p[[idx[n+'_corner_'+str(i)] for i in range(8)]]
def actual_cork(q):
    h=corner(q,'vial1_cork');b=corner(q,'right_thumb');a=h[2];ex=h[6]-a;ez=h[3]-a;nx=ex/np.linalg.norm(ex);nz=ez/np.linalg.norm(ez)
    normal=np.cross(nx,nz);normal/=np.linalg.norm(normal)
    if normal@(a-h[0])<0:normal=-normal
    x=(b-a)@nx;z=(b-a)@nz;y=(b-a)@normal
    xo=np.maximum(np.maximum(-x,x-np.linalg.norm(ex)),0);zo=np.maximum(np.maximum(-z,z-np.linalg.norm(ez)),0);dist=np.sqrt(xo*xo+zo*zo+y*y);k=int(dist.argmin())
    return float(dist[k]),float(y[k]),bool(xo[k]==0 and zo[k]==0),k
records=[]; pending=[]; all_extreme={}; all_gap={}; global_opt=[]; global_cork=[]
floorY=91.
for d in sorted((R/'evidence').glob('Marek-R3-A-e709ceae-*')):
    if not d.is_dir():continue
    status=(d/'status.txt').read_text().split() if (d/'status.txt').exists() else []
    if not status or status[0]!='complete':pending.append(d.name);continue
    rows=list(csv.DictReader((d/'frames.csv').open()));files=sorted(d.glob('[0-9][0-9][0-9][0-9][0-9].png'))
    assert len(rows)==len(files)==int(status[1]),d
    svr=d.with_name(d.name+'-server.csv');sv=list(csv.DictReader(svr.open()))
    I=json.loads((d/'identity.json').read_bytes());ids={'source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','atlas_sha256':'atlasSHA256','pose_sha256':'poseSHA256'}
    assert all(I[ids[k]]==v for k,v in E.items()),d
    assert all(all(r[k]==v for k,v in E.items()) and r['variant']==I['variant'] and r['asset']==I['asset'] for r in rows+sv),d
    assert set(r['epoch'] for r in rows)==set(r['epoch'] for r in sv) and set(r['entity_id'] for r in rows)==set(r['id'] for r in sv),d
    metrics=json.loads((d/'capture-metrics.json').read_bytes());assert metrics['framesCaptured']==len(rows) and metrics['writerErrors']==0
    with Image.open(files[0]) as im:
      assert hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()==(d/'first-native-rgba-sha256.txt').read_text().strip()
    mx=0;worst=None;maxPivot=0; observedPivot={}; gripWorst=-1.; gripFail=0;faceMin=1e9;faceIntersects=0;gaps={}; intersections=0;optical=[];corks=[];q=[];time=[]
    supportMin=1e9;supportMax=-1e9;ext={}
    for r in rows:
      fidx=int(r['frame']);n=r['clip'];t=float(r['clip_sec']);tglobal=float(r['source_sec']);assert files[fidx-1].name==f'{fidx:05d}.png'
      v,piv,sep,pair,angles=sample(n,t)
      a=math.radians(float(r['root_yaw']));c,s=math.cos(a),math.sin(a)
      world=v@np.array([[c,0,-s],[0,1,0],[s,0,c]]) + np.array([float(r['root_'+a]) for a in 'xyz'])
      obs=tel(r);err=np.linalg.norm(world-obs,axis=1);m=float(err.max())
      if m>mx:mx=m;worst=[fidx,marks[int(err.argmax())],tglobal]
      maxPivot=max(maxPivot,piv)
      for j in ('shoulder','elbow','wrist','knee','ankle','toe','heel'):
        for s in ('r','l'):
          k=j+'_'+s;observedPivot[k]=max(observedPivot.get(k,0),float(np.linalg.norm(obs[idx[k+'_parent']]-obs[idx[k+'_child']])))
      intersections+=int(sep< -1e-6)
      item=dict(gap=sep,partPair=pair,frame=fidx,source=tglobal,local=t,clip=n,take=d.name)
      if n not in gaps or sep<gaps[n]['gap']:gaps[n]=item
      if n not in all_gap or sep<all_gap[n]['gap']:all_gap[n]=item
      # directly measured actual native hand/held plant corners, rather than exported centre labels
      grip=float(sat(rect(obs,['left_palm','left_thumb']),rect(obs,['wax_tie','stem'])).min())
      gripWorst=max(gripWorst,grip);gripFail+=int(grip>0)
      for joint,angle in angles.items():
        k=n+':'+joint;w=dict(angle=angle,frame=fidx,local=t,source=tglobal,take=d.name)
        if k not in ext or angle>ext[k]['angle']:ext[k]=w
        if k not in all_extreme or angle>all_extreme[k]['angle']:all_extreme[k]=w
      sole=[idx['welt_bottom_'+s+'_'+str(i)] for s in ('r','l') for i in range(4)]
      mn=float(obs[sole,1].min()-floorY);supportMin=min(supportMin,mn);supportMax=max(supportMax,mn)
      q.append(obs);time.append(tglobal)
      if n=='assess_specimen':
        face=float(sat(rect(obs,['sample_leaf5','sample_flower1']),rect(obs,['nose_bridge','nose_tip','painted_face'])).min());faceMin=min(faceMin,face);faceIntersects+=int(face< -1e-6)
        axis=obs[idx['optical_forward_1D']]-obs[idx['optical_aperture']];axis/=np.linalg.norm(axis);delta=obs[idx['sample_leaf']]-obs[idx['optical_aperture']]
        fwd=float(delta@axis);lat=float(np.linalg.norm(delta-fwd*axis))
        for k in ('focus','second'):
          lo,hi=C['optical'][k]
          if lo-1e-8<=t<=hi+1e-8:optical.append(dict(window=k,frame=fidx,t=t,source=tglobal,forward=fwd,lateral=lat,faceSeparation=face))
      if n=='check_vial':
        for k in ('press','twist'):
          lo,hi=C['cork'][k]
          if lo-1e-8<=t<=hi+1e-8:
            gap,signed,inside,corneridx=actual_cork(obs)
            corks.append(dict(window=k,frame=fidx,t=t,source=tglobal,finiteTopGap=gap,signedNormal=signed,inside=inside,corner=corneridx))
    windows=[];q=np.array(q);time=np.array(time)
    for clip,at,end in C['globalMainSequence']:
      if clip=='turn' and I['variant']=='turn_right':clip='turn_right'
      dur=P['clips'][clip]['duration']
      for w in C['windows'].get(clip,[]):
        a,b=[at+v*dur for v in w['normalized']];b=min(b,end)
        if a<I['from']-1e-6 or b>I['until']+1e-6:continue
        ii=[i for i,r in enumerate(rows) if r['clip']==clip and a-1e-8<=time[i]<=b+1e-8];im=[idx[n] for n in C['marks'][w['foot']][w['kind']]]
        o=q[ii][:,im] if ii else np.empty((0,len(im),3))
        floor=float(np.abs(o[:,:,1]-floorY).max()) if ii else None;drift=float(np.linalg.norm(o-o[0],axis=2).max()) if ii else None
        windows.append(dict(clip=clip,range=[a,b],foot=w['foot'],kind=w['kind'],samples=len(ii),floor=floor,drift=drift))
    for a in list(gaps.values())+list(ext.values()):a['pngSha256']=H(d/f"{a['frame']:05d}.png")
    assert mx<5e-6 and maxPivot<5e-6 and max(observedPivot.values())<5e-6,d
    records.append(dict(take=d.name,identity=I,count=len(rows),frameCSVSHA256=H(d/'frames.csv'),serverCSVSHA256=H(svr),identitySHA256=H(d/'identity.json'),maxWorldParityB=mx,worst=worst,maxExportJointB=maxPivot,observedJointPairsB=observedPivot,bootWorstPerClip=gaps,bootIntersectionRows=intersections,gripWorstB=gripWorst,gripSeparatedRows=gripFail,minimumActualSoleB=supportMin,maximumLowestActualSoleB=supportMax,supportWindows=windows,faceMinSeparationB=faceMin if faceMin<1e8 else None,faceIntersectRows=faceIntersects,optical=optical,corks=corks,extremes=ext))
    global_opt.extend(optical);global_cork.extend(corks)
all_windows=[w for t in records for w in t['supportWindows']]
ow={}
for k in ('focus','second'):
    z=[v for v in global_opt if v['window']==k]
    ow[k]=dict(samples=len(z),minForward=min(v['forward'] for v in z),maxForward=max(v['forward'] for v in z),maxLateral=max(v['lateral'] for v in z),passRows=sum(v['forward']>=C['optical']['minimumForwardBlocks'] and v['lateral']<=C['optical']['maxLateralBlocks'] for v in z))
cw={}
for k in ('press','twist'):
    z=[v for v in global_cork if v['window']==k]
    cw[k]=dict(samples=len(z),minGap=min(v['finiteTopGap'] for v in z),maxGap=max(v['finiteTopGap'] for v in z),within005=sum(v['finiteTopGap']<=C['cork']['maxFiniteTopContactGapBlocks'] for v in z),inside=sum(v['inside'] for v in z),signedMin=min(v['signedNormal'] for v in z),signedMax=max(v['signedNormal'] for v in z))
result=dict(scope='Independent native client PNG + CSV rig witness actual 223 landmarks. SAT reconstructed frozen footwear at exact observed native clip clocks; direct 8-corner native grip, nose/flower and finite cork contact. Native game rendered; art review separate.',identities=E,marks=len(marks),jointCount=len(B),nonPelvisJointChildren=len(J),takes=len(records),pending=pending,frames=sum(t['count'] for t in records),comparisons=len(marks)*sum(t['count'] for t in records),uniqueClipTimestamps=len(cache),worldParityMaxB=max(t['maxWorldParityB'] for t in records),worldObservedJointCoLocationMaxB=max(max(t['observedJointPairsB'].values()) for t in records),exportNonPelvisJointMaxB=max(t['maxExportJointB'] for t in records),bootPairCountPerTimestamp=121,bootMinPerClip=all_gap,bootIntersectionRows=sum(t['bootIntersectionRows'] for t in records),specimenGripSeparatedRows=sum(t['gripSeparatedRows'] for t in records),specimenGripWorstB=max(t['gripWorstB'] for t in records),flowerAndLeafFaceMinB=min(t['faceMinSeparationB'] for t in records if t['faceMinSeparationB'] is not None),flowerAndLeafFaceIntersectRows=sum(t['faceIntersectRows'] for t in records),maxNativeSolePenetrationB=-min(t['minimumActualSoleB'] for t in records),maxLowestActualSoleB=max(t['maximumLowestActualSoleB'] for t in records),supportCoverage=dict(windows=len(all_windows),undersampled=sum(w['samples']<2 for w in all_windows),floorMaxB=max(w['floor'] for w in all_windows if w['samples']>1),driftMaxB=max(w['drift'] for w in all_windows if w['samples']>1),failed=[w for w in all_windows if w['samples']>1 and (w['floor']>C['maximumAbsoluteFloorErrorBlocks'] or w['drift']>C['maximumTotalAnchorDisplacementBlocks'])]),actualOptical=ow,actualCork=cw,jointExtremeNative=all_extreme,records=records)
out=D/'native-rig-A.json';assert not out.exists();out.write_text(json.dumps(result,indent=2),'utf8')
print('RESULT',H(out),'takes',result['takes'],'frames',result['frames'],'comparisons',result['comparisons'],'pending',pending)
print(json.dumps({k:v for k,v in result.items() if k not in ('records','jointExtremeNative','bootMinPerClip')},indent=2))
print('BOOT',json.dumps(result['bootMinPerClip']))
