"""Non-destructive proof renderer for a completed Blender review Action. QA_CONFIG is a JSON file.
Actual source rig is reopened in Blender. Native 24 Hz poses are rendered at 24 Hz; optional supersampling uses a private Action copy and a matrix equivalence check. No optical flow.
"""
import os,pathlib,math,json,sys,bpy,statistics
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import common_stage as st
C=json.loads(pathlib.Path(os.environ['QA_CONFIG']).read_text()); out=pathlib.Path(C['out']).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(pathlib.Path(C['blend']).resolve()));s=bpy.context.scene
rig,mesh,cam=st.setup(s,True);act=bpy.data.actions.get(C['action'])
if not act:raise RuntimeError('Missing review action '+C['action'])
ad=rig.animation_data_create();ad.use_nla=False;ad.action=act;md=json.loads(pathlib.Path(C['motion']).read_text());fps=float(s.render.fps)/s.render.fps_base
f0=int(round(act.frame_range.x));fend=int(round(act.frame_range.y));raw=[]
t=0
for e in md['playlist']:
 duration=e.get('duration',md['clips'][e['clip']]['duration'])
 for i in range(e.get('repeat',1)):
  raw.append({'clip':e['clip'],'start':round(t,7),'end':round(t+duration,7)});t+=duration
if abs((fend-f0)/fps-t)>.12:raise RuntimeError(f'Clip/scene duration diverge: {f0, fend, fps, t}')
def setat(f):
 f=float(f);i=math.floor(f);s.frame_set(i,subframe=f-i)
def probe_pose(fr):
 setat(fr);a=rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); return {n: (a.matrix_world@a.pose.bones[n].matrix).copy() for n in ('root','head','torso','shoe_l','shoe_r','grip_l','grip_r') if n in a.pose.bones}
def rootpt(fr):
 m=probe_pose(fr)['root'];q=m.translation;return q.x,q.y,q.z
markers=[]
for x in raw:
 f=f0+fps*(x['start']+x['end'])/2;markers.append((f,probe_pose(f)))
# Use actual keyed review action rather than changing baked world path or NLA settings.
review=act.copy();ad.action=review;U=int(C.get('upsample',1));assert U in (1,2,4)
def up(x):return f0+(x-f0)*U
for fc in review.fcurves:
 for k in fc.keyframe_points:
  co,hl,hr=k.co.copy(),k.handle_left.copy(),k.handle_right.copy();k.co=(up(co.x),co.y);k.handle_left=(up(hl.x),hl.y);k.handle_right=(up(hr.x),hr.y)
 fc.update()
err=0
for f,old in markers:
 new=probe_pose(up(f))
 for n in old:err=max(err,max(abs(old[n][i][j]-new[n][i][j]) for i in range(4) for j in range(4)))
if err>.00025:raise RuntimeError('Action retiming diverges '+str(err))
rate=int(fps*U);s.render.fps=rate
def tf(t):return up(f0+fps*t)
def origin(t): return Vector(rootpt(tf(t)))
walk=[x for x in raw if x['clip']=='walk']; turn=next(x for x in raw if 'turn' in x['clip']);stop=next((x for x in raw if x['clip'] in ('stop','walk_to_rest','stop_walk')),None)
# Main shot is world-locked, including the whole travel and turn, then cuts to a new static position for work.
a=next((x for x in raw if x['start']>=turn['end']-.001 and x['clip'] not in ('idle','walk')),None)
cut=a['start'] if a else t
footseq=[walk[len(walk)//2],stop,turn];footseq=[x for x in footseq if x]
def make_shot(start,end,ang,h,z,label,focal):
 p0=origin(start);p1=origin(end);mid=(p0+p1)*.5
 return dict(start=start,end=end,angle=ang,height=h,z=z,center=[mid.x,mid.y,z],label=label,purpose=focal)
main=make_shot(0,cut,C.get('walk_angle',48),2.50,1.08,'walk','body')
# determine actual actor heading after turn from the evaluated local torso orientation relative to its bind.
def facing(time):
 setat(tf(time));pb=rig.pose.bones['root'];orient=rig.matrix_world.to_3x3()@pb.matrix.to_3x3()@pb.bone.matrix_local.to_3x3().inverted();d=orient@Vector((0,-1,0));return math.degrees(math.atan2(d.x,-d.y))
end_yaw=facing(min(t-.01,cut+.02))
work=make_shot(cut,t,end_yaw+C.get('work_angle',24),2.50,1.07,'work','body')
shots=[main]+([work] if t>cut+.01 else [])+[make_shot(x['start'],x['end'],62 if x['clip']=='walk' else 48,.91,.35,x['clip'],'feet') for x in footseq]
if C.get('one_continuous_body',True):
 shots=[make_shot(0,t,C.get('walk_angle',38),2.50,1.07,'full','body')]+[x for x in shots if x['purpose']=='feet']
# Optional genuine, stationary, workpiece-side cameras. Location is computed once from frozen checkpoints.
# Per-character adapter lists articulated mesh/bone anchors, clip names, relative angle, span and tilt.
for detail in C.get('detail_shots',[]):
 x=next(v for v in raw if v['clip']==detail['clip']);tm=x['start']+detail.get('center_at',.5)*(x['end']-x['start']);setat(tf(tm));dg=bpy.context.evaluated_depsgraph_get();b=rig.evaluated_get(dg)
 def anchor(item):
  n,w=item
  if n.startswith('@'):return (b.matrix_world@b.pose.bones[n[1:]].matrix).translation*float(w)
  o=bpy.data.objects[n].evaluated_get(dg);return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())*(float(w)/8)
 wts=detail['anchors'];ctr=sum((anchor(item) for item in wts),Vector())/sum(float(v[1]) for v in wts)
 sp=detail.get('trim',[0,1]);aa=x['start']+sp[0]*(x['end']-x['start']);bb=x['start']+sp[1]*(x['end']-x['start'])
 yawref=end_yaw;el=detail.get('tilt',.2)
 if detail.get('relative_head'):
  bt=b.pose.bones['head'];ori=b.matrix_world.to_3x3()@bt.matrix.to_3x3()@bt.bone.matrix_local.to_3x3().inverted();ey=(ori@Vector((0,-1,0))).normalized();yawref=math.degrees(math.atan2(ey.x,-ey.y));el+=ey.z/max(.01,ey.xy.length)
 world_angle=yawref+detail['angle']
 if detail.get('local_view_D'):
  bt=b.pose.bones[detail['track_bone']];axis=b.matrix_world.to_3x3()@bt.matrix.to_3x3()@bt.bone.matrix_local.to_3x3().inverted();dx,dy,dz=detail['local_view_D'];vec=(axis@Vector((dx,dz,dy))).normalized();world_angle=math.degrees(math.atan2(vec.x,-vec.y));el=vec.z/max(.01,vec.xy.length)
 shots.append(dict(start=aa,end=bb,angle=world_angle,height=detail['height'],z=float(ctr.z),center=list(ctr),tilt=el,nearcam=detail.get('nearcam',1.),label=detail.get('display_clip',x['clip']),purpose='workdetail',track_bone=detail.get('track_bone'),tracking_ref=tf(tm)))
# Leave the primary motion timeline complete. Close-up repetitions can be shortened (seconds in local shot clock).
for shot in shots:
 if shot['purpose']=='feet':
  trim=C.get('feet_trim',{}).get(shot['label'])
  if trim:
   start=shot['start'];shot['start']=max(start,start+trim[0]);shot['end']=min(shot['end'],start+trim[1]);assert shot['end']>shot['start']
# Draw-copy batching does not modify the source. It is applied only once all camera targets were measured from named geometry.
if C.get('batch_draw',False) and not C.get('preview',False):
 import batch_draw
 mesh=batch_draw.run(s,rig,mesh,[tf(0),tf(t*.19),tf(t*.45),tf(t*.76),tf(t-.04)])
def camera(shot):
 if cam.constraints.get('QA follow fixture'):cam.constraints.remove(cam.constraints['QA follow fixture']);bpy.context.view_layer.update()
 if shot.get('track_bone'):setat(shot['tracking_ref'])
 st.camera(s,cam,shot['angle'],shot['center'],shot['height'],tuple(C.get('resolution',[960,540])),shot.get('tilt',.10 if shot['purpose']=='feet' else .075))
 if 'nearcam' in shot:
  ctr=Vector(shot['center']);cam.location=ctr+(cam.location-ctr)*shot['nearcam']
 if shot.get('track_bone'):
  n=shot['track_bone'];bpy.context.view_layer.update();raw_m=cam.matrix_world.copy()
  target_m=rig.matrix_world@rig.pose.bones[n].matrix;ct=cam.constraints.new('CHILD_OF');ct.name='QA follow fixture';ct.target=rig;ct.subtarget=n;ct.inverse_matrix=target_m.inverted();bpy.context.view_layer.update()
  # Verify the actual rendered camera, not just author a target in JSON.
  for tcheck in [shot['tracking_ref'],tf(shot['start']),tf((shot['start']+shot['end'])*.5),tf(shot['end'])]:
   setat(tcheck);dg=bpy.context.evaluated_depsgraph_get();b=rig.evaluated_get(dg);actualcam=cam.evaluated_get(dg).matrix_world
   expected_cam=b.matrix_world@b.pose.bones[n].matrix@target_m.inverted()@raw_m
   err=max(abs(actualcam[i][j]-expected_cam[i][j]) for i in range(4) for j in range(4));assert err<.000015,(n,err)

def fre(frames):return [float(x) for x in frames]
# quick target proof: body stays entirely inside safe title/crop area, feet are allowed to crop upper body.
rec=[]; preview=bool(C.get('preview',False))
for si,shot in enumerate(shots):
 camera(shot);sf=int(round(tf(shot['start'])));ef=min(int(round(tf(shot['end'])))-1,int(round(up(fend))))
 exts=[1e6,-1e6,1e6,-1e6]
 if shot['purpose']=='body':
  for fr in list(range(sf,ef+1,12))+[ef]:
   setat(fr);bb=st.bounds(mesh);p=[world_to_camera_view(s,cam,Vector((x,y,z))) for x in (bb[0][0],bb[1][0]) for y in (bb[0][1],bb[1][1]) for z in (bb[0][2],bb[1][2])]
   exts=[min(exts[0],*(v.x for v in p)),max(exts[1],*(v.x for v in p)),min(exts[2],*(v.y for v in p)),max(exts[3],*(v.y for v in p))]
  if exts[0]<.006 or exts[1]>.994 or exts[2]<.006 or exts[3]>.994:raise RuntimeError(f'Body shot not in fixed frame: {si} {exts}, adjust angle/target, not actor scale')
 path=out/f'shot-{si+1:02d}.mp4';shot.update({'source_frames':[sf,ef],'frames':ef-sf+1,'file':path.name,'conservative_bbox_ndc':exts if shot['purpose']=='body' else None});rec.append(shot)
 if C.get('only_shots') and si+1 not in C['only_shots']:continue
 if preview:
  times=[sf,.35*sf+.65*ef,ef] if shot['purpose'] in ('feet','workdetail') else [int(round(tf((x['start']+x['end'])/2))) for x in raw if shot['start']-.001<=(x['start']+x['end'])/2<shot['end']+.001]
  for j,fr in enumerate(times):
   setat(fr);s.render.image_settings.file_format='JPEG';st.draw(s,out/f'still-{si+1:02d}-{j+1:02d}.jpg')
 else:
  s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH';s.render.ffmpeg.ffmpeg_preset='REALTIME';s.render.filepath=str(path)
  s.frame_start=sf;s.frame_end=ef;s.frame_step=1;setat(sf);bpy.ops.render.render(animation=True)
(out/'timeline.json').write_text(json.dumps({'labels':C.get('labels',{}),'actual_source':pathlib.Path(C['blend']).name,'native_action_fps':fps,'source_render_hz':rate,'res':C.get('resolution',[960,540]),'phase_matrix_max_error':err,'action':act.name,'author_timeline':raw,'shots':rec,'motion_scope':'Blender review of actual re-opened rig, no Minecraft runtime'},indent=2))
