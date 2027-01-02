import json,sys,math,hashlib
import numpy as np
from scipy.spatial.transform import Rotation as RR
from pathlib import Path
W=Path(__file__).parent.resolve();O=W.parents[1]/'repo/art/experiments/npc-lab/batch-02/npc-004-apothecary'
d=json.load(open(W/'scene.json'));bb=json.load(open(O/'apothecary.bbmodel'));g=json.load(open(O/'lab-004.geometry.json'));m=json.load(open(O/'lab-004.motion.json'));assert set(g['nodes'])==set(d['bones']); assert all(set(s['r'])|set(s['p']) <= set(g['nodes']) for c in m['clips'].values() for s in c['samples']);assert len(bb['elements'])==121 and len(g['nodes'])==23
def pose(s):
 out={}
 for k,b in d['bones'].items():
  par=b['parent'];cp=np.array(b['origin'])
  if par:
   pp,pr=out[par];off=cp-np.array(d['bones'][par]['origin']);wp=pp+pr.apply(off+np.array(s['p'].get(k,[0,0,0])));wr=pr*RR.from_euler('xyz',s['r'].get(k,[0,0,0]),degrees=True)
  else:wp=cp+np.array(s['p'].get(k,[0,0,0]));wr=RR.from_euler('xyz',s['r'].get(k,[0,0,0]),degrees=True)
  out[k]=wp,wr
 return out
slip=[];soles=[];pair={}
for clip,c in d['clips'].items():
 for sm in c['samples']:
  t=sm['t'];a=pose(sm)
  for j,side in enumerate(('r','l')):
   base,rot=a['shoe_'+side];off=np.array([0,0,-t*.7470703125*16 if clip=='walk' else 0]);bottom=[base+rot.apply([x,-1.65,z])+off for x in (-1.725,1.725) for z in (-2.585,1.565)];mn=min(p[1] for p in bottom);soles.append(mn)
   if clip=='walk':
    phase=t/1.28+j*.5;q=phase%1
    if .59*.16 <=q<= .59*.74:pair.setdefault((side,math.floor(phase)),[]).append(base+off)
   if clip=='arrival':
    tt=max(0,min(5,(t-.38)/.62));idx=min(4,int(tt))
    if j!=(idx%2):pair.setdefault(('arrival'+side,idx),[]).append(base+off)
for a in pair.values():
 if len(a)>1:slip.append(max(np.linalg.norm(x-a[0]) for x in a))
print(json.dumps({'cuboids':len(bb['elements']),'bones':len(g['nodes']),'clips':list(m['clips']),'max_flat_support_drift_mm':max(slip)/16*1000,'minimum_sole_height_mm':min(soles)/16*1000,'samples':sum(len(c['samples']) for c in d['clips'].values())},indent=2))
