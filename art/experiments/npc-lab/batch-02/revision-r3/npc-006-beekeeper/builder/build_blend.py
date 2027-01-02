"""blender -b -t 1 -P build_blend.py -- --shape … --atlas … --motion … --out …"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import rigio as H
import bpy
from mathutils import Vector,Matrix,Euler,Quaternion
args=H.parse(sys.argv[sys.argv.index('--')+1:]);N,B,m,W,h=H.load(args);C=Matrix(((1,0,0),(0,0,1),(0,1,0)));M=lambda xyz:Euler(tuple(math.radians(v) for v in xyz),'XYZ').to_matrix()
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
S=bpy.context.scene;S.render.fps=24;S.render.fps_base=1; fps=S.render.fps;coll=bpy.data.collections.new('01 · Character (rig + painted rigid parts)');S.collection.children.link(coll)
arm=bpy.data.armatures.new('humanoid_v1');rig=bpy.data.objects.new('NPC-LAB-'+args.id,arm);coll.objects.link(rig);arm.display_type='STICK';rig['rig']='lastcitadel:npc/humanoid_v1';rig['modelUnitsPerBlock']=16;rig['axisConversion']='D(x,y,z) → Blender(x,z,y)/16';rig.show_in_front=False
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for k,j in N.items():
    bn=arm.edit_bones.new(k); p=j['p'];bn.head=C@Vector(p)/16
    dest={'torso':'head','pelvis':'torso','root':'pelvis'}
    for sd in ('r','l'):
        dest.update({f'thigh_{sd}':f'shin_{sd}',f'shin_{sd}':f'shoe_{sd}',f'upper_{sd}':f'lower_{sd}',f'lower_{sd}':f'grip_{sd}'})
    ch=dest.get(k); vec=Vector(N[ch]['p'])-Vector(p) if ch in N else Vector((0, .8,0))
    if k.startswith('shoe_') and k[-1] in 'lr':vec=Vector((0,-.55,-1.85))
    if k.startswith('grip_'):vec=Vector((0,-.65,-.4))
    if k=='head':vec=Vector((0,3.8,0))
    bn.tail=bn.head+C@vec/16
    if j['parent']:bn.parent=arm.edit_bones[j['parent']]
bpy.ops.object.mode_set(mode='OBJECT')
img=bpy.data.images.load(str(args.atlas.resolve()));img.pack();img.filepath='//'+args.atlas.name
mat=bpy.data.materials.new('Painted atlas · original pixel art');mat.use_nodes=True;nt=mat.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.interpolation='Closest';nt.nodes.active=tex;bs=nt.nodes.get('Principled BSDF');nt.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.82
F={'north':(-3,1,-2),'south':(3,-1,-2),'east':(1,3,-2),'west':(-1,-3,-2),'up':(2,1,-3),'down':(-2,1,3)}
for i,x in enumerate(B):
    c=Vector(x['c']);s=Vector(x['s']);rot=M(x['r']);vs=[]; fs=[];uvs=[];vi={}
    def ax(k):
        v=Vector((0,0,0));j=abs(k)-1;v[j]=s[j]*(1 if k>0 else -1)/2;return v
    for f,axes in F.items():
        no,u,v=map(ax,axes);x1,y1,x2,y2=x['uv'][f];co=[(-1,-1),(1,-1),(1,1),(-1,1)]
        if (C@u).cross(C@v).dot(C@no)<0:co.reverse()
        ids=[]
        for a,b in co:
            point=no+a*u+b*v; key=tuple(t>0 for t in point)
            if key not in vi:vi[key]=len(vs);vs.append(C@(c+rot@point)/16)
            ids.append(vi[key]);uvs.append(((x2 if a>0 else x1)/W,1-(y2 if b>0 else y1)/h))
        fs.append(ids)
    me=bpy.data.meshes.new(x['n']);me.from_pydata(vs,[],fs);me.materials.append(mat);uv=me.uv_layers.new(name='Directional pixels')
    for loop,co in zip(uv.data,uvs):loop.uv=co
    ob=bpy.data.objects.new(x['n'],me);coll.objects.link(ob);ob.parent=rig;vg=ob.vertex_groups.new(name=x['b']);vg.add(list(range(8)),1.0,'REPLACE')
    mod=ob.modifiers.new('Rigid · '+x['b'],'ARMATURE');mod.object=rig;ob['bbmodel_cube']=i
rig.animation_data_create();basis={k:rig.data.bones[k].matrix_local.to_3x3() for k in N};inv={k:v.inverted() for k,v in basis.items()};qr0=Quaternion((1,0,0,0));I=Matrix.Identity(3)
ar=set().union(*(set(f['r']) for cl in m['clips'].values() for f in cl['frames']))|{'root'}
ap=set().union(*(set(f['p']) for cl in m['clips'].values() for f in cl['frames']))|{'root'}
def pose(fr,rt,pt,whole=False,globalp=H.V,hd=0,prev=None):
    for k,a in basis.items():
        if k not in ar and k not in ap:continue
        r=M(rt.get(k,H.V));p=Vector(pt.get(k,H.V))
        if k=='root' and whole:
            g=M((0,hd,0));p=Vector(globalp)+g@p;r=g@r
        q=(inv[k]@C@r@C@a).to_quaternion()
        if prev is not None:q.make_compatible(prev.get(k,qr0));prev[k]=q.copy()
        pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION'
        if k in ar:pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=fr,group=k)
        if k in ap:pb.location=inv[k]@(C@p)/16;pb.keyframe_insert('location',frame=fr,group=k)
def action(name):
    ac=bpy.data.actions.new(name);ac.use_fake_user=True;rig.animation_data.action=ac
    for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    return ac
def linear(ac):
    slot=rig.animation_data.action_slot
    assert slot is not None, ac.name
    fcs=[fc for layer in ac.layers for strip in layer.strips if strip.type=="KEYFRAME" for bag in [strip.channelbag(slot)] if bag is not None for fc in bag.fcurves]
    assert fcs, ac.name
    for fc in fcs:
        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        fc.update()
for name,cl in m['clips'].items():
    ac=action('NPC'+args.id+' | '+name);prev={};ac['in_place']=True;ac['duration_seconds']=cl['duration']
    for f in cl['frames']:pose(1+f['t']*fps,f['r'],f['p'],prev=prev)
    linear(ac)
ac=action('PREVIEW | '+args.id+' | full sequence');ac['in_place']=False;ac['purpose']='Non-game composite with world locomotion once';prev={};seen=set();end=0
for t0,dur,name,cl,base,heading in H.sections(m):
    S.timeline_markers.new(name,frame=round(1+t0*fps));end=t0+dur
    for f,p in zip(cl['frames'],cl['trajectory']):
        if f['t']>dur+1e-6:break
        globalp=H.add(base,H.yaw(heading,p['p']));pose(1+(t0+f['t'])*fps,f['r'],f['p'],True,globalp,heading+p['yaw'],prev)
linear(ac);S.frame_start=1;S.frame_end=round(end*fps)+1
S.world=bpy.data.worlds.new('Neutral review');S.render.engine='BLENDER_WORKBENCH';S.display.shading.light='STUDIO';S.display.shading.color_type='TEXTURE';S.display.shading.studio_light='paint.sl';S.display.shading.show_shadows=False;S.display.shading.show_cavity=False;S.display.shading.show_specular_highlight=False;S.view_settings.view_transform='Standard'
height=max(x['c'][1]+x['s'][1]/2 for x in B)/16
for ar in bpy.context.screen.areas:
    if ar.type=='VIEW_3D':
        sp=ar.spaces.active;sp.shading.color_type='TEXTURE';sp.overlay.show_overlays=False;sp.region_3d.view_distance=height*1.95;sp.region_3d.view_location=(0,0,height*.51);sp.region_3d.view_rotation=Vector((.35,-1,.16)).to_track_quat('Z','Y')
S['review_type']='Editable Blender source; preview root data included exactly once. Not a Minecraft recording.'
S.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str((args.out/('npc-'+args.id+'-r3.blend')).resolve()),compress=True);print('BUILT',rig.name,S.frame_end,len(B),len(N),len(bpy.data.actions),flush=True)
