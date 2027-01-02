import bpy,json,math
from mathutils.bvhtree import BVHTree
from pathlib import Path
sc=bpy.context.scene
pairs=[('head','back'),('vessel','head'),('vessel','torso'),('shoe_l','shoe_r'),('shin_l','shin_r'),('vessel','thigh_l'),('vessel','back')]
out={a+' vs '+b:[] for a,b in pairs}
for f in range(1,sc.frame_end+1):
 sc.frame_set(f);ts={}
 for n in {v for p in pairs for v in p}:
  ob=bpy.data.objects[n+' | carved volumes'];ts[n]=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons],all_triangles=False)
 for a,b in pairs:
  if ts[a].overlap(ts[b]):out[a+' vs '+b].append(f)
stats={k:{'frames':len(v),'span':[min(v),max(v)] if v else None} for k,v in out.items()};print('OVERLAP',stats)
(Path(__file__).resolve().parent/'surface-contact.json').write_text(json.dumps({'method':'Blender actual BVH surface intersection, each original frame, no broad joint / grip contacts counted','sample_frames':sc.frame_end,'pairs':stats},indent=2))
