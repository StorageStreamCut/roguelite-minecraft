"""Reopen the delivered Blender file with factory-safe settings; validate sampled poses independently via D-space FK."""
from pathlib import Path
import sys,math,json,hashlib
import bpy
import numpy as np
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import rigio as H
args=H.parse(sys.argv[sys.argv.index('--')+1:]);N,B,m,W,h=H.load(args);S=bpy.context.scene
C=np.array([[1.,0,0],[0,0,1],[0,1,0]])
V=np.zeros(3);eye=np.eye(3)
def R(a):
    x,y,z=np.radians(a);s,c=np.sin,np.cos
    return np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])
def evalpose(t,fr,trajectory=None):
    f=int(math.floor(t+1e-8));S.frame_set(f,subframe=max(0,t-f));bn=rig.pose.bones
    positions={};rotations={};bound=0;angle=0
    for k,j in N.items():
        parent=j['parent'];off=np.array(j['p'])-(np.array(N[parent]['p']) if parent else V);q=R(fr['r'].get(k,V));p=np.array(fr['p'].get(k,V))
        if k=='root' and trajectory is not None:p=trajectory[0]+R((0,trajectory[1],0))@p;q=R((0,trajectory[1],0))@q
        positions[k]=positions.get(parent,V)+rotations.get(parent,eye)@(off+p);rotations[k]=rotations.get(parent,eye)@q
        model=C@(16*np.array(bn[k].matrix.translation))
        angle=max(angle,float(np.max(np.abs(C@np.array((bn[k].matrix.to_3x3()@bn[k].bone.matrix_local.to_3x3().inverted()))@C-rotations[k]))))
        bound=max(bound,float(np.linalg.norm(model-positions[k])))
    return bound,angle
rig=bpy.data.objects['NPC-LAB-'+args.id];backup=rig.animation_data.action
assert len(rig.data.bones)==len(N);assert len(bpy.data.actions)==len(m['clips'])+1
for k,j in N.items():assert (rig.data.bones[k].parent.name if rig.data.bones[k].parent else None)==j['parent']
objects={o.name:o for o in bpy.data.objects if o.type=='MESH'};assert len(objects)==len(B),len(objects)
# Check every polygon's physical normal and UV against analytic D-space face axes,
# its true pixel rectangle and the rectangular atlas size. Bounds-only UV tests miss
# flipped cloth seams or a 512-height assumption on a 512×256 image.
face_axes={'north':(-3,1,-2),'south':(3,-1,-2),'east':(1,3,-2),'west':(-1,-3,-2),'up':(2,1,-3),'down':(-2,1,3)}
unit=lambda a:np.eye(3)[abs(a)-1]*(1 if a>0 else -1)
for box in B:
    ob=objects[box['n']];assert len(ob.vertex_groups)==1 and ob.vertex_groups[0].name==box['b'];assert len(ob.modifiers)==1 and ob.modifiers[0].object==rig;assert ob.parent==rig and len(ob.data.vertices)==8 and len(ob.data.polygons)==6;assert all(len(v.groups)==1 and abs(v.groups[0].weight-1.)<1e-7 for v in ob.data.vertices)
    assert ob.data.uv_layers.active; assert all(0<=v<=1 for l in ob.data.uv_layers.active.data for v in l.uv)
    Q=R(box['r']);ctr=np.array(box['c']);dim=np.array(box['s']);faces_seen=set()
    for poly in ob.data.polygons:
        norm=Q.T@C@np.array(poly.normal);face=max(face_axes,key=lambda f:float(norm@unit(face_axes[f][0])));n,u,v=(unit(a) for a in face_axes[face]);assert norm@n>.9999;assert face not in faces_seen;faces_seen.add(face)
        x1,y1,x2,y2=box['uv'][face]
        for li in poly.loop_indices:
            ve=ob.data.vertices[ob.data.loops[li].vertex_index];p=Q.T@(16*C@np.array(ve.co)-ctr)
            assert np.max(np.abs(np.abs(p)-dim/2))<.000015,(box['n'],p,dim)
            pixel=[(x2 if p@u>0 else x1)/W,1-(y2 if p@v>0 else y1)/h]
            assert np.max(np.abs(np.array(ob.data.uv_layers.active.data[li].uv)-pixel))<1e-6,(box['n'],face)
    assert len(faces_seen)==6
img=next(i for i in bpy.data.images if i.packed_file);assert tuple(img.size)==(W,h) and hashlib.sha256(img.packed_file.data).hexdigest()==hashlib.sha256(args.atlas.read_bytes()).hexdigest()
from collections import defaultdict
results={};maxp=maxr=0.
for name,c in m['clips'].items():
    rig.animation_data.action=bpy.data.actions['NPC'+args.id+' | '+name]
    vals=[evalpose(1+c['frames'][int(i)]['t']*S.render.fps,c['frames'][int(i)]) for i in np.linspace(0,len(c['frames'])-1,12)]
    ep=max(v[0] for v in vals);er=max(v[1] for v in vals);results[name]={'samples':len(vals),'max_joint_error_model_units':ep,'max_basis_element_error':er};maxp=max(ep,maxp);maxr=max(er,maxr)
rig.animation_data.action=backup;vals=[]
for t0,d,name,c,b,q in H.sections(m):
    # Adjacent clips share exact timeline boundaries; evaluate their interior as well as native clips' endpoints.
    ix=[i for i,f in enumerate(c['frames']) if .026<f['t']<d-.026]; sel=[ix[int(k)] for k in np.linspace(0,len(ix)-1,7)]
    for i in sel:
       f=c['frames'][i];tr=c['trajectory'][i];oroot=np.array(b)+R((0,q,0))@np.array(tr['p']);vals.append(evalpose(1+(t0+f['t'])*S.render.fps,f,(oroot,q+tr['yaw'])))
results['composite']={'samples':len(vals),'max_joint_error_model_units':max(v[0] for v in vals),'max_basis_element_error':max(v[1] for v in vals)};maxp=max(maxp,results['composite']['max_joint_error_model_units']);maxr=max(maxr,results['composite']['max_basis_element_error'])
bb=json.loads((args.out/('npc-'+args.id+'-r3.bbmodel')).read_text());g=json.loads((args.out/('npc-'+args.id+'-r3.geo.json')).read_text())['nodes']
assert len(bb['elements'])==len(B) and len(bb['animations'])==len(m['clips']);assert len(set(e['uuid'] for e in bb['elements']))==len(B)
tex=__import__('base64').b64decode(bb['textures'][0]['source'].split(',')[1]);assert tex==img.packed_file.data
for b,e in zip(B,bb['elements']):
    assert e['name']==b['n']
    for f,(u,v,r,d) in b['uv'].items():assert e['faces'][f]['uv']==[r,v,u,d]
for a in bb['animations']:
    c=m['clips'][a['name']]
    for group in a['animators'].values():
        key=group['name']; frames={f['t']:f for f in c['frames']}
        for kf in group['keyframes'][::23]:
            f=frames[kf['time']];isr=kf['channel']=='rotation'; v=[float(kf['data_points'][0][ax])*sign for ax,sign in zip('xyz',[-1,-1,1] if isr else [-1,1,1])]
            if isr:assert np.max(np.abs(R(v)-R(f['r'][key])))<.00002
            else:assert np.linalg.norm(np.array(v)-f['p'][key])<.00002
print('VERIFICATION',json.dumps({'source_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'models':len(objects),'bones':len(N),'complete_rigid_weights':True,'packed_atlas_byte_identical':True,'native_per_face_vertex_normal_uv_checks':len(B)*6,'Blockbench_v4_10_channels_decode':True,'clips_and_composite_FK':results,'global_max_joint_error':maxp,'global_max_basis_error':maxr}),flush=True)
assert maxp<.001 and maxr<.00075,(maxp,maxr)
