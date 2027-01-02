import bpy,json,math
from pathlib import Path
from mathutils import Vector
W=Path(__file__).resolve().parent;S=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');D=json.loads((W/'scene-data.json').read_text());raw=D['clips'];check={};wind=0;amin=100;maxdrift=0
def rootdist(n,t):
 d=raw[n]['duration'];D=13.7;ST=.56
 if n=='walk':return D*t/d
 if n=='start_to_walk':m=D*(.5-ST/2);return m*(t/d)**(d*D/(1.125*m))
 if n=='walk_to_rest':m=D*ST/2;return m*(1-(1-t/d)**(d*D/(1.125*m)))
 return 0
for n,cl in raw.items():
 rig.animation_data.action=bpy.data.actions['NPC003 / '+n];ent={};d=cl['duration'];support={'r':[],'l':[]};lo=100;bo=0;hw=0
 for i in range(math.ceil(d*96)+1):
  t=min(d,i/96);fr=1+t*24;S.frame_set(int(fr),subframe=fr-int(fr));dg=bpy.context.evaluated_depsgraph_get();b=rig.evaluated_get(dg);trav=rootdist(n,t)/16
  for s in ('r','l'):
   shoe=b.pose.bones['shoe_'+s];sh=b.pose.bones['shin_'+s];s0=rig.data.bones['shoe_'+s];m=shoe.matrix@s0.matrix_local.inverted();p=m@(s0.head_local+Vector((0,-.08,-1.45/16)));phase=((t/d if n=='walk' else 0)+(.5 if s=='l' else 0))%1
   # Compare a fixed anchor across a contiguous stance rather than across the loop wrap.
   in_stance=(.004<phase<.555) if n=='walk' else ((s=='l') if n=='start_to_walk' else (s=='r') if n=='walk_to_rest' else True)
   support[s].append((i,(p.x,p.y-trav),in_stance));bind=sh.matrix@sh.bone.matrix_local.inverted()@s0.head_local;bo=max(bo,(bind-shoe.head).length)
   for xx in [-1,1]:
    for zz in [-3.05,1.87]:
     ground=m@Vector(((D['nodes']['shoe_'+s]['p'][0]+xx*1.6)/16,zz/16,0));lo=min(lo,ground.z)
 for side,ss in support.items():
  run=[];dr=0
  for i,p,st in ss+[(None,None,False)]:
   if st:run.append(p)
   else:
    if run:dr=max(dr,max(math.dist(run[0],x) for x in run));run=[]
  ent[side+'_stance_anchor_max_drift_blocks']=round(dr,5);maxdrift=max(maxdrift,dr)
 ent['lowest_sampled_outsole_blocks']=round(lo,6);ent['max_shin_shoe_attachment_error_blocks']=round(bo,7);ent['samples']=i if isinstance(i,int) else math.ceil(d*96)+1;check[n]=ent;amin=min(amin,lo)
print('QA',json.dumps(check,sort_keys=True));(W/'foot-check.json').write_text(json.dumps(check,indent=2))
