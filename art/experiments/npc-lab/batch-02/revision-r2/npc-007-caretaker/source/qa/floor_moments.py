"""Stationary oblique contact witness: actual downstroke, traverse, edge-off and deliberate recovery. No added support or fitted floor."""
import math,json,os,pathlib,bpy,sys
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import common_stage as st
C=json.load(open(os.environ['QA_CONFIG']));p=pathlib.Path(C['out']);p.mkdir(exist_ok=True,parents=True);j=json.load(open(p/'actual-sweep.json'));src=pathlib.Path(C['blend']);bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
rig,mesh,cam=st.setup(s);a=bpy.data.actions[C['action']];rig.animation_data.use_nla=False;rig.animation_data.action=a;f0=a.frame_range.x;md=json.load(open(C['motion']));sec=0
for x in md['playlist']:
 duration=x.get('duration',md['clips'][x['clip']]['duration'])
 if x['clip']==C['sweep_quality']['clip']:break
 sec+=duration*x.get('repeat',1)
sel=sorted([z for z in j['loading_segments'] if z['sample_count']>4 and z['tip_xy_span_blocks']>.055],key=lambda z:z['local_range'][0]);assert sel,'No demonstrable floor sweep'
def pose(t):
 f=f0+(sec+t)*24;u=math.floor(f);s.frame_set(u,subframe=f-u)
def tip():
 vs=[bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get()) for n in C['sweep_quality']['bristles']];v=[o.matrix_world@Vector(b) for o in vs for b in o.bound_box];low=min(z.z for z in v);a=[x for x in v if x.z<low+.018];return sum(a,Vector())/len(a)
seq=[]
for v in sel[:3]:
 l,r=v['local_range'];seq.extend([l,(l+r)*.5,r])
 if r+.13<=duration:seq.append(r+.13)
pts=[]
for t in seq:pose(t);pts.append(tip())
center=sum(pts,Vector())/len(pts);center.z=.20;pose(seq[0]);rb=rig.pose.bones['root'];ori=rig.matrix_world.to_3x3()@rb.matrix.to_3x3()@rb.bone.matrix_local.to_3x3().inverted();vec=(ori@Vector((0,-1,0))).normalized();az=math.degrees(math.atan2(vec.x,-vec.y))
for i,t in enumerate(seq):
 pose(t);st.camera(s,cam,az+78,center,.68,(450,312),.13);cam.location=center+(cam.location-center)*.65;st.draw(s,p/f'floor-{i:02}.jpg')
(p/'moments.json').write_text(json.dumps({'local_times_s':seq,'absolute_times_s':[sec+t for t in seq],'camera_target_world':list(center),'fixed_height_field_blocks':.68},indent=2))
