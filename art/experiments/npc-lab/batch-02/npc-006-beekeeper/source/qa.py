import os,json,bpy,math
from pathlib import Path
from mathutils import Vector
import numpy as np
W=Path(__file__).resolve().parent;sc=bpy.context.scene
def verts(o):return np.array([list(o.matrix_world@v.co) for v in o.data.vertices])
def sat(A,B):
 # OBB axes derived from mesh faces (not world AABB).
 if np.any(A.max(0)<B.min(0)+.002) or np.any(B.max(0)<A.min(0)+.002):return False
 def axes(V):
  t=V-V[0];o=[]
  for t0 in sorted(t[1:],key=np.linalg.norm):
   v=t0/(np.linalg.norm(t0)+1e-12)
   if not o or all(abs(i@v)<.001 for i in o):o.append(v)
   if len(o)==3:break
  return o
 a,b=axes(A),axes(B)
 if len(a)!=3 or len(b)!=3:return False
 for x in a+b+[np.cross(i,j) for i in a for j in b]:
  n=np.linalg.norm(x)
  if n<.005:continue
  x=x/n;p=A@x;q=B@x
  if min(p.max(),q.max())-max(p.min(),q.min())<.002:return False
 return True
rig=next(o for o in sc.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==21
for s in ('r','l'):
 assert rig.data.bones['shoe_'+s].parent.name=='shin_'+s and rig.data.bones['shin_'+s].parent.name=='thigh_'+s
GD={n:bpy.data.objects[n] for n in ('sole_r','sole_l')}
contacts=[];floor_min=9;col={};relevant=[o for o in sc.objects if o.type=='MESH' and o.parent==rig]
for f in range(1,sc.frame_end+1):
 sc.frame_set(f);v={o.name:verts(o) for o in relevant}
 for key in GD:floor_min=min(floor_min,v[key][:,2].min())
 if 73<=f<=223:
  for side in ('r','l'):
   vs=v['sole_'+side];contacts.append((f,side,vs[:,2].min(),vs[:,2].max(),vs.mean(0).tolist()))
 props=[o for o in relevant if o.parent_bone in ('smoker','bellows','comb_frame')];body=[o for o in relevant if o.parent_bone in ('torso','belt','head','headwear','back') or o.parent_bone.startswith(('thigh_','shin_','shoe_'))]
 for a in props:
  for b in body:
   if sat(v[a.name],v[b.name]):col.setdefault((a.name,b.name),[]).append(f)
res={}
# Steady world support only, measure root-motion-corrected lateral/fore-aft drift.
for start,end in ((73,102),(103,192),(193,222)):
 runs=[];maxdr=0;ngrp=0
 for side in ('r','l'):
  current=[]
  for f,s,mn,mx,center in contacts:
   if s!=side or not start<=f<=end:continue
   if start==103:
    q=(((f-103)%30)/30+(0 if s=='r' else .5))%1;yes=q<=.54
   elif start==73:
    p=(f-73)/30;pa,pb=(.43,.93) if s=='r' else (.04,.43);yes=p<=pa or p>=pb
   else:
    p=(f-193)/30;pa,pb=(.51,.94) if s=='r' else (.025,.49);yes=p<=pa or p>=pb
   if yes:current.append((f,center))
   else:
    if len(current)>1:runs.append(current)
    current=[]
  if len(current)>1:runs.append(current)
 for g in runs:
  a=np.array([item[1] for item in g]);maxdr=max(maxdr,np.linalg.norm(a-a[0],axis=1).max());ngrp+=1
 res[str(start)+'-'+str(end)]={'stance_intervals':ngrp,'max_world_sole_drift_blocks':round(float(maxdr),6)}
print('ACTUAL_BLENDER_QA',json.dumps({'frames':sc.frame_end,'prop_body_pairs_penetrating_0.002':[(list(k),len(v),min(v),max(v)) for k,v in col.items()],'floor_min_blocks':float(floor_min),'stance':res},ensure_ascii=False))
