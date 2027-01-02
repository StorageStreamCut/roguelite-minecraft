"""Independently sample the actual frozen animation bank, including world root and animation interpolation. Predeclared contact windows, not velocity-filtered observations."""
import numpy as np,json,hashlib,sys,math
from pathlib import Path
pf,meta,out=map(Path,sys.argv[1:]);P=json.loads(pf.read_text());M=json.loads(meta.read_text());assert M['source_sha256']==P['motionSHA256']; intervals=M['predeclared_stance_normalized'];audit=[];hi=dy=0.
for name,legs in intervals.items():
 clip=P['clips'][name];frames=clip['frames'];T=np.array([v['t'] for v in frames]);root=np.array([v['root'] for v in frames]);skin=np.array([v['skin'] for v in frames]).reshape(len(T),-1,3,4)
 for side,periods in legs.items():
  for lo,ed,how in periods:
   t0=lo*clip['duration'];t1=ed*clip['duration'];ts=np.linspace(t0,t1,math.ceil((t1-t0)*240)+1);i=np.searchsorted(T,ts,'right')-1;i=np.clip(i,0,len(T)-2);w=(ts-T[i])/(T[i+1]-T[i]);q=root[i]+(root[i+1]-root[i])*w[:,None];c=np.cos(np.deg2rad(q[:,3]));s=np.sin(np.deg2rad(q[:,3]));
   for label in (['heel','toe'] if how=='flat' else [how]):
    p=P['landmarks'][('heel_back_' if label=='heel' else 'toe_tip_')+side];v=np.r_[p['point'],1.];a=skin[i,p['bone']]@v;b=skin[i+1,p['bone']]@v;o=a+(b-a)*w[:,None];o=np.column_stack([c*o[:,0]+s*o[:,2],o[:,1],-s*o[:,0]+c*o[:,2]])+q[:,:3];horiz=np.linalg.norm(o[:,[0,2]]-o[0,[0,2]],axis=1);err=float(horiz.max());height=float(abs(o[:,1]).max());audit.append({'clip':name,'foot':side,'phase':how,'anchor':label,'t0':round(t0,6),'t1':round(t1,6),'samples':len(ts),'peakHorizontalDriftBlock':round(err,8),'peakAbsHeightBlock':round(height,8),'worstSlipAt':round(float(ts[horiz.argmax()]),5)});hi=max(hi,err);dy=max(dy,height)
report={'schema':'npc-lab.planned-support/1','poseSHA256':hashlib.sha256(pf.read_bytes()).hexdigest(),'metadataSHA256':hashlib.sha256(meta.read_bytes()).hexdigest(),'fps':240,'worldTrackAppliedExactlyOnce':True,'method':'Uniform + exact endpoint samples per individually authored stance interval, without filtering by output speed or height. Measures selected toe/heel (both during flat stance) in world space. This test runs against the exported pose bank, not a game process.','peakHorizontalDriftBlock':round(hi,8),'peakAbsHeightBlock':round(dy,8),'intervals':audit};out.write_text(json.dumps(report,indent=2)+'\n');print('SUPPORT',len(audit),hi,dy)
