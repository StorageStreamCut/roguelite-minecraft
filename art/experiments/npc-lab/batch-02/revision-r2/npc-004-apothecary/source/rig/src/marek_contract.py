"""Generate measured landmarks from NPC-LAB-004 actual revised geometry in the D frame."""
from pathlib import Path
import argparse, json, math, hashlib
from rigio import sub
ap=argparse.ArgumentParser();ap.add_argument('shape',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--landmarks',type=Path,required=True,help='Authored real cube names plus normalized face/corner; optical center from four aperture bars');a=ap.parse_args()
s=json.loads(a.shape.read_text());n=s['N'];boxes={b['n']:b for b in s['B']}; selectors=json.loads(a.landmarks.read_text())
def landmark(bname,at):
    b=boxes[bname];r=[math.radians(x) for x in b['r']];p=[v*l/2 for v,l in zip(at,b['s'])];cx,cy,cz=map(math.cos,r);sx,sy,sz=map(math.sin,r)
    x,y,z=p;x,y,z=x,cx*y-sx*z,sx*y+cx*z;x,y,z=cy*x+sy*z,y,-sy*x+cy*z;x,y,z=cz*x-sz*y,sz*x+cz*y,z
    p=[round(q+v,6) for q,v in zip(b['c'],(x,y,z))]
    return dict(bone=b['b'],mesh=bname,rest_D=p,offset_from_bone=sub(p,n[b['b']]['p']))
L={k:landmark(v['mesh'],v['at']) for k,v in selectors['points'].items()}
if 'loupe' in selectors:
    ap=selectors['loupe']; panel=[boxes[k] for k in ap['bars']];assert all(b['b']=='head' for b in panel)
    # Derive center from the actual inner edge of all four rectangular frame bars.
    # Top and bottom bars' inner y, paired side bars' inner x, centre lens plane in z.
    top,bottom,left,right=panel; assert top['c'][1]>bottom['c'][1] and right['c'][0]>left['c'][0]
    cx=(left['c'][0]+left['s'][0]/2+right['c'][0]-right['s'][0]/2)/2
    cy=(top['c'][1]-top['s'][1]/2+bottom['c'][1]+bottom['s'][1]/2)/2
    z=sum(v['c'][2] for v in panel)/4
    pt=[round(x,6) for x in (cx,cy,z)];L['optical_aperture']={'bone':'head','normal_D':[0,0,-1],'aperture_bars':ap['bars'],'rest_D':pt,'offset_from_bone':sub(pt,n['head']['p'])}
    # Approximate pupil lies on the painted face rather than brass; exact painting has no extra socket.
    face=boxes[ap['face']];point=[cx,cy,round(face['c'][2]-face['s'][2]/2,6)]
    L['painted_pupil_reference']={'bone':'head','mesh':ap['face'],'rest_D':point,'offset_from_bone':sub(point,n['head']['p']),'type':'approximate front surface; inspect final painted eye'}
data=dict(id='NPC-LAB-004-R2',rig='lastcitadel:npc/humanoid_v1',units_per_block=16,rest_axes='Y up, -Z forward, character right=-X',basis='local angles degrees applied Rx then Ry then Rz; worldG = parentG @ T(childPivot-parentPivot+poseOffset) @ Rlocal; rigid boxes inherit exactly one joint',Blender_mapping='D to Blender: (x,z,y)/16; rig object identity. Bone pose axes differ: use each edit bone matrix_local.',part_count=len(boxes),joints=n,landmarks=L,local_lengths_D={f'{a}:{b}':round(math.dist(n[a]['p'],n[b]['p']),6) for a,b in [('thigh_r','shin_r'),('shin_r','shoe_r'),('upper_l','lower_l'),('lower_l','grip_l')]},knee_pole='front -Z under flex; knee hinge approximately X. Zero rest flex; authored FK avoids locked leg at load.',elbow_poles='back +Z plus side, relative to shoulder→target; inspect and cap contact checked on actual hand geometry.',limits='Rigid FK controls deliberately unconstrained for editing; inspect actual sampled motion and use named support/contact landmarks, not a generic angle clamp.',source='source input SHA256 '+hashlib.sha256(a.shape.read_bytes()).hexdigest())
a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
