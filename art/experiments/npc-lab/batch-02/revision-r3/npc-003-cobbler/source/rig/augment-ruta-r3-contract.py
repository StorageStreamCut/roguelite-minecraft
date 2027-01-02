"""Augment exact Ruta contract with real mesh and paired-pivot telemetry only. No rig/animation change."""
import argparse,hashlib,itertools,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('shape',type=Path);p.add_argument('contract',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
H=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
S=json.loads(a.shape.read_bytes()); c=json.loads(a.contract.read_bytes());N=S['N'];B={b['n']:b for b in S['B']}
assert N==c['joints']; original=dict(c['landmarks']); assert len(original)==13
def mark(name,mesh,at):
 b=B[mesh];x,y,z=[v*l/2 for v,l in zip(at,b['s'])];cx,cy,cz=[math.cos(math.radians(v)) for v in b['r']];sx,sy,sz=[math.sin(math.radians(v)) for v in b['r']]
 x,y,z=x,cx*y-sx*z,sx*y+cx*z;x,y,z=cy*x+sy*z,y,-sy*x+cy*z;x,y,z=cz*x-sz*y,sz*x+cz*y,z
 pt=[round(v+w,6) for v,w in zip(b['c'],(x,y,z))]; assert name not in c['landmarks']
 c['landmarks'][name]=dict(bone=b['b'],mesh=mesh,rest_D=pt,offset_from_bone=[round(v-w,6) for v,w in zip(pt,N[b['b']]['p'])])
def pivot(name,bone,other):
 pt=N[other]['p']; assert name not in c['landmarks'];c['landmarks'][name]=dict(bone=bone,rest_D=pt,offset_from_bone=[round(v-w,6) for v,w in zip(pt,N[bone]['p'])],kind='joint_pivot')
for sd in ('r','l'):
 for mesh,label in [('fore sole','fore_sole_bottom'),('separate heel','heel_bottom')]:
  for i,(x,z) in enumerate(itertools.product((-1,1),repeat=2)):mark(f'{label}_{sd}_{i}',f'{mesh} {sd}',(x,-1,z))
 mark(f'welt_midsole_{sd}',f'welt {sd}',(0,-1,0))
 mark(f'palm_center_{sd}',f'palm {sd}',(0,0,0));mark(f'thumb_center_{sd}',f'thumb {sd}',(0,0,0))
 for label,par,child in [('elbow','upper','lower'),('knee','thigh','shin'),('ankle','shin','shoe'),('wrist','lower','grip')]:
  pivot(f'{label}_{sd}_parent',f'{par}_{sd}',f'{child}_{sd}');pivot(f'{label}_{sd}_child',f'{child}_{sd}',f'{child}_{sd}')
for label,mesh,at in [('brush_handle_center','brush handle',(0,0,0)),('brush_handle_back','brush handle',(0,0,1)),('brush_handle_low','brush handle',(0,-1,0)),('brush_ferrule_center','brush ferrule',(0,0,0)),('workpiece_last_center','visible wooden last',(0,0,0)),('workpiece_last_top','visible wooden last',(0,1,0)),('workpiece_quarters_center','quarters',(0,0,0)),('workpiece_welt_mid','workpiece / welt',(0,-1,0))]:mark(label,mesh,at)
for label,mesh in [('dauber_bristle','bristle block'),('workpiece_heel','low heel')]:
 for i,xyz in enumerate(itertools.product((-1,1),repeat=3)):mark(f'{label}_corner_{i}',mesh,xyz)
assert all(c['landmarks'][k]==v for k,v in original.items())
c['id']='NPC-LAB-003-R3-DIAGNOSTIC';c['telemetry_augmented']=dict(baseContractSHA256=H(a.contract),shapeUVSHA256=H(a.shape),originalLandmarks=13,totalLandmarks=len(c['landmarks']),scope='observability only; sole corners and actual welt underside (welt is above the floor), contact points are on the named props, paired pivot witnesses are kinematic not mesh')
assert not a.out.exists();a.out.write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('CONTRACT',H(a.out),len(c['landmarks']))
