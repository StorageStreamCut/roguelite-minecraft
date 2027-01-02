import bpy,math,json
from pathlib import Path
import os
from mathutils.bvhtree import BVHTree
w=Path(os.environ['NPC008_WORK']).resolve()
r=Path(os.environ['NPC008_OUT']).resolve()
m=json.loads((w/'motion.json').read_text())
s=bpy.context.scene;rig=bpy.data.objects['NPC-008 | Ivo']
objs={o.name.split('.')[-1]:o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Ivo | roof sweep.')}
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
# Physical overlaps of nonadjacent nodes. Exclude lower_r ↔ tool as their intentional grip.
pairs=[('flue_brush',b) for b in ['head','hair','cap','torso','coat','scarf','belt','back','rodcase','thigh_r','thigh_l','shin_r','shin_l','shoe_r','shoe_l','upper_l','lower_l'] if b in objs]+[('lower_l',b) for b in ['head','hair','cap','torso','coat','scarf','rodcase'] if b in objs]+[('rodcase',b) for b in ['head','hair','cap','upper_l','lower_l','upper_r','lower_r'] if b in objs]
results={}
for lab in m:
 rig.animation_data.action=bpy.data.actions['008 | '+lab]
 hits={}
 for i in range(m[lab]['duration_frames']+1):
  s.frame_set(i+1);bpy.context.view_layer.update()
  d={n:tree(o) for n,o in objs.items()}
  for a,b in pairs:
   if d[a].overlap(d[b]):hits.setdefault(a+' × '+b,[]).append(i+1)
 results[lab]={p:[len(fs),min(fs),max(fs)] for p,fs in hits.items()}
print(json.dumps(results,indent=2));(w/'collisions.json').write_text(json.dumps(results,indent=2))
