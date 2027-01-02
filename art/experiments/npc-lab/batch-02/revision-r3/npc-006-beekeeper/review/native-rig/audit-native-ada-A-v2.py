"""Independent Ada A native audit: direct world traces, vectorized SAT, true articulated mechanic. Target or full mode; no game launch/asset writes."""
from pathlib import Path
import numpy as np,csv,hashlib,math,json,itertools,sys
D=Path(__file__).resolve().parent;S=D.parent/'stage-ada-r3-A-b52';R=D.parents[2]
mode=sys.argv[1];assert mode in ('target','full')
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=json.loads((S/'runtime/pose.json').read_bytes());C=json.loads((D.parent/'motion/support-predeclared.json').read_bytes());N=P['bones'];names=list(P['landmarks']);idx={n:i for i,n in enumerate(names)}
assert len(N)==23 and len(names)==649
E=dict(source_blend_sha256=H(S/'out/npc-006-r3.blend'),motion_sha256=H(S/'inputs/motion.json'),atlas_sha256=H(S/'runtime/atlas.png'),pose_sha256=H(S/'runtime/pose.json'))
assert list(E.values())==['c2ed94b4183a11ad79448b71a523e50b594b819984aca56c0094be26348306d6','675aba1bdd640c2e6525e2c31ff6e3f8b05d3915ec808e96d7f83ed28e34d35b','a6598122c6feb9043e3331cb12ef3d779d3f7e6f7050038c0e7efad3b70e7eae','78ab8bed4b304ab843643965d31fedc5dae64c265d1790aa4c9d99bd2ddeb419']
M={n:np.array([f['skin'] for f in c['frames']]).reshape(-1,len(N),3,4) for n,c in P['clips'].items()};T={n:np.array([f['t'] for f in c['frames']]) for n,c in P['clips'].items()}
pts=np.array([v['point']+[1.] for v in P['landmarks'].values()]);bones=np.array([v['bone'] for v in P['landmarks'].values()])
shape=json.loads((S/'inputs/shape-uv.json').read_bytes());J=[n for n in N if shape['N'][n]['parent'] is not None and n!='pelvis']
jp=np.array([[-shape['N'][n]['p'][0]/16,shape['N'][n]['p'][1]/16,-shape['N'][n]['p'][2]/16,1] for n in J]);jc=[N.index(n) for n in J];ja=[N.index(shape['N'][n]['parent']) for n in J]
parts={p['name']:p for p in P['parts']}; feet={s:[p['name'] for p in P['parts'] if N[p['bone']] in ('shin_'+s,'shoe_'+s)] for s in ('r','l')}
assert len(feet['r'])==len(feet['l'])==12
def pack(names):
    cs=[];es=[];bs=[]
    for n in names:
        p=parts[n];q=np.array(p['quads'])[:,:,:3];c=q.mean(axis=(0,1))
        e=np.array([q[0,1]-q[0,0],q[0,3]-q[0,0],q[1].mean(axis=0)-q[0].mean(axis=0)])*.5
        v=c+np.array(list(itertools.product([-1,1],repeat=3)))@e
        assert np.max(np.min(np.linalg.norm(v[:,None,:]-q.reshape(-1,3)[None,:,:],axis=2),axis=1))<2e-6,n
        cs.append(np.r_[c,1.]);es.append(e);bs.append(p['bone'])
    return np.array(cs),np.array(es),np.array(bs)
packs={s:pack(feet[s]) for s in ('r','l')}
def transform(data,F):
    c,e,b=data;m=F[:,b]
    return np.einsum('tnij,nj->tni',m,c),np.einsum('tnij,nkj->tnki',m[:,:,:,:3],e)
def rect(q,names):
    v=np.stack([q[:,[idx[n+'_corner_'+str(i)] for i in range(8)]] for n in names],axis=1)
    return v.mean(axis=2),np.stack([v[:,:,4]-v[:,:,0],v[:,:,2]-v[:,:,0],v[:,:,1]-v[:,:,0]],axis=2)/2.
def sat(a,b,reduce=True):
    x,e=a;y,f=b;nt,nx,_=x.shape;ny=y.shape[1];normal=lambda v:np.cross(v,np.roll(v,1,axis=2))
    axes=np.concatenate([np.broadcast_to(normal(e)[:,:,None],(nt,nx,ny,3,3)),np.broadcast_to(normal(f)[:,None,:],(nt,nx,ny,3,3)),np.cross(e[:,:,None,:,None,:],f[:,None,:,None,:,:]).reshape(nt,nx,ny,9,3)],axis=3)
    ln=np.linalg.norm(axes,axis=4);ok=ln>1e-10;axes/=np.where(ok,ln,1.)[:,:,:,:,None]
    radius=np.abs(np.einsum('tijak,tiek->tijae',axes,e)).sum(axis=4)+np.abs(np.einsum('tijak,tjek->tijae',axes,f)).sum(axis=4)
    g=np.abs(np.einsum('tijak,tijk->tija',axes,y[:,None,:,:]-x[:,:,None,:]))-radius;g[~ok]=-1e8
    v=g.max(axis=3)
    return v.min(axis=(1,2)) if reduce else v
COMB=['comb_handle','comb_top','comb_bottom','comb_side_l','comb_side_r','comb_relief','comb_wax_edge','comb_peg','comb_pin']+['comb_wax_'+str(i) for i in range(5)]
SMOKER=['smoker_handle','smoker_neck','smoker_cylinder','smoker_side_r','smoker_side_l','smoker_base','smoker_top_hoop','smoker_lid','smoker_spout','smoker_return','smoker_heat_guard','nozzle_lip']+['nozzle_rail_'+str(i) for i in range(3)]+['bellows_paddle','bellows_lever','bellows_cheek','bellows_mount','hinge_rail','bellows_folded','bellows_outer_rail']+['bellows_pleat_'+str(i) for i in range(3)]
HEAD=['portrait','nose_bridge','nose_tip','cheek_l','cheek_r','veil_chin','veil_front_l','veil_front_r','veil_cheek_l','veil_cheek_r','brim_shelf','brim_front','brim_l','brim_r','hat_crown','hat_crown_mid','hat_crown_tip','veil_back','veil_rolled']
pv=[idx[k+'_corner_'+str(i)] for k in SMOKER+COMB for i in range(8)]
sole=[idx['sole_bottom_'+s+'_'+str(i)] for s in ('r','l') for i in range(4)]
paired=[k for k in names if k.endswith('_parent') and k.replace('_parent','_child') in idx]
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def Y(q,n):return unit(q[:,idx[n+'_corner_2']]-q[:,idx[n+'_corner_0']])
def actual(q):
    left=sat(rect(q,['left_palm','left_thumb','left_fingers']),rect(q,['comb_handle','comb_peg']))
    right=sat(rect(q,['right_palm','right_fingers']),rect(q,['smoker_handle','smoker_return']))
    pad=sat(rect(q,['pump_thumb_pad']),rect(q,['bellows_paddle']))
    combHead=sat(rect(q,COMB),rect(q,HEAD));smokerHead=sat(rect(q,SMOKER),rect(q,HEAD));tools=sat(rect(q,COMB),rect(q,SMOKER))
    angle=11-np.degrees(np.arccos(np.clip(np.sum(Y(q,'bellows_cheek')*Y(q,'bellows_mount'),axis=1),-1,1)))
    board=np.linalg.norm(q[:,idx['outer_board']]-q[:,idx['inner_board']],axis=1)
    hinge=np.linalg.norm(q[:,idx['bellows_pivot_parent']]-q[:,idx['bellows_pivot_child']],axis=1)
    padDist=np.linalg.norm(q[:,idx['thumb_contact']]-q[:,idx['lever_pad']],axis=1)
    no=q[:,idx['nozzle_hollow_axis']]
    direction=unit(q[:,idx['nozzle_forward_1D']]-no);comb=unit(q[:,idx['comb_work_face']]-no);face=unit(q[:,idx['face_witness']]-no)
    aim=np.sum(direction*comb,axis=1);af=np.sum(direction*face,axis=1)
    ng=np.linalg.norm(q[:,idx['bellows_pivot']]-q[:,idx['hinge_rail']],axis=1)
    floor=q[:,pv,1].min(axis=1)-91
    return dict(left=left,right=right,pad=pad,combHead=combHead,smokerHead=smokerHead,tools=tools,angle=angle,board=board,hinge=hinge,padDist=padDist,aim=aim,aimFace=af,hingeWitness=ng,toolFloor=floor)
def sample(rows):
    F=[]
    for r in rows:
        n=r['clip'];t=float(r['clip_sec']);ts=T[n];i=min(max(0,np.searchsorted(ts,t,'right')-1),len(ts)-2);u=np.clip((t-ts[i])/(ts[i+1]-ts[i]),0,1);F.append(M[n][i]*(1-u)+M[n][i+1]*u)
    F=np.array(F);q=np.einsum('tmij,mj->tmi',F[:,bones],pts)
    y=np.deg2rad([float(r['root_yaw']) for r in rows]);cs,ss=np.cos(y),np.sin(y);z=np.zeros(len(y));one=np.ones(len(y))
    rot=np.stack([cs,z,-ss,z,one,z,ss,z,cs],axis=1).reshape(-1,3,3)
    q=q@rot+np.array([[float(r['root_'+a]) for a in 'xyz'] for r in rows])[:,None,:]
    piv=np.linalg.norm(np.einsum('tkij,kj->tki',F[:,jc],jp)-np.einsum('tkij,kj->tki',F[:,ja],jp),axis=2).max(axis=1)
    g=sat(transform(packs['r'],F),transform(packs['l'],F),False)
    sep=g.reshape(len(F),-1).min(axis=1);pair=g.reshape(len(F),-1).argmin(axis=1)
    ang={}
    for joint,parent,child in [('ankle','shin','shoe'),('knee','thigh','shin'),('elbow','upper','lower'),('wrist','lower','grip')]:
      for s in ('r','l'):
        a=unit(F[:,N.index(parent+'_'+s),:,1]);b=unit(F[:,N.index(child+'_'+s),:,1]);ang[joint+'_'+s]=np.degrees(np.arccos(np.clip(np.sum(a*b,axis=1),-1.,1.)))
    return q,piv,sep,pair,ang
from PIL import Image
records=[]; pending=[];global_boot={};global_extreme={};clocks=set();windows=[];pump=[];clearrows=[]
plan=json.loads((D.parent/'motion/capture-candidate-A/target-plan.json').read_bytes())
prefix='Ada-R3-A-c2ed94b4-'
dirs=sorted(p for p in (R/'evidence').glob(prefix+'*') if p.is_dir())
timedlabels=['path-main-1x','path-opposite-1x','body-main-1x','path-main-025x','path-opposite-025x','body-main-025x','feet-walk-025x','feet-brake-turn-main-025x','feet-brake-turn-opposite-025x','comb-detail-1x','comb-detail-025x','smoker-wide-1x','smoker-wide-025x','pump-detail-1x','pump-detail-025x']
sequence=[];at=0.
for x in P['playlist']:
    n=x['clip'];d=x.get('duration',P['clips'][n]['duration'])
    for _ in range(x.get('repeat',1)):sequence.append((n,at,at+d));at+=d
for d in dirs:
    if mode=='target' and d.name[len(prefix):] in timedlabels:continue
    status=(d/'status.txt').read_text().split() if (d/'status.txt').exists() else []
    if not status or status[0]!='complete':pending.append(d.name);continue
    rows=list(csv.DictReader((d/'frames.csv').open()));files=sorted(d.glob('[0-9][0-9][0-9][0-9][0-9].png'));assert len(rows)==len(files)==int(status[1]),d
    svr=d.with_name(d.name+'-server.csv');sv=list(csv.DictReader(svr.open()));I=json.loads((d/'identity.json').read_bytes())
    ids={'source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','atlas_sha256':'atlasSHA256','pose_sha256':'poseSHA256'}
    assert all(I[ids[k]]==v for k,v in E.items()),d
    assert all(all(r[k]==v for k,v in E.items()) and r['variant']==I['variant'] and r['asset']==I['asset'] for r in rows+sv),d
    assert set(r['epoch'] for r in rows)==set(r['epoch'] for r in sv) and set(r['entity_id'] for r in rows)==set(r['id'] for r in sv)
    metrics=json.loads((d/'capture-metrics.json').read_bytes());assert metrics['framesCaptured']==len(rows) and metrics['writerErrors']==0
    with Image.open(files[0]) as im:assert hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()==(d/'first-native-rgba-sha256.txt').read_text().strip()
    mx=0;worst=None;maxPiv=0;maxNativePiv=0;bootMin=1e9;bootInter=0;obsAll=[];ext={};pumps=[];stats=[];boots={};mnSole=1e9;maxSole=-1e9
    for start in range(0,len(rows),32):
        rr=rows[start:start+32];q,piv,sep,pair,angles=sample(rr);obs=np.array([[[float(r[k+'_'+a]) for a in 'xyz'] for k in names] for r in rr]);obsAll.append(obs);A=actual(obs)
        er=np.linalg.norm(q-obs,axis=2);pe=er.max()
        if pe>mx:i,j=np.unravel_index(er.argmax(),er.shape);mx=float(pe);worst=[start+i+1,names[j]]
        maxPiv=max(maxPiv,float(piv.max()));maxNativePiv=max(maxNativePiv,float(np.linalg.norm(obs[:,[idx[k] for k in paired]]-obs[:,[idx[k.replace('_parent','_child')] for k in paired]],axis=2).max()))
        assert mx<5e-6 and maxPiv<5e-6 and maxNativePiv<5e-6,d
        bootInter+=int((sep<-1e-6).sum())
        soleY=obs[:,sole,1].min(axis=1)-91;mnSole=min(mnSole,float(soleY.min()));maxSole=max(maxSole,float(soleY.max()))
        for i,r in enumerate(rr):
            n=r['clip'];t=float(r['clip_sec']);source=float(r['source_sec']);fidx=int(r['frame']);clocks.add((n,t));assert files[fidx-1].name==f'{fidx:05d}.png'
            z=dict(take=d.name,frame=fidx,source=source,clip=n,local=t,gap=float(sep[i]),pair=[feet['r'][pair[i]//12],feet['l'][pair[i]%12]])
            if n not in boots or z['gap']<boots[n]['gap']:boots[n]=z
            if n not in global_boot or z['gap']<global_boot[n]['gap']:global_boot[n]=z
            for joint,v in angles.items():
                k=n+':'+joint;w=dict(take=d.name,frame=fidx,source=source,local=t,angle=float(v[i]))
                if k not in ext or w['angle']>ext[k]['angle']:ext[k]=w
                if k not in global_extreme or w['angle']>global_extreme[k]['angle']:global_extreme[k]=w
            a=dict(take=d.name,frame=fidx,source=source,clip=n,local=t,**{k:float(v[i]) for k,v in A.items()})
            if n=='work_bellows':pumps.append(a)
            stats.append(a)
    for v in list(boots.values())+list(ext.values()):v['pngSHA256']=H(d/f"{v['frame']:05d}.png")
    obs=np.concatenate(obsAll);tt=np.array([float(r['source_sec']) for r in rows]);W=[]
    for n,at,end in sequence:
        if n=='turn' and I['variant']=='turn_right':n='turn_right'
        dur=P['clips'][n]['duration']
        for w in C['windows'].get(n,[]):
            a,b=[at+v*dur for v in w['normalized']];b=min(b,end)
            if a<I['from']-1e-6 or b>I['until']+1e-6:continue
            ii=[i for i,r in enumerate(rows) if r['clip']==n and a-1e-8<=tt[i]<=b+1e-8];im=[idx[k] for k in C['marks'][w['foot']][w['kind']]]
            o=obs[ii][:,im] if ii else np.empty((0,len(im),3))
            floor=float(np.abs(o[:,:,1]-91).max()) if ii else None;drift=float(np.linalg.norm(o-o[0],axis=2).max()) if ii else None
            W.append(dict(clip=n,range=[a,b],foot=w['foot'],kind=w['kind'],samples=len(ii),floor=floor,drift=drift))
    sm={k:dict(min=min(v[k] for v in stats),max=max(v[k] for v in stats),negativeRows=sum(v[k]<-1e-6 for v in stats),positiveRows=sum(v[k]>0 for v in stats)) for k in ('left','right','pad','combHead','smokerHead','tools','angle','board','hinge','hingeWitness','padDist','aim','aimFace','toolFloor')}
    # Exact per-take extremal prop evidence; screenshot index chooses native row, no synthetic frame.
    for k in ('left','right','pad','combHead','smokerHead','tools','toolFloor'):
        v=min(stats,key=lambda v:v[k]);sm[k]['minimumFrame']=v['frame'];sm[k]['minimumFrameSHA']=H(d/f"{v['frame']:05d}.png")
    records.append(dict(take=d.name,identity=I,count=len(rows),frameCSVSHA256=H(d/'frames.csv'),serverCSVSHA256=H(svr),identitySHA256=H(d/'identity.json'),maxWorldParityB=mx,worst=worst,maxExportJointB=maxPiv,maxNativeJointB=maxNativePiv,bootIntersectionRows=bootInter,bootWorstPerClip=boots,minSoleVertexB=mnSole,maxLowestSoleB=maxSole,stats=sm,supportWindows=W,pump=pumps,jointExtremes=ext))
    windows.extend(W);pump.extend(pumps)
    print('TAKE',d.name,len(rows),flush=True)
props={}
for k in ('left','right','pad','combHead','smokerHead','tools','angle','board','hinge','hingeWitness','padDist','aim','aimFace','toolFloor'):
    props[k]=dict(min=min(v['stats'][k]['min'] for v in records),max=max(v['stats'][k]['max'] for v in records),negativeRows=sum(v['stats'][k]['negativeRows'] for v in records),positiveRows=sum(v['stats'][k]['positiveRows'] for v in records))
pwindows={}
for k in ('firstHold','secondHold','firstStroke','secondStroke'):
    a,b=C['pump'][k];z=[v for v in pump if a-1e-8<=v['local']<=b+1e-8]
    if z:pwindows[k]=dict(samples=len(z),minDegree=min(v['angle'] for v in z),maxDegree=max(v['angle'] for v in z),minGap=min(v['board'] for v in z),maxGap=max(v['board'] for v in z),maxHinge=max(v['hinge'] for v in z),padSATMin=min(v['pad'] for v in z),padSATMax=max(v['pad'] for v in z),contactRows=sum(abs(v['pad'])<=C['pump']['maximumAbsoluteContactSATBlocks'] for v in z))
active=[v for v in pump if v['angle']>1.]
activeStats=dict(samples=len(active),minCombAim=min(v['aim'] for v in active) if active else None,maxFaceAim=max(v['aimFace'] for v in active) if active else None,passRows=sum(v['aim']>=C['pump']['minimumNozzleDotComb'] and v['aimFace']<=C['pump']['maximumNozzleDotFace'] for v in active))
good=[w for w in windows if w['samples']>=2]
W=dict(windows=len(windows),undersampled=len(windows)-len(good),floorMaxB=max((w['floor'] for w in good),default=None),driftMaxB=max((w['drift'] for w in good),default=None),failed=[w for w in good if w['floor']>C['maximumAbsoluteFloorErrorBlocks'] or w['drift']>C['maximumTotalAnchorDisplacementBlocks']])
result=dict(scope='Ada real native server/client exact 649 marks, boots SAT frozen actual geometry at observed clocks; actual native 8-corner props, grip and pump board/hinge, source/render parity.',mode=mode,identity=E,takes=len(records),pending=pending,frames=sum(v['count'] for v in records),actualLandmarks=len(names),worldComparisons=len(names)*sum(v['count'] for v in records),uniqueNativeClocks=len(clocks),maxWorldParityB=max(v['maxWorldParityB'] for v in records),maxNativePairedPivotB=max(v['maxNativeJointB'] for v in records),maxFrozenRigidPivotB=max(v['maxExportJointB'] for v in records),bootPairsPerClock=144,intersectionRows=sum(v['bootIntersectionRows'] for v in records),bootMinimumByClip=global_boot,actualProps=props,maxSolePenetrationB=-min(v['minSoleVertexB'] for v in records),maxLowestSoleB=max(v['maxLowestSoleB'] for v in records),supportCoverage=W,pumpWindows=pwindows,activePumpAim=activeStats,jointExtremeNative=global_extreme,records=records)
out=D/('native-A-'+mode+'-rig.json');assert not out.exists();out.write_text(json.dumps(result,indent=2,default=lambda x:x.item()));print('RESULT',H(out));print(json.dumps({k:v for k,v in result.items() if k not in ('records','jointExtremeNative')},indent=2,default=lambda x:x.item()))
