"""Independently evaluate character-local sight pitch and look/gesture before, during and after both frozen working actions."""
import bpy,sys,os,json,math,hashlib
from pathlib import Path
from mathutils import Vector
C=json.load(open(os.environ['QA_CONFIG']));src=Path(C['blend']);md=json.load(open(C['motion']));bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE');a=bpy.data.actions[C['action']];rig.animation_data.use_nla=False;rig.animation_data.action=a;f0=a.frame_range.x;rate=24;seq=[];tick=0
for v in md['playlist']:
 duration=v.get('duration',md['clips'][v['clip']]['duration'])
 for i in range(v.get('repeat',1)):seq.append((v['clip'],tick,tick+duration));tick+=duration
rows={};wire=C['sight_evidence']['wire_tip'];moving=bpy.data.objects[wire]
for cl,st,en in seq:
 if cl not in ('sight_flue','test_brush'):continue
 frames=[]
 for k in range(math.floor((en-st)*rate)+1):
  lt=min((en-st),k/rate);f=f0+(st+lt)*rate;u=math.floor(f);s.frame_set(u,subframe=f-u);dg=bpy.context.evaluated_depsgraph_get();b=rig.evaluated_get(dg);h=b.pose.bones['head'];ori=b.matrix_world.to_3x3()@h.matrix.to_3x3()@h.bone.matrix_local.to_3x3().inverted();vec=(ori@Vector((0,-1,0))).normalized()
  o=moving.evaluated_get(dg);mesh_center=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8;parent=b.matrix_world@b.pose.bones['flue_brush'].matrix;rel=parent.inverted()@mesh_center
  frames.append(dict(local_s=round(lt,4),look_pitch_degrees=round(math.degrees(math.asin(max(-1,min(1,vec.z)))),3),wire_tip_center_in_tool_frame=[round(z,7) for z in rel]))
 v0=Vector(frames[0]['wire_tip_center_in_tool_frame']);delta=[(Vector(z['wire_tip_center_in_tool_frame'])-v0).length for z in frames]
 rows[cl]={'tip_identity':wire,'max_relative_wire_deflection_blocks':max(delta),'end_relative_wire_deflection_blocks':delta[-1],'samples_24fps':len(frames),'min':min(x['look_pitch_degrees'] for x in frames),'max':max(x['look_pitch_degrees'] for x in frames),'sampled_pitch':frames[::8]+[frames[-1]]}
p=Path(C['out']);p.mkdir(exist_ok=True,parents=True);(p/'sight-witness.json').write_text(json.dumps({'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'units':'Rendered-scene world degrees positive/up; not an eye tracker; compare with real head/eyeline and visor gap in frames','work':rows},indent=2)+'\n')
