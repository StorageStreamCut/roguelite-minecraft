import bpy,math,json
from mathutils import Vector
from pathlib import Path
sc=bpy.context.scene;rig=bpy.data.objects['Vesna | Armature']; foot={};path=Path(__file__).resolve().parent
for side in 'rl':
 ob=bpy.data.objects['shoe_'+side+' | carved volumes']
 pts=[v.co.copy() for v in ob.data.vertices];low=min(v.z for v in pts);bottom=[v for v in pts if abs(v.z-low)<1e-6];toe=min(v.y for v in bottom);heel=max(v.y for v in bottom)
 foot[side]=(ob,*[sum((v for v in bottom if abs(v.y-y)<1e-6),Vector((0,0,0)))/sum(abs(v.y-y)<1e-6 for v in bottom) for y in (toe,heel)])
P=1.25;a=.75;b=a+.5+P/2;c=b+2.5*P;d=c+P/2+.5
def state(t):
 if t<a:return 0,0,0,'idle'
 if t<a+.5:return 0,1.18*math.sin(math.pi*((t-a)/.5)**2*(3-2*(t-a)/.5))**2,0,'prep'
 if t<b:return ((t-a-.5)/P)**2,0,0,'walking'
 if t<c:return .25+(t-b)/P,0,0,'walking'
 if t<c+P/2:
  u=(t-c)/(P/2);return 2.75+.5*u-.25*u*u,0,0,'walking'
 if t<d:return 3,0,1.12*math.sin(math.pi*((t-c-P/2)/.5)**2*(3-2*(t-c-P/2)/.5))**2,'settle'
 return 3,0,0,'idle'
minz=100;max_stance_z=0;max_drift=0;last={};segments=[];swingpeak=0;maxstep=0;anchors={};moving=0
for k in range(0,(sc.frame_end-1)*2+1):
 f=1+k/2;sc.frame_set(math.floor(f),subframe=f%1);t=k/48;p,rr,ll,part=state(t)
 for side in 'rl':
  ob,toe,heel=foot[side];h=ob.matrix_world@heel;v=ob.matrix_world@toe;bottom=min(h.z,v.z);minz=min(minz,bottom);ph=(p+(0 if side=='r' else .5))%1
  support= ph<.4999 if part=='walking' else (rr if side=='r' else ll)<1e-5
  if not support:swingpeak=max(swingpeak,bottom);last.pop(side,None);continue
  moving+=1;max_stance_z=max(max_stance_z,bottom);name='heel' if h.z<v.z-1e-5 else 'toe' if v.z<h.z-1e-5 else 'flat';pt=h if name!='toe' else v
  if side not in last or last[side]!=name:anchors[side]=pt.copy()
  dp=pt-anchors[side];max_drift=max(max_drift,math.hypot(dp.x,dp.y));last[side]=name
info={'scene':'Blender actual reopened 4.3.2, FK 48 samples/s','samples':(sc.frame_end-1)*2+1,'support_foot_samples':moving,'floor_min_blocks':round(minz,6),'max_stance_gap_blocks':round(max_stance_z,6),'max_heel_or_toe_drift_within_continuous_contact_blocks':round(max_drift,6),'swing_clearance_peak_blocks':round(swingpeak,6),'bones':len(rig.data.bones),'mesh_sections':sum(o.type=='MESH' for o in bpy.data.collections['01 · Vesna / editable'].objects),'actions':[x.name for x in bpy.data.actions if x.name in ('walk','start','stop','idle','inspect_glass','showcase')],'packed_atlas':any(i.packed_file for i in bpy.data.images)}
print('VALIDATION',json.dumps(info));(path/'validation.json').write_text(json.dumps(info,indent=2))
