"""Measured exported runtime bank at 240 Hz; explicitly not Minecraft proof."""
from pathlib import Path
import numpy as np,json,hashlib,sys,math
D=Path(__file__).resolve().parent
bank=Path(sys.argv[1]);out=Path(sys.argv[2]);P=json.loads(bank.read_text('utf8'));C=json.loads((D/'support-predeclared-B.json').read_text('utf8'))
assert not out.exists()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
M=P['landmarks']; names=list(M);B=np.array([v['bone'] for v in M.values()]);pts=np.array([v['point']+[1.] for v in M.values()])
parts=P['parts'];assert all(n in M for f in C['marks'].values() for seq in f.values() for n in seq)
def index(name):return names.index(name)
def sample(clip,t):
 fs=clip['frames'];ts=np.array([x['t'] for x in fs]);lo=min(np.searchsorted(ts,t,side='right')-1,len(fs)-2);lo=max(0,lo);a,b=fs[lo],fs[lo+1];u=np.clip((t-a['t'])/(b['t']-a['t']),0,1)
 skin=np.array(a['skin'])*(1-u)+np.array(b['skin'])*u;skin=skin.reshape(len(P['bones']),3,4)
 root=np.array(a['root'])*(1-u)+np.array(b['root'])*u
 marks=np.einsum('mij,mj->mi',skin[B],pts)
 theta=np.deg2rad(root[3]);co,si=np.cos(theta),np.sin(theta);R=np.array([[co,0,si],[0,1,0],[-si,0,co]])
 return marks@R.T+root[:3],skin,root
sole_names={f:[n for n in names if n.startswith('fore_sole_bottom_'+f+'_') or n.startswith('heel_bottom_'+f+'_')] for f in ('r','l')}
heel_names=['workpiece_heel_corner_'+str(i) for i in range(8)]
brush_names=['dauber_bristle_corner_'+str(i) for i in range(8)]
R={}
for n,clip in P['clips'].items():
 d=clip['duration'];ts=np.linspace(0,d,round(d*240)+1);m=[];skins=[];roots=[]
 for t in ts:
  a,b,r=sample(clip,t);m.append(a);skins.append(b);roots.append(r)
 m=np.array(m);ss=np.array(skins);rr=np.array(roots)
 floor=[m[:,[index(k) for k in sole_names[f]],1].min(axis=1) for f in ('r','l')]
 W=[]
 for w in C['windows'].get(n,[]):
  a,b=np.array(w['normalized'])*d;valid=(ts>=a-1e-8)&(ts<=b+1e-8);ix=[index(k) for k in C['marks'][w['foot']][w['kind']]];q=m[valid][:,ix,:]
  assert len(q)>1
  dev=np.max(np.linalg.norm(q-q[0],axis=2));fy=np.max(np.abs(q[:,:,1]));W.append(dict(w,samples=len(q),maxAnchorDrift=float(dev),maxFloorAbs=float(fy),passes=bool(dev<=C['maximumTotalAnchorDisplacementBlocks'] and fy<=C['maximumAbsoluteFloorErrorBlocks'])))
 R[n]=dict(samples=len(ts),minSoleY=float(min(np.min(floor[0]),np.min(floor[1]))),maxLowestSupportY=float(np.max(np.minimum(floor[0],floor[1]))),rootStart=rr[0].tolist(),rootEnd=rr[-1].tolist(),windows=W)
 if n=='buff_heel':
  # Rear low-heel face plane in authored bank: corner sets 1,3,5,7; transform all bristle vertices.
  times=[];gaps=[];xy=[];valids=[];contacts=[]
  for t,p in zip(ts,m):
   if not .97-1e-9<=t<=2.97+1e-9:continue
   h=p[[index(k) for k in heel_names]];b=p[[index(k) for k in brush_names]]
   a=h[1];ex=h[5]-a;ey=h[3]-a;ez=h[0]-a
   ax=ex/np.linalg.norm(ex);ay=ey/np.linalg.norm(ey);az=ez/np.linalg.norm(ez)
   # Rear outward normal = -towards heel body; correct orientation by actual mesh corners.
   normal=np.cross(ax,ay);normal/=np.linalg.norm(normal);normal*=np.sign(np.dot(normal,-az))
   dz=(b-a)@normal;idx=int(np.argmin(dz));x=float((b[idx]-a)@ax);y=float((b[idx]-a)@ay)
   gaps.append(float(dz[idx]));xy.append([x,y]);times.append(float(t));valids.append(bool(-1e-4<=x<=np.linalg.norm(ex)+1e-4 and -1e-4<=y<=np.linalg.norm(ey)+1e-4));contacts.append(idx)
  ar=np.array(xy);tm=np.array(times);st=[]
  for a,b in C['brushHeel']['threeUnequalStrokeWindowsLocalSeconds']:
   v=ar[(tm>=a-1e-9)&(tm<=b+1e-9)]
   st.append({'window':[a,b],'samples':len(v),'tangentialXSpanBlocks':float(np.ptp(v[:,0])),'tangentialTravelBlocks':float(np.linalg.norm(np.diff(v,axis=0),axis=1).sum())})
  R[n]['bristleRearFaceContact']={'samples':len(times),'minSignedGap':min(gaps),'maxSignedGap':max(gaps),'allWithinFaceBounds':all(valids),'contactCornerIndices':sorted(set(contacts)),'threeStrokes':st,'passes':bool(all(valids) and max(abs(np.array(gaps)))<=.005)}
bad=[(n,w) for n,v in R.items() for w in v['windows'] if not w['passes']]
result={'scope':'native runtime bank source-space export math at 240Hz, no game claim','poseSHA256':sha(bank),'motionSHA256':P['motionSHA256'],'predeclaredSHA256':sha(D/'support-predeclared-B.json'),'clips':R,'maxDeclaredWindowFloorError':max(w['maxFloorAbs'] for v in R.values() for w in v['windows']),'maxDeclaredWindowDrift':max(w['maxAnchorDrift'] for v in R.values() for w in v['windows']),'failedDeclaredWindows':bad}
out.write_text(json.dumps(result,indent=2),'utf8')
print(json.dumps({k:v for k,v in result.items() if k!='clips'}));print(json.dumps(R['buff_heel']['bristleRearFaceContact']));print('ALL SOLES',min(v['minSoleY'] for v in R.values()),max(v['maxLowestSupportY'] for v in R.values()))
