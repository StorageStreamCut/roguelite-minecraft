"""Vesna frozen runtime baseline actual landmark co-location and props measured, not native MC."""
from pathlib import Path
import numpy as np,json,hashlib,sys
D=Path(__file__).resolve().parent.parent/'stage-vesna-r3-A-b52'
P=json.loads((D/'runtime/pose.json').read_bytes());L=list(P['landmarks']);idx={n:i for i,n in enumerate(L)}
b=np.array([v['bone'] for v in P['landmarks'].values()]);pts=np.array([v['point']+[1.] for v in P['landmarks'].values()])
def rect(q,names):
    v=np.stack([q[:,[idx[n+'_corner_'+str(i)] for i in range(8)]] for n in names],axis=1)
    return v.mean(axis=2),np.stack([v[:,:,4]-v[:,:,0],v[:,:,2]-v[:,:,0],v[:,:,1]-v[:,:,0]],axis=2)/2.
def sat(a,b):
    x,e=a;y,f=b;nt,nx,_=x.shape;ny=y.shape[1]
    normal=lambda v:np.cross(v,np.roll(v,1,axis=2))
    axes=np.concatenate([np.broadcast_to(normal(e)[:,:,None],(nt,nx,ny,3,3)),np.broadcast_to(normal(f)[:,None,:],(nt,nx,ny,3,3)),np.cross(e[:,:,None,:,None,:],f[:,None,:,None,:,:]).reshape(nt,nx,ny,9,3)],axis=3)
    ln=np.linalg.norm(axes,axis=4);ok=ln>1e-10;axes/=np.where(ok,ln,1.)[:,:,:,:,None]
    radius=np.abs(np.einsum('tijak,tiek->tijae',axes,e)).sum(axis=4)+np.abs(np.einsum('tijak,tjek->tijae',axes,f)).sum(axis=4)
    g=np.abs(np.einsum('tijak,tijk->tija',axes,y[:,None,:,:]-x[:,:,None,:]))-radius;g[~ok]=-1e8
    return g.max(axis=3).min(axis=(1,2))
def measure(v,ts):
    k=int(v.argmin());return dict(minimumB=float(v[k]),minAtSec=float(ts[k]),maxB=float(v.max()),negativeCount=int((v< -1e-6).sum()),samples=len(v))
R={}
for n,c in P['clips'].items():
    ts=np.array([f['t'] for f in c['frames']]);skin=np.array([f['skin'] for f in c['frames']]).reshape(-1,len(P['bones']),3,4)
    q=np.einsum('tmij,mj->tmi',skin[:,b],pts)
    left=sat(rect(q,['left_palm','left_thumb','left_fingers']),rect(q,['bottle_neck','bottle_rim']))
    right=sat(rect(q,['right_palm','right_thumb','right_glove']),rect(q,['pipe_wrap','pipe_shaft']))
    head=sat(rect(q,['bottle_foot','bottle_body','bottle_shoulder','bottle_neck','bottle_rim','bottle_east','bottle_west']),rect(q,['face','nose']))
    back=sat(rect(q,['back_blowpipe','back_mouthpiece_0','back_punty','back_mouthpiece_1']),rect(q,['hair_bun','hair_crown','hair_side_part','hair_nape','hairpin','hair_bun_fold']))
    rr=[idx[m] for m in L if m.startswith(('pipe_','mouth_rail_')) and '_corner_' in m]
    pipeFloor=q[:,rr,1].min(axis=1)+np.array([f['root'][1] for f in c['frames']])
    p0=q[:,idx['open_mouthpiece']];p1=q[:,idx['lips']]
    d=np.linalg.norm(p0-p1,axis=1)
    ma=q[:,idx['mouthpiece_forward_1D']]-p0;ha=q[:,idx['lips_forward_1D']]-p1
    dot=(ma*ha).sum(axis=1)/(np.linalg.norm(ma,axis=1)*np.linalg.norm(ha,axis=1))
    out=dict(leftGrip=measure(left,ts),rightGrip=measure(right,ts),vesselHead=measure(head,ts),backTubeHair=measure(back,ts),pipeFloor=measure(pipeFloor,ts))
    if n=='blow_test':
      k=int(d.argmin());out['lipOpening']=dict(minGapB=float(d[k]),time=float(ts[k]),mouthAxisDotToLipNormal=float(dot[k]),samples=len(ts))
    R[n]=out
a=dict(scope='exact R3-A augmented runtime 48Hz source proof only',poseSHA256=hashlib.sha256((D/'runtime/pose.json').read_bytes()).hexdigest(),clips=R)
o=D/'A-prop-audit.json';assert not o.exists();o.write_text(json.dumps(a,indent=2));print(hashlib.sha256(o.read_bytes()).hexdigest());print(json.dumps(R))
