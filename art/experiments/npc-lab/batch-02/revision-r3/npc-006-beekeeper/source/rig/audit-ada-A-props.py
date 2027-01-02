"""Ada frozen runtime baseline actual landmark co-location and props measured, not native MC."""
from pathlib import Path
import numpy as np,json,hashlib,sys
D=Path(__file__).resolve().parent.parent/'stage-ada-r3-A-b52'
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
COMB=['comb_handle','comb_top','comb_bottom','comb_side_l','comb_side_r','comb_relief','comb_wax_edge','comb_peg','comb_pin']+['comb_wax_'+str(i) for i in range(5)]
SMOKER=['smoker_handle','smoker_neck','smoker_cylinder','smoker_side_r','smoker_side_l','smoker_base','smoker_top_hoop','smoker_lid','smoker_spout','smoker_return','smoker_heat_guard','nozzle_lip']+['nozzle_rail_'+str(i) for i in range(3)]+['bellows_paddle','bellows_lever','bellows_cheek','bellows_mount','hinge_rail','bellows_folded','bellows_outer_rail']+['bellows_pleat_'+str(i) for i in range(3)]
HEAD=['portrait','nose_bridge','nose_tip','cheek_l','cheek_r','veil_chin','veil_front_l','veil_front_r','veil_cheek_l','veil_cheek_r','brim_shelf','brim_front','brim_l','brim_r','hat_crown','hat_crown_mid','hat_crown_tip','veil_back','veil_rolled']
def Y(q,n):
    a=q[:,idx[n+'_corner_2']]-q[:,idx[n+'_corner_0']]
    return a/np.linalg.norm(a,axis=1)[:,None]
def unit(a):return a/np.linalg.norm(a,axis=1)[:,None]
R={}
for n,c in P['clips'].items():
    ts=np.array([f['t'] for f in c['frames']]);skin=np.array([f['skin'] for f in c['frames']]).reshape(-1,len(P['bones']),3,4)
    q=np.einsum('tmij,mj->tmi',skin[:,b],pts)
    left=sat(rect(q,['left_palm','left_thumb','left_fingers']),rect(q,['comb_handle','comb_peg']))
    right=sat(rect(q,['right_palm','right_fingers']),rect(q,['smoker_handle','smoker_return']))
    pad=sat(rect(q,['pump_thumb_pad']),rect(q,['bellows_paddle']))
    combHead=sat(rect(q,COMB),rect(q,HEAD))
    smokerHead=sat(rect(q,SMOKER),rect(q,HEAD))
    tools=sat(rect(q,COMB),rect(q,SMOKER))
    pv=[idx[k+'_corner_'+str(i)] for k in SMOKER+COMB for i in range(8)]
    toolFloor=q[:,pv,1].min(axis=1)+np.array([f['root'][1] for f in c['frames']])
    out=dict(leftGrip=measure(left,ts),rightGrip=measure(right,ts),thumbPad=measure(pad,ts),combHead=measure(combHead,ts),smokerHead=measure(smokerHead,ts),toolSeparation=measure(tools,ts),toolFloor=measure(toolFloor,ts))
    if n=='work_bellows':
      angle=11-np.degrees(np.arccos(np.clip(np.sum(Y(q,'bellows_cheek')*Y(q,'bellows_mount'),axis=1),-1,1)))
      board=np.linalg.norm(q[:,idx['outer_board']]-q[:,idx['inner_board']],axis=1)
      hinge=np.linalg.norm(q[:,idx['bellows_pivot_parent']]-q[:,idx['bellows_pivot_child']],axis=1)
      padDist=np.linalg.norm(q[:,idx['thumb_contact']]-q[:,idx['lever_pad']],axis=1)
      no=q[:,idx['nozzle_hollow_axis']]
      direction=unit(q[:,idx['nozzle_forward_1D']]-no);comb=unit(q[:,idx['comb_work_face']]-no);face=unit(q[:,idx['face_witness']]-no)
      aim=np.sum(direction*comb,axis=1);af=np.sum(direction*face,axis=1)
      active=angle>1
      witnesses=[]
      for at in (1.05,1.82,2.41,2.91,3.6):
        k=int(np.abs(ts-at).argmin());witnesses.append(dict(t=float(ts[k]),closingDeg=float(angle[k]),boardGapB=float(board[k]),thumbPadSATB=float(pad[k])))
      out['mechanism']=dict(minClosingDeg=float(angle.min()),maxClosingDeg=float(angle.max()),minBoardGapB=float(board.min()),maxBoardGapB=float(board.max()),maxHingeDriftB=float(hinge.max()),minThumbContactGapB=float(padDist.min()),activeSamples=int(active.sum()),minCombAim=float(aim[active].min()),maxCombAim=float(aim[active].max()),minFaceAim=float(af[active].min()),maxFaceAim=float(af[active].max()),witnesses=witnesses)
    R[n]=out
a=dict(scope='exact R3-A augmented runtime 48Hz source articulated mechanism actual geometry only',poseSHA256=hashlib.sha256((D/'runtime/pose.json').read_bytes()).hexdigest(),clips=R)
o=D/'A-prop-audit.json';assert not o.exists();o.write_text(json.dumps(a,indent=2));print(hashlib.sha256(o.read_bytes()).hexdigest());print(json.dumps(R))
