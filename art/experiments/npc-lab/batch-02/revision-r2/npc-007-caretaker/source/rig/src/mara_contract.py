"""Generate physical support/contact and cloak bounds from the actual Mara geometry."""
from pathlib import Path
import argparse, json, math, hashlib
from rigio import sub
ap=argparse.ArgumentParser();ap.add_argument('shape',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--landmarks',type=Path,required=True);a=ap.parse_args()
s=json.loads(a.shape.read_text());n=s['N'];boxes={b['n']:b for b in s['B']};sel=json.loads(a.landmarks.read_text())
def rotated_point(b,local):
    r=[math.radians(x) for x in b['r']];cx,cy,cz=map(math.cos,r);sx,sy,sz=map(math.sin,r);x,y,z=local;x,y,z=x,cx*y-sx*z,sx*y+cx*z;x,y,z=cy*x+sy*z,y,-sy*x+cy*z;x,y,z=cz*x-sz*y,sz*x+cz*y,z
    return [round(q+v,6) for q,v in zip(b['c'],(x,y,z))]
def landmark(bname,at):
    b=boxes[bname];p=rotated_point(b,[q*l/2 for q,l in zip(at,b['s'])])
    return dict(bone=b['b'],mesh=bname,rest_D=p,offset_from_bone=sub(p,n[b['b']]['p']))
L={k:landmark(v['mesh'],v['at']) for k,v in sel['points'].items()}
bristles=[boxes[k] for k in sel.get('bristles',[])]
low=[]
for b in bristles:
    assert b['b']=='reed_brush'
    for x in (-1,1):
      for z in (-1,1):
        p=rotated_point(b,[x*b['s'][0]/2,-b['s'][1]/2,z*b['s'][2]/2]);low.append(dict(mesh=b['n'],bone=b['b'],rest_D=p,offset_from_bone=sub(p,n[b['b']]['p'])))
cape=[b for b in boxes.values() if any(q.lower() in b['n'].lower() for q in sel.get('cape_parts_substrings',[]))]
if cape:
 def bounds(bb):
    pts=[rotated_point(b,[x*b['s'][0]/2,y*b['s'][1]/2,z*b['s'][2]/2]) for b in bb for x in (-1,1) for y in (-1,1) for z in (-1,1)]
    return dict(min_d=[min(p[i] for p in pts) for i in range(3)],max_d=[max(p[i] for p in pts) for i in range(3)])
else:
 def bounds(bb):return None
data=dict(id='NPC-LAB-007-R2', rig='lastcitadel:npc/humanoid_v1', units_per_block=16, rest_axes='Y up, -Z forward, character right=-X', basis='local degrees applied Rx then Ry then Rz; worldG = parentG @ T(childPivot-parentPivot+poseOffset) @ Rlocal; rigid boxes inherit exactly one joint',Blender_mapping='D to Blender: (x,z,y)/16; rig object identity. Bone pose axes differ: use each edit bone matrix_local.',part_count=len(boxes), joints=n,landmarks=L,bristle_bottom_vertices=low,cape_bindings=[dict(name=b['n'],bone=b['b']) for b in cape],cape_rest_aabb=bounds(cape),local_lengths_D={f'{a}:{b}':round(math.dist(n[a]['p'],n[b]['p']),6) for a,b in [('thigh_r','shin_r'),('shin_r','shoe_r'),('upper_l','lower_l'),('lower_l','grip_l')]},knee_pole='front -Z under flex; knee hinge approximately X. Zero rest flex; authored FK avoids locked leg at load.',elbow_poles='back +Z plus side relative to shoulder-target; maintain wrist and hand parent chain while checking true brush auxiliary grasp and salute contact.',limits='Rigid FK controls deliberately unconstrained for editing; inspect actual sampled motion and use named support/contact landmarks, not a generic angle clamp.',source='source input SHA256 '+hashlib.sha256(a.shape.read_bytes()).hexdigest())
a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
