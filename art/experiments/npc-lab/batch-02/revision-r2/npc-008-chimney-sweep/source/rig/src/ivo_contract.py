"""Physical attachment/support/Sight-Flue contact contract from authored Ivo cuboids."""
from pathlib import Path
import argparse,json,math,hashlib
from rigio import sub
ap=argparse.ArgumentParser();ap.add_argument('shape',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--landmarks',type=Path,required=True);a=ap.parse_args()
s=json.loads(a.shape.read_text());n=s['N'];boxes={b['n']:b for b in s['B']};sel=json.loads(a.landmarks.read_text())
def rotated_point(b,local):
    rx,ry,rz=[math.radians(x) for x in b['r']];cx,cy,cz=map(math.cos,(rx,ry,rz));sx,sy,sz=map(math.sin,(rx,ry,rz));x,y,z=local;x,y,z=x,cx*y-sx*z,sx*y+cx*z;x,y,z=cy*x+sy*z,y,-sy*x+cy*z;x,y,z=cz*x-sz*y,sz*x+cz*y,z
    return [round(q+v,6) for q,v in zip(b['c'],(x,y,z))]
def landmark(bname,at):
    b=boxes[bname];p=rotated_point(b,[q*l/2 for q,l in zip(at,b['s'])]);return dict(bone=b['b'],mesh=bname,at=at,rest_D=p,offset_from_bone=sub(p,n[b['b']]['p']))
def bound(bb):
    pts=[rotated_point(b,[x*b['s'][0]/2,y*b['s'][1]/2,z*b['s'][2]/2]) for b in bb for x in (-1,1) for y in (-1,1) for z in (-1,1)]
    return dict(min_d=[min(p[i] for p in pts) for i in range(3)],max_d=[max(p[i] for p in pts) for i in range(3)])
def meshlist(nodes):return [b for b in s['B'] if b['b'] in nodes]
L={k:landmark(v['mesh'],v['at']) for k,v in sel['points'].items()}
brush=meshlist(sel['brush_nodes']);rod=meshlist(sel['rod_nodes']);hands={side:[dict(name=name,bone=boxes[name]['b']) for name in sel['hands'][side]] for side in ('r','l')}
assert brush and rod and all(hands.values());assert all(b['bone']==f'grip_{side}' for side in ('r','l') for b in hands[side]);assert n['flue_brush']['parent']=='grip_r' and n['rodcase']['parent']=='back'
brush_contacts=[landmark(b['n'],at) for b in brush if any(q.lower() in b['n'].lower() for q in sel['inspection_mesh_substrings']) for at in ([0,-1,0],[0,1,0])];assert brush_contacts
c=dict(id='NPC-LAB-008-R2',rig='lastcitadel:npc/humanoid_v1',units_per_block=16,rest_axes='Y up, -Z forward, character right=-X',basis='local degrees applied Rx then Ry then Rz; worldG = parentG @ T(childPivot-parentPivot+poseOffset) @ Rlocal; rigid boxes inherit exactly one joint',Blender_mapping='D to Blender: (x,z,y)/16; rig object identity. Bone pose axes differ: use each edit bone matrix_local.',part_count=len(boxes),joints=n,landmarks=L,brush_contact_candidates=brush_contacts,brush_bindings=[dict(name=b['n'],bone=b['b']) for b in brush],brush_rest_aabb=bound(brush),rod_bindings=[dict(name=b['n'],bone=b['b']) for b in rod],rod_rest_aabb=bound(rod),hands=hands,**{k:[dict(name=name,bone=boxes[name]['b']) for name in sel.get(k,[])] for k in ('head_clearance_parts','arm_clearance_parts','body_clearance_parts')},local_lengths_D={f'{a}:{b}':round(math.dist(n[a]['p'],n[b]['p']),6) for side in ('r','l') for a,b in [(f'thigh_{side}',f'shin_{side}'),(f'shin_{side}',f'shoe_{side}'),(f'upper_{side}',f'lower_{side}'),(f'lower_{side}',f'grip_{side}')]},knee_pole='front -Z under flex; knee hinge approximately X. Zero rest flex; authored FK avoids locked leg at load.',elbow_poles='back +Z plus side relative to shoulder-target; maintain wrist and hand parent chain while checking true brush attachment and sight gesture.',limits='Rigid FK controls deliberately unconstrained for editing; inspect actual sampled motion and use named support/contact landmarks, not a generic angle clamp.',source='source input SHA256 '+hashlib.sha256(a.shape.read_bytes()).hexdigest())
a.out.write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')
