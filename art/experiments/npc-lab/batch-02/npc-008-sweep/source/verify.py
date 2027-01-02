from pathlib import Path
import os
import math,json,bpy
from mathutils import Vector
w=Path(os.environ['NPC008_WORK']).resolve()
r=Path(os.environ['NPC008_OUT']).resolve()
s=bpy.context.scene;rig=bpy.data.objects['NPC-008 | Ivo']
m=json.loads((w/'motion.json').read_text())
g=json.loads((w/'geometry.json').read_text())
def world_bone(n):return rig.matrix_world@rig.pose.bones[n].head
def mesh(name):return bpy.data.objects['Ivo | roof sweep.'+name]
def meshpts(name):
 o=mesh(name);return [o.matrix_world@v.co for v in o.data.vertices]
def point_min(n):return min(v.z for v in meshpts(n))
results={}
def frames(label):
 a=bpy.data.actions['008 | '+label];rig.animation_data.action=a
 for i in range(m[label]['duration_frames']+1):
  s.frame_set(i+1);bpy.context.view_layer.update()
  yield i
for lab,c in m.items():
 zs=[];err={'r':[],'l':[]};floor=[];forw=[];allz=[]
 for i in frames(lab):
  phases={'r':(i/c['duration_frames'])%1,'l':(i/c['duration_frames']+.5)%1}
  for side in ['r','l']:
   v=world_bone('shoe_'+side); points=meshpts('shoe_'+side); low=min(x.z for x in points)
   floor.append(low); zs.append(v.z);allz.append(low)
   if lab=='walk' and phases[side]<.55:
    # local clip, external root travel is constant 12.8 rig units per cycle along -Z source (= Blender -Y).
    err[side].append((i,v.y-12.8*(i/c['duration_frames'])/16,low))
   if lab=='passage':
    err[side].append((i,v.y,low))
  if lab in ['sight_flue','test_brush'] and i in (0,c['duration_frames']//2,c['duration_frames']):
   print(lab,'frame',i+1,'hand L',list(world_bone('grip_l')),'head',list(world_bone('head')),'brush bottom',point_min('flue_brush'))
  # foot contact clearance over time
 out={'min_sole_height_blocks':min(allz),'max_sole_height_blocks':max(allz),'frame_count':c['duration_frames']+1}
 if lab=='walk':
  # wrap support intervals around loop boundary when measuring.
  out['contact_max_adjacent_horizontal_drift_blocks']={side:max([abs(b[1]-a[1]) for a,b in zip(arr,arr[1:]) if b[0]==a[0]+1]+[0]) for side,arr in err.items()}
  out['contact_max_absolute_floor_error_blocks']={side:max(abs(a[2]) for a in arr) for side,arr in err.items()}
 if lab=='passage':
  out['near_floor_max_adjacent_horizontal_drift_blocks']={side:max([abs(b[1]-a[1]) for a,b in zip(arr,arr[1:]) if abs(b[2])<.001 and abs(a[2])<.001]+[0]) for side,arr in err.items()}
  out['travel_blocks']=c['travel'][-1]/16
 results[lab]=out
print(json.dumps(results,indent=2))
(w/'verification.json').write_text(json.dumps(results,indent=2))
