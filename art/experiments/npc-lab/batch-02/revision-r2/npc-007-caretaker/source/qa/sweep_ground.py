"""Reopen the frozen review rig; measure the *actual* posed reed tips relative to the designated work plane. Plane is configured from the agreed art/motion design, never fitted after the fact to an observed stroke."""
import os,pathlib,json,bpy,sys,math,hashlib
from mathutils import Vector
C=json.load(open(os.environ['QA_CONFIG']));p=pathlib.Path(C['out']);p.mkdir(exist_ok=True,parents=True);src=pathlib.Path(C['blend']);bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE');act=bpy.data.actions[C['action']];rig.animation_data.use_nla=False;rig.animation_data.action=act;md=json.load(open(C['motion']));seq=[];base=0
for x in md['playlist']:
 duration=x.get('duration',md['clips'][x['clip']]['duration'])
 for _ in range(x.get('repeat',1)):seq.append((x['clip'],base,base+duration));base+=duration
op=C['sweep_quality'];bristles=[bpy.data.objects[n] for n in op['bristles']];surface=op['plane_blocks_world'];f0=act.frame_range.x;rate=48
rows=[];contact=[]
def vv(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@Vector(v) for v in e.bound_box]
def rootw():
 f=rig.matrix_world@rig.pose.bones['root'].matrix;return f.translation
for tick in range(round(base*rate)+1):
 t=min(tick/rate,base);f=f0+t*24;k=math.floor(f);s.frame_set(k,subframe=f-k);cl,a,b=next((x for x in seq if x[1]-.00001<=t<x[2]-.00001),seq[-1]);vs=[v for obj in bristles for v in vv(obj)];z=min(v.z for v in vs);edge=[v for v in vs if v.z<z+.018];q=sum(edge,Vector())/len(edge);r=rootw()
 rows.append(dict(t=round(t,5),local=round(t-a,5),clip=cl,x=q.x,y=q.y,z=z,clearance=z-surface,root_x=r.x,root_y=r.y))
win=[x for x in rows if x['clip']==op['clip']];indices=[i for i,x in enumerate(win) if abs(x['clearance'])<=op.get('contact_window_blocks',.020)]
for i in indices:
 if not contact or i!=contact[-1][-1]+1:contact.append([i])
 else:contact[-1].append(i)
segments=[]
for ids in contact:
 w=[win[i] for i in ids];xx=[q['x'] for q in w];yy=[q['y'] for q in w];dist=math.hypot(max(xx)-min(xx),max(yy)-min(yy));segments.append(dict(local_range=[w[0]['local'],w[-1]['local']],sample_count=len(w),tip_xy_span_blocks=round(dist,6),tip_xy_path_blocks=round(sum(math.hypot(u['x']-v['x'],u['y']-v['y']) for u,v in zip(w,w[1:])),6),z_range_blocks=[min(q['z'] for q in w),max(q['z'] for q in w)]))
out={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scope':'Actual Blender PREVIEW evaluated mesh, not a simulator or Minecraft','plane_world_z_blocks':surface,'rate_hz':rate,'bristle_meshes':len(bristles),'phases':{},'loading_segments':segments,'capture_pose_times':[]}
for cl in sorted(set(x['clip'] for x in rows)):
 w=[q for q in rows if q['clip']==cl];out['phases'][cl]={'min_reed_world_z':min(q['z'] for q in w),'max_reed_world_z':max(q['z'] for q in w)}
for seg in sorted([q for q in segments if q['sample_count']>2],key=lambda q:q['tip_xy_span_blocks'],reverse=True)[:3]:
 a,b=seg['local_range'];out['capture_pose_times'] += [round(a,4),round((a+b)*.5,4),round(b,4)]
(p/'actual-sweep.json').write_text(json.dumps(out,indent=2)+'\n');print('actual stroke segments',json.dumps(segments)[:650])
