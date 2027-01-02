"""Generate physical landmarks from the actual Ada geometry; articulation is never assumed from a proxy."""
from pathlib import Path
import argparse, json, math, hashlib
from rigio import sub
ap=argparse.ArgumentParser();ap.add_argument('shape',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--landmarks',type=Path,required=True);a=ap.parse_args()
s=json.loads(a.shape.read_text());n=s['N'];boxes={b['n']:b for b in s['B']};sel=json.loads(a.landmarks.read_text())
def landmark(bname,at):
    b=boxes[bname];r=[math.radians(x) for x in b['r']];p=[v*l/2 for v,l in zip(at,b['s'])];cx,cy,cz=map(math.cos,r);sx,sy,sz=map(math.sin,r)
    x,y,z=p;x,y,z=x,cx*y-sx*z,sx*y+cx*z;x,y,z=cy*x+sy*z,y,-sy*x+cy*z;x,y,z=cz*x-sz*y,sz*x+cz*y,z
    p=[round(q+v,6) for q,v in zip(b['c'],(x,y,z))]
    return dict(bone=b['b'],mesh=bname,rest_D=p,offset_from_bone=sub(p,n[b['b']]['p']))
L={k:landmark(v['mesh'],v['at']) for k,v in sel['points'].items()}
mech=sel.get('mechanism',{})
if 'nozzle_rails' in sel:
    rs=[boxes[k] for k in sel['nozzle_rails']];assert all(k['b']=='smoker' for k in rs)
    assert all(k['r']==rs[0]['r'] and abs(k['s'][1]-rs[0]['s'][1])<1e-5 for k in rs)
    base=[sum(k['c'][i] for k in rs)/len(rs) for i in range(3)]; rx=math.radians(rs[0]['r'][0]);normal=[0,math.cos(rx),math.sin(rx)]
    pt=[round(x+normal[i]*rs[0]['s'][1]/2,7) for i,x in enumerate(base)]
    L['nozzle_hollow_axis']=dict(bone='smoker',meshes=sel['nozzle_rails'],rest_D=pt,offset_from_bone=sub(pt,n['smoker']['p']),normal_D=normal)

for k in ('bellows','thumb_actuator','pump_lever','thumb_r','pump_thumb'):
    if k in n:
        L[k+'_pivot']=dict(bone=k,rest_D=n[k]['p'],offset_from_bone=[0,0,0],parent=n[k]['parent'],offset_from_parent=sub(n[k]['p'],n[n[k]['parent']]['p']))
data=dict(id='NPC-LAB-006-R2', rig='lastcitadel:npc/humanoid_v1', units_per_block=16, rest_axes='Y up, -Z forward, character right=-X', basis='local degrees applied Rx then Ry then Rz; worldG = parentG @ T(childPivot-parentPivot+poseOffset) @ Rlocal; rigid boxes inherit exactly one joint',Blender_mapping='D to Blender: (x,z,y)/16; rig object identity. Bone pose axes differ: use each edit bone matrix_local.',part_count=len(boxes), joints=n,landmarks=L,local_lengths_D={f'{a}:{b}':round(math.dist(n[a]['p'],n[b]['p']),6) for a,b in [('thigh_r','shin_r'),('shin_r','shoe_r'),('upper_l','lower_l'),('lower_l','grip_l')]},knee_pole='front -Z under flex; knee hinge approximately X. Zero rest flex; authored FK avoids locked leg at load.',elbow_poles='back +Z plus side relative to shoulder-target; maintain wrist and hand parent chain while checking true comb/smoker.',mechanism=mech, limits='Rigid FK controls deliberately unconstrained for editing; inspect actual sampled motion and use named support/contact landmarks, not a generic angle clamp.',source='source input SHA256 '+hashlib.sha256(a.shape.read_bytes()).hexdigest())
a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
