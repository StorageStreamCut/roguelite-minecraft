"""Choose possible real camera sides from occlusion of the actual moving wire and contacting glove. Does not move meshes."""
import os,json,bpy,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent)); import common_stage as st
C=json.load(open(os.environ['QA_CONFIG']));out=Path(C['out']);out.mkdir(parents=True,exist_ok=True);bpy.ops.wm.open_mainfile(filepath=C['blend']);s=bpy.context.scene
rig,mesh,cam=st.setup(s);a=bpy.data.actions[C['action']];rig.animation_data.use_nla=False;rig.animation_data.action=a;md=json.load(open(C['motion']));start=0
for v in md['playlist']:
 duration=v.get('duration',md['clips'][v['clip']]['duration'])
 if v['clip']=='test_brush':break
 start+=duration*v.get('repeat',1)
tip=C['sight_evidence']['wire_tip'];curve=md['clips']['test_brush']['frames'];peak=max(curve,key=lambda z:abs(z['r'].get('spring_test',[0,0,0])[2]))['t']
def ctr(n):
 o=bpy.data.objects[n].evaluated_get(dg);return sum((o.matrix_world@Vector(b) for b in o.bound_box),Vector())/8
t=peak;f=a.frame_range.x+(start+t)*24;u=math.floor(f);s.frame_set(u,subframe=f-u);dg=bpy.context.evaluated_depsgraph_get();b=rig.evaluated_get(dg);pb=b.pose.bones['flue_brush'];axis=b.matrix_world.to_3x3()@pb.matrix.to_3x3()@pb.bone.matrix_local.to_3x3().inverted()
verts=[];polys=[];names=[]
for o0 in mesh:
 o=o0.evaluated_get(dg);k=len(verts);verts.extend([o.matrix_world@v.co for v in o.data.vertices]);polys.extend([[k+j for j in p.vertices] for p in o.data.polygons]);names.extend([o.name]*len(o.data.polygons))
tree=BVHTree.FromPolygons(verts,polys);o=bpy.data.objects[tip].evaluated_get(dg);vs=[o.matrix_world@Vector(b) for b in o.bound_box];tc=ctr(tip);samples=[sum((vs[j],vs[k]),Vector())/2 for j,k in [(0,1),(0,3),(1,5),(2,6),(3,7),(4,7),(5,6),(6,7)]]+[tc]+vs
beam=next(n for n in C['sight_evidence']['brush'] if n in [o.name for o in mesh] and n.startswith('spring tine 1.0'))
obb=bpy.data.objects[beam].evaluated_get(dg);bp=[obb.matrix_world@Vector(b) for b in obb.bound_box];bc=ctr(beam);beam_samples=[bc]+[.65*x+.35*bc for x in bp]
collar=next(n for n in C['sight_evidence']['brush'] if 'tightening screw collar' in n);target=.58*tc+.42*ctr(collar)
results=[]
for lat in [-64,-42,-23,0,23,42,64]:
 for lon in range(0,360,15):
  la,lo=map(math.radians,(lat,lon));dx,dy,dz=(math.cos(la)*math.cos(lo),math.sin(la),math.cos(la)*math.sin(lo));v=(axis@Vector((dx,dz,dy))).normalized()
  if v.z<-.30:continue
  # Camera actual at 1.0 b from subject: disallow a ray crossing the support slate.
  if target.z+v.z<.07:continue
  hitnames=[]
  for p0 in samples:
   pt=.86*p0+.14*tc;hits=tree.ray_cast(pt+1.00*v,-v,1.10);hitnames.append(names[hits[2]] if hits[2] is not None else '')
  n=hitnames.count(tip); bh=0
  for pt in beam_samples:
   hh=tree.ray_cast(pt+1.00*v,-v,1.10);bh+=int(hh[2] is not None and names[hh[2]]==beam)
  visible_obj=0
  for nn in (collar,'brush spine','spring tine 1.0','fingerless gauntlet l','gripping fingers l','oiled handle'):
   h=tree.ray_cast(ctr(nn)+1.00*v,-v,1.10);visible_obj+=int(h[2] is not None and names[h[2]]==nn)
  results.append(dict(lon=lon,lat=lat,dirs=[dx,dy,dz],visible_tip=n,visible_tine=bh,samples=len(samples),visible_neighbors=visible_obj,v=list(v)))
results.sort(key=lambda r:(min(r['visible_tip'],10)+min(r['visible_tine'],6)+2*r['visible_neighbors'],r['visible_tip']),reverse=True)
selected=[]
for r in results:
 if all(Vector(r['dirs']).angle(Vector(b['dirs']))>math.radians(26) for b in selected):selected.append(r)
 if len(selected)>=6:break
for i,r in enumerate(selected):
 v=Vector(r['v']);ang=math.degrees(math.atan2(v.x,-v.y));st.camera(s,cam,ang,target,.55,(381,254),v.z/max(.01,v.xy.length));cam.location=target+v*1.00;st.draw(s,out/f'best-{i}.jpg')
(out/'accessible-angles.json').write_text(json.dumps({'peak_local':peak,'source':C['blend'],'top_six':selected,'all':results},indent=2))
