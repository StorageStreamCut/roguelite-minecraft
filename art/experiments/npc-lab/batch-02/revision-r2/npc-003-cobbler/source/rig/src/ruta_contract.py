"""Generate measured landmark anchors from the real 003 geometry (no hand-authored proxy mesh)."""
import argparse,json,math,hashlib
from pathlib import Path
from rigio import sub
ap=argparse.ArgumentParser();ap.add_argument('shape',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();s=json.loads(a.shape.read_text());n=s['N'];boxes={b['n']:b for b in s['B']}
def landmark(name,bname,at):
    b=boxes[bname];r=[math.radians(x) for x in b['r']];p=[v*l/2 for v,l in zip(at,b['s'])];cx,cy,cz=map(math.cos,r);sx,sy,sz=map(math.sin,r)
    x,y,z=p;x,y,z=x,cx*y-sx*z,sx*y+cx*z;x,y,z=cy*x+sy*z,y,-sy*x+cy*z;x,y,z=cz*x-sz*y,sz*x+cz*y,z
    p=[round(q+v,6) for q,v in zip(b['c'],(x,y,z))]
    return name,dict(bone=b['b'],mesh=bname,rest_D=p,offset_from_bone=sub(p,n[b['b']]['p']))
L=[]
for sd in ('r','l'):
    for nm,mesh,at in [('heel_back','separate heel',(0,-1,1)),('heel_center','separate heel',(0,-1,0)),('toe_tip','fore sole',(0,-1,-1)),('fore_sole','fore sole',(0,-1,0))]:L.append(landmark(nm+'_'+sd,mesh+' '+sd,at))
for nm,mesh,at in [('bristle_contact','bristle block',(0,-1,0)),('bristle_leading_edge','bristle block',(0,-1,-1)),('heel_back_workpiece','low heel',(0,0,1)),('heel_underside_workpiece','low heel',(0,-1,0)),('fore_welt_workpiece','stitched forepart',(0,0,-1))]:L.append(landmark(nm,mesh,at))
data=dict(id='NPC-LAB-003-R2',rig='lastcitadel:npc/humanoid_v1',units_per_block=16,rest_axes='Y up, -Z forward, character right=-X',basis='local angles degrees applied Rx then Ry then Rz; worldG = parentG @ T(childPivot-parentPivot+poseOffset) @ Rlocal; rigid boxes inherit exactly one joint',Blender_mapping='D to Blender: (x,z,y)/16; rig object identity. Bone pose axes differ: use each edit bone matrix_local.',part_count=len(boxes),joints=n,landmarks=dict(L),local_lengths_D={f'{a}:{b}':round(math.dist(n[a]['p'],n[b]['p']),6) for a,b in [('thigh_r','shin_r'),('shin_r','shoe_r'),('upper_l','lower_l'),('lower_l','grip_l')]},knee_pole='front -Z under flex; knee hinge approximately X. Zero rest flex; authored FK avoids locked leg at load.',elbow_poles='back +Z plus side, relative to shoulder→target; inspect and polish reach check against real brush and workpiece.',limits='Rigid FK controls deliberately unconstrained for editing; inspect actual sampled motion and use named support/contact landmarks, not a generic angle clamp.',source='source input SHA256 '+hashlib.sha256(a.shape.read_bytes()).hexdigest())
a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
