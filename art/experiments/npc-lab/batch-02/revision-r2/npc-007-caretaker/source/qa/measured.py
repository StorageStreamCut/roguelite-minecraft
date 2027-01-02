"""Cross-check world soles, shin contact, actual profession geometry and pivots. Some tests intentionally require NPC-specific probe names."""
import sys,bpy,math,os,json,pathlib,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
c=json.load(open(os.environ['QA_CONFIG']));p=pathlib.Path(c['blend']);md=json.load(open(c['motion']));shape=json.load(open(c['shape']));bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE');act=bpy.data.actions[c['action']];rig.animation_data.use_nla=False;rig.animation_data.action=act;f0=round(act.frame_range.x)
seq=[];t=0
for v in md['playlist']:
 for i in range(v.get('repeat',1)):
  d=v.get('duration',md['clips'][v['clip']]['duration']);seq.append((v['clip'],t,t+d));t+=d
bybone={}
for b in shape['B']:bybone.setdefault(b['b'],[]).append(b['n'])
for sd in 'rl':assert bybone['shoe_'+sd] and bybone['shin_'+sd]
def geometry(n):
 o=bpy.data.objects[n].evaluated_get(dg);vv=[o.matrix_world@v.co for v in o.data.vertices];return vv,BVHTree.FromPolygons(vv,[tuple(p.vertices) for p in o.data.polygons])
def near(bb,cc,cache):
 av,at=cache[bb];bv,bt=cache[cc]
 if at.overlap(bt):return 0.
 return min([bt.find_nearest(v)[3] for v in av]+[at.find_nearest(v)[3] for v in bv])
def center(n):return sum(ca[n][0],Vector())/len(ca[n][0])
PROBES=c.get('contact_probes',[])
extra=list(dict.fromkeys(n for op in PROBES for n in op['from']+op['to']))
scalarpairs=c.get('scalar_mesh_distances',[]);extra=list(dict.fromkeys(extra+[e[k] for e in scalarpairs for k in ('a','b')]))
contract=json.load(open(c['rig_contract'])) if c.get('rig_contract') else {}
markers=contract.get('landmarks',{});markpairs=c.get('landmark_pairs',[])
def world_marker(be,name):
 L=markers[name];p=Vector((L['rest_D'][0],L['rest_D'][2],L['rest_D'][1]))/16
 bone=be.pose.bones[L['bone']];return be.matrix_world@bone.matrix@bone.bone.matrix_local.inverted()@p
stats={cl:{'samples':0,'floor_min_blocks':1.e9,'support_point_drift_max_blocks':0,'shoe_shin_nearest_max_blocks':0,'max_visible_lift':[0,0]} for cl,a,b in seq}
prev=None;hist={};optics={}
for i in range(round(t*36)+1):
 time=i/36;fr=f0+time*24;ii=math.floor(fr);s.frame_set(ii,subframe=fr-ii);dg=bpy.context.evaluated_depsgraph_get();clip=next((cl for cl,a,b in seq if a<=time<b),seq[-1][0]);k=stats[clip];k['samples']+=1
 if prev!=clip:hist={}
 prev=clip
 shoe=[n for sd in ('r','l') for n in bybone['shoe_'+sd]+bybone['shin_'+sd]];ca={n:geometry(n) for n in shoe+extra}
 for side,sd in enumerate('rl'):
  boots=bybone['shoe_'+sd];shin=bybone['shin_'+sd]
  z=min(v.z for n in boots for v in ca[n][0]);k['floor_min_blocks']=min(k['floor_min_blocks'],z);k['max_visible_lift'][side]=max(k['max_visible_lift'][side],z)
  for n in boots:
   for j,x in enumerate(ca[n][0]):
    key=(n,j)
    if abs(x.z)>.0008:hist.pop(key,None);continue
    a,p0=hist.setdefault(key,(i,x.copy()))
    if i-a>3:k['support_point_drift_max_blocks']=max(k['support_point_drift_max_blocks'],(x.xy-p0.xy).length)
  if i%3==0:
   closest=1.
   for n in shin:
    if closest==0:break
    for m in boots:
     closest=min(closest,near(n,m,ca))
     if closest==0:break
   k['shoe_shin_nearest_max_blocks']=max(k['shoe_shin_nearest_max_blocks'],closest)
 if i%2==0:
  for op in PROBES:
   if op.get('clips') and clip not in op['clips']:continue
   md=min(near(n,m,ca) for n in op['from'] for m in op['to'])
   optics.setdefault(op['label'],[]).append({'s':round(time,4),'clip':clip,'surface_gap_blocks':round(md,6)})
  for op in scalarpairs:
   if op.get('clips') and clip not in op['clips']:continue
   dist=(center(op['a'])-center(op['b'])).length;optics.setdefault(op['label'],[]).append({'s':round(time,4),'clip':clip,'surface_gap_blocks':round(dist,6),'metric':'centroid-to-centroid (not a surface gap)'})
  for spec in markpairs:
   if not set(spec['points']).issubset(markers) or (spec.get('clips') and clip not in spec['clips']):continue
   be=rig.evaluated_get(dg);aa,bb=[world_marker(be,pn) for pn in spec['points']]
   optics.setdefault(spec['label'],[]).append({'s':round(time,4),'clip':clip,'surface_gap_blocks':round((aa-bb).length,6)})
out={'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sample_hz':36,'per_phase':stats,'contact_work':optics,'scope':'Blender evaluated visual mesh, not physics simulation or native Minecraft.'}
target=pathlib.Path(c['out'])/'measured.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(out,indent=2));print('MEASURED',target)
