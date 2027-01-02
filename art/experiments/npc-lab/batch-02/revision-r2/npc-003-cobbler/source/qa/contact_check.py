"""Numerical cross-check of the evaluated Blender pose; not a substitute for playback."""
import os,sys,json,math,bpy,pathlib,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
C=json.load(open(os.environ['QA_CONFIG']));p=pathlib.Path(C['blend']);bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE');act=bpy.data.actions[C['action']];rig.animation_data.use_nla=False;rig.animation_data.action=act;f=float(act.frame_range.x)
md=json.load(open(C['motion']));t=0;seq=[]
for v in md['playlist']:
 for i in range(v.get('repeat',1)):
  d=v.get('duration',md['clips'][v['clip']]['duration']);seq.append((v['clip'],t,t+d));t+=d
def geom(n,dg):
 o=bpy.data.objects[n].evaluated_get(dg);return [o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]
def tree(v,faces):return BVHTree.FromPolygons(v,faces)
def mindist(n,m,cache):
 av,at=cache[n][:2];bv,bt=cache[m][:2]
 if at.overlap(bt):return 0.
 return min([bt.find_nearest(v)[3] for v in av]+[at.find_nearest(v)[3] for v in bv])
shoes=['fore sole '+d for d in 'rl']+['separate heel '+d for d in 'rl']; knees=[n+' '+d for d in 'rl' for n in ('knee','wool hose')]; tools=['bristle block','low heel','workpiece / welt','palm r','palm l','portrait']
history={}; stats={c:dict(floor=99.,loft=[0,0],knee_gap=0,strokes=0,stance_witness_max=0,samples=0) for c,a,b in seq};lowest=99;brush=[];contact=[]
for i in range(round(t*48)+1):
 time=i/48;fr=f+24*time;s.frame_set(int(fr),subframe=fr-int(fr));dg=bpy.context.evaluated_depsgraph_get();clip=next((c for c,a,b in seq if a<=time<b),seq[-1][0]);
 if not i or prevclip!=clip:history={}
 prevclip=clip;k=stats[clip];k['samples']+=1
 cache={}
 for n in shoes+knees+(tools if 'buff' in clip or 'inspect' in clip else []):
  vv,fa=geom(n,dg);cache[n]=(vv,tree(vv,fa),fa)
 for h,d in enumerate('rl'):
  for n in ('fore sole '+d,'separate heel '+d):
   vv=cache[n][0]; zz=min(v.z for v in vv);k['floor']=min(k['floor'],zz)
   for j,v in enumerate(vv):
    key=n+':'+str(j);active=abs(v.z)<.0008
    if not active:history.pop(key,None);continue
    if key not in history: history[key]=(i,v.copy())
    else:
     pi,pv=history[key]
     if i-pi>=5:k['stance_witness_max']=max(k['stance_witness_max'],(v.xy-pv.xy).length)
  k['loft'][h]=max(k['loft'][h],min(v.z for n in ('fore sole '+d,'separate heel '+d) for v in cache[n][0]))
  k['knee_gap']=max(k['knee_gap'],mindist('knee '+d,'wool hose '+d,cache))
 if 'buff' in clip:
  h=mindist('bristle block','low heel',cache);w=mindist('bristle block','workpiece / welt',cache);brush.append((time,h,w))
  if min(h,w)<.005:contact.append(time)
durmax=max(b for c,a,b in seq)
o={'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sample_hz':48,'unit':'blocks / Blender world. True articulated mesh; triangle intersections count as zero separation, not a penetration-depth measurement.','review_duration_s':durmax,'per_phase':stats,'brush_samples':brush,'brush_inside_5mm_ranges':[]}
for tm in contact:
 rr=o['brush_inside_5mm_ranges']
 if rr and tm-rr[-1][1]<.04:rr[-1][1]=tm
 else:rr.append([tm,tm])
dest=pathlib.Path(C['out'])/'contact-check.json';dest.write_text(json.dumps(o,indent=2));print('QA RESULT',out if False else str(dest), {n:{k:round(v,5) for k,v in x.items() if isinstance(v,float)} for n,x in stats.items()},o['brush_inside_5mm_ranges'])
