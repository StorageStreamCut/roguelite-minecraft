"""NPC lab only; Blender -b model.blend -P export_minecraft_pose.py -- --motion ... --contract ... --out ...; 1 block per unit. Does not resave source."""
import argparse,bisect,hashlib,json,math,sys
from pathlib import Path
import bpy
from mathutils import Matrix
p=argparse.ArgumentParser();p.add_argument('--motion',type=Path,required=True);p.add_argument('--contract',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--fps',type=int,default=48);p.add_argument('--id',default='007');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def save(f,v):f.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
def rr(v):return round(float(v),8)+0.
D=lambda x:[-x[0]/16,x[1]/16,-x[2]/16];C=Matrix(((-1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));CI=C.inverted()
S=bpy.context.scene;r=next(o for o in S.objects if o.type=='ARMATURE');names=[b.name for b in r.data.bones];idx={k:i for i,k in enumerate(names)};motion=json.loads(a.motion.read_text());contract=json.loads(a.contract.read_text()); parts=[]; bases=[];obs=[];bs=[]
for ob in sorted((o for o in S.objects if o.type=='MESH' and o.get('bbmodel_cube') is not None),key=lambda ob:ob['bbmodel_cube']):
 assert len(ob.vertex_groups)==1 and len(ob.data.polygons)==6;bone=ob.vertex_groups[0].name;assert all(len(v.groups)==1 and abs(v.groups[0].weight-1.)<1e-6 for v in ob.data.vertices);uv=ob.data.uv_layers.active.data; mv=C@ob.matrix_world;quads=[]
 for poly in ob.data.polygons:
  assert poly.loop_total==4;quad=[]
  for l in reversed(list(poly.loop_indices)):
   v=mv@ob.data.vertices[ob.data.loops[l].vertex_index].co;u=uv[l].uv;quad.append(list(map(rr,v))+[rr(u.x),rr(1-u.y)])
  quads.append(quad)
 parts.append(dict(name=ob.name,bone=idx[bone],quads=quads));obs.append(ob);bases.append([mv@v.co for v in ob.data.vertices]);bs.append(idx[bone])
ims={im.name:im for ob in obs for slot in ob.material_slots for node in slot.material.node_tree.nodes if node.type=='TEX_IMAGE' and (im:=node.image)};assert len(ims)==1;im=next(iter(ims.values()));assert im.packed_file;tex=a.out/'atlas.png';tex.write_bytes(im.packed_file.data); s_hash=sha(bpy.data.filepath)
landmarks={n:dict(bone=idx[v['bone']],point=list(map(rr,D(v['rest_D']))),mesh=v.get('mesh')) for n,v in contract['landmarks'].items()};
for i,v in enumerate(contract.get('bristle_bottom_vertices',[])):landmarks['bristle_%02d'%i]=dict(bone=idx[v['bone']],point=list(map(rr,D(v['rest_D']))),mesh=v.get('mesh'))
ctx=bpy.context.evaluated_depsgraph_get();clips={};err=0.;tested=0;compared={}
for key,clip in motion['clips'].items():
 ac=next(x for x in bpy.data.actions if x.name.endswith(' | '+key));r.animation_data.action=ac
 for pb in r.pose.bones:pb.matrix_basis=Matrix.Identity(4)
 duration=clip['duration'];tr=clip['trajectory'];ts=[p['t'] for p in tr]; times=[min(i/a.fps,duration) for i in range(math.ceil(duration*a.fps)+1)];frames=[]
 for ix,t in enumerate(times):
  ff=1+t*(S.render.fps/S.render.fps_base);S.frame_set(math.floor(ff),subframe=ff%1);eg=r.evaluated_get(ctx);bm=[];mats=[]
  for n in names:
   R=eg.matrix_world;sm=C@R@eg.pose.bones[n].matrix@r.data.bones[n].matrix_local.inverted()@R.inverted()@CI;ml=[rr(sm[i][j]) for i in range(3) for j in range(4)];bm.append(ml);mats.append(Matrix(tuple(tuple(ml[i*4:i*4+4]) for i in range(3))+((0,0,0,1),)))
  j=max(0,min(len(ts)-2,bisect.bisect_right(ts,t)-1));z=(t-ts[j])/(ts[j+1]-ts[j]);P,Q=tr[j:j+2];g=[v+(w-v)*z for v,w in zip(P['p'],Q['p'])];yaw=P['yaw']+(Q['yaw']-P['yaw'])*z;frames.append(dict(t=rr(t),skin=bm,root=list(map(rr,D(g)))+[rr(yaw)]))
  if ix in {0,len(times)//4,len(times)//2,(3*len(times))//4,len(times)-1}:
   local=0.
   for ob,vs,b in zip(obs,bases,bs):
    eo=ob.evaluated_get(ctx);ew=C@eo.matrix_world;assert len(vs)==len(eo.data.vertices)
    for pp,v in zip(vs,eo.data.vertices):local=max(local,(mats[b]@pp-ew@v.co).length);tested+=1
   err=max(err,local);compared.setdefault(key,[]).append([rr(t),rr(local)])
 clips[key]=dict(fps=a.fps,duration=duration,loop=clip.get('loop',False),frames=frames)
assert err<.000005,(err,tested)
output=dict(schema='npc-lab.pose/1',npc=a.id,sourceBlendSHA256=s_hash,motionSHA256=sha(a.motion),coordinateSystem='right-handed MC x east y up z south; neutral character faces +Z; one block equals one unit; row major skin 3x4; world root separate; yaw positive +Z towards +X',atlas=dict(file='atlas.png',width=im.size[0],height=im.size[1],sha256=sha(tex)),bones=names,parts=parts,landmarks=landmarks,playlist=motion['playlist'],clips=clips);dest=a.out/'pose.json';save(dest,output);save(a.out/'export-audit.json',dict(schema='npc-lab.export-audit/1',inputBlendSHA256=s_hash,motionSHA256=sha(a.motion),contractSHA256=sha(a.contract),poseSHA256=sha(dest),atlasSHA256=sha(tex),blender=bpy.app.version_string,parts=len(parts),bones=len(names),clips=list(clips),bakeHz=a.fps,samples=sum(len(x['frames']) for x in clips.values()),testedVertices=tested,maxEvaluatedVertexErrorBlocks=err,paritySamples=compared,gameRendered=False));print('POSE_EXPORTED',s_hash,sha(dest),len(parts),tested,err)
