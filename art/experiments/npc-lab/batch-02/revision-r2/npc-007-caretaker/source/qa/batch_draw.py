"""Transient draw-call batching only. Never save a modified .blend. Vertex-set equivalence checked on actual poses."""
import bpy,math
from mathutils import Vector
def join(ob,name):
 sel=list(ob);assert len(sel)>1
 bpy.ops.object.select_all(action='DESELECT')
 for o in sel:o.select_set(True)
 bpy.context.view_layer.objects.active=sel[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;return o
def coords(obs,s,frames):
 out=[]
 for t in frames:
  f=math.floor(t);s.frame_set(f,subframe=t-f);dg=bpy.context.evaluated_depsgraph_get();lst=[]
  for ob in obs:
   o=ob.evaluated_get(dg);lst.extend(tuple(round(v,5) for v in o.matrix_world@v0.co) for v0 in o.data.vertices)
  out.append(sorted(lst))
 return out
def run(s,rig,mesh,frames):
 valid=(len(mesh)>1 and all(o.parent==rig and len(o.modifiers)==1 and o.modifiers[0].type=='ARMATURE' and o.modifiers[0].object==rig and len(o.vertex_groups)>=1 and len(o.data.uv_layers)==1 for o in mesh))
 if not valid:return mesh
 expected=coords(mesh,s,frames)
 # Joining the draw copy preserves authoritative rigid weights, UVs and armature. Geometry from source, not a reconstruction.
 merged=join(mesh,'QA draw-only original rigid meshes')
 actual=coords([merged],s,frames);assert actual==expected,'Batched vertices diverged from actual source - do not render'
 floor=[o for o in s.objects if o.type=='MESH' and o.name.startswith('QA ') and o is not merged and o.name!=merged.name];join(floor,'QA draw-only floor')
 return [merged]
