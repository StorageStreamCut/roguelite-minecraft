"""Generate physical landmarks from the actual editable, recut Vesna source."""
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
if 'work_pipe' in sel:
    pipe=sel['work_pipe'];p=[boxes[k] for k in pipe['rails']];assert all(k['b']=='work_pipe' and all(v==0 for v in k['r']) for k in p)
    # Derive inner aperture center from the actual four unfilled rails, rather than a solid proxy.
    x=(min(b['c'][0]-b['s'][0]/2 for b in p)+max(b['c'][0]+b['s'][0]/2 for b in p))/2
    z=(min(b['c'][2]-b['s'][2]/2 for b in p)+max(b['c'][2]+b['s'][2]/2 for b in p))/2
    y=max(b['c'][1]+b['s'][1]/2 for b in p);pt=[round(k,6) for k in (x,y,z)]
    L['open_mouthpiece']=dict(bone='work_pipe',meshes=pipe['rails'],normal_D=[0,1,0],rest_D=pt,offset_from_bone=sub(pt,n['work_pipe']['p']),offset_from_grip_r=sub(pt,n['grip_r']['p']))
if 'lips' in sel:
    l=sel['lips'];b=boxes[l['mesh']];assert b['b']=='head'
    if 'north_uv_relative' in l:
        # UV relative coordinate from the actual painted patch, with U increasing +X and V increasing downward.
        u,v=l['north_uv_relative'];l['at']=[2*u-1,1-2*v,-1]
    L['lips']=landmark(l['mesh'],l['at']);L['lips']['source']=l.get('comment','actual painted north face')
data=dict(id='NPC-LAB-005-R2', rig='lastcitadel:npc/humanoid_v1', units_per_block=16, rest_axes='Y up, -Z forward, character right=-X', basis='local degrees applied Rx then Ry then Rz; worldG = parentG @ T(childPivot-parentPivot+poseOffset) @ Rlocal; rigid boxes inherit exactly one joint',Blender_mapping='D to Blender: (x,z,y)/16; rig object identity. Bone pose axes differ: use each edit bone matrix_local.',part_count=len(boxes), joints=n,landmarks=L,local_lengths_D={f'{a}:{b}':round(math.dist(n[a]['p'],n[b]['p']),6) for a,b in [('thigh_r','shin_r'),('shin_r','shoe_r'),('upper_l','lower_l'),('lower_l','grip_l')]},knee_pole='front -Z under flex; knee hinge approximately X. Zero rest flex; authored FK avoids locked leg at load.',elbow_poles='back +Z plus side relative to shoulder-target; maintain wrist and hand parent chain while checking true bottle/pipe endpoints.',limits='Rigid FK controls deliberately unconstrained for editing; inspect actual sampled motion and use named support/contact landmarks, not a generic angle clamp.',source='source input SHA256 '+hashlib.sha256(a.shape.read_bytes()).hexdigest())
a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
