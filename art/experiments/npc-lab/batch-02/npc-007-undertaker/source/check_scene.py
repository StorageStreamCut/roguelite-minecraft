"""Numerical check of actual evaluated Blender geometry, not an engine playtest."""
import bpy,sys,json,math as m
from mathutils import Vector
import numpy as np
from pathlib import Path
w=Path(sys.argv[sys.argv.index('--')+1]);D=json.load(open(w/'rig.json'));sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
by=lambda prop,pre:[o for o in sc.objects if o.type=='MESH' and o.parent_bone==prop and o.name.startswith(pre)]
sole={g:by('shoe_'+g,'stitched full sole')[0] for g in ('r','l')}
def corners(o):return np.array([list(o.matrix_world@Vector(b)) for b in o.bound_box])
# Check real transformed cuboid mesh, not axis-aligned bounding boxes of rotated mesh.
def obb(o):
 c=np.array([list(o.matrix_world@i.co) for i in o.data.vertices]);return c
def sat(a,b):
 if np.any(np.max(a,axis=0)<np.min(b,axis=0)) or np.any(np.max(b,axis=0)<np.min(a,axis=0)):return False
 def axes(c):
  rel=c[1:]-c[0];rr=sorted((r for r in rel),key=lambda r:np.linalg.norm(r));basis=[]
  for r in rr:
   norm=np.linalg.norm(r);r=r/norm if norm else r
   if all(abs(np.dot(r,t))<.002 for t in basis):basis.append(r)
   if len(basis)==3:break
  return basis
 aa,bb=axes(a),axes(b)
 for ax in aa+bb+[np.cross(i,j) for i in aa for j in bb]:
  n=np.linalg.norm(ax)
  if n<.005:continue
  t=a@(ax/n);u=b@(ax/n)
  if min(t.max(),u.max())-max(t.min(),u.min())<.0019:return False
 return True
res={}
for cl,ss in D['actions'].items():
 act=bpy.data.actions[cl];rig.animation_data.action=act;L=D['lengths'][cl];n=round(48*L);interval={};slip=0;zmax=0;minz=999;bad={};ns=0
 for i in range(n+1):
  t=i*L/n;f=t*24+1;sc.frame_set(int(f),subframe=f-int(f));q=t/L
  phase=({'walk':q,'start_walk':q*q,'stop_walk':2*q-q*q}.get(cl,0));travel=-13.1*phase/16
  for g,delta in [('r',0),('l',.5)]:
   obj=sole[g];pts=obb(obj);z=float(np.min(pts[:,2]));minz=min(minz,z)
   p=phase+delta;idx=m.floor(p+1e-10);frac=p-idx
   if frac<.60-1e-4:
    xy=pts.mean(axis=0)[:2]+np.array([0,travel]);key=(g,idx)
    if key not in interval:interval[key]=xy
    slip=max(slip,float(np.linalg.norm(xy-interval[key])));zmax=max(zmax,abs(z));ns+=1
  if i%2:continue
  # Non-neighbour pairs for brush and relief. Functional grip/seams deliberately excluded.
  tools=by('reed_brush','flared split reeds');forbidden=by('head','weathered cheeks')+by('torso','long charcoal')+by('thigh_r','trouser')+by('thigh_l','trouser')+by('shin_l','gaiter shaft')+by('shin_r','gaiter shaft')
  forbidden+=by('thigh_r','split coat tail')+by('thigh_l','split coat tail')+by('belt','tablet pouch')+by('upper_l','sleeve')
  cols=[(a,b) for a in tools for b in forbidden]
  cols+= [(a,b) for g in ['r','l'] for a in by('lower_'+g,'glove') for b in by('head','weathered cheeks')+by('torso','long charcoal')]
  ca={}
  for a,b in cols:
   for ob in (a,b):
    if ob.name not in ca:ca[ob.name]=obb(ob)
   if sat(ca[a.name],ca[b.name]):
    key=a.parent_bone+' vs '+b.parent_bone;bad.setdefault(key,[]).append(round(t,3))
 res[cl]=dict(n_samples=n+1,stance_samples=ns,max_stance_drift_blocks=round(slip,6),max_stance_plane_error_blocks=round(zmax,6),min_sole_z_blocks=round(minz,6),nonadjacent_contacts={k:dict(first=min(v),last=max(v),checks=len(v)) for k,v in bad.items()})
print('CHECKS',json.dumps(res));(w/'checks.json').write_text(json.dumps(res,indent=2))
