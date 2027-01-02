import bpy,math,json,sys
from mathutils import Matrix, Vector,Euler
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent;B=json.loads((O/'vesna-emberglass.bbmodel').read_bytes());A=json.loads((D/'take.json').read_bytes())
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
C=Matrix(((1,0,0),(0,0,1),(0,1,0)));F={'north':(-3,1,-2),'south':(3,-1,-2),'east':(1,3,-2),'west':(-1,-3,-2),'up':(2,1,-3),'down':(-2,1,3)}
g={};parents={};elem={x['uuid']:x for x in B['elements']}
def visit(n,p=None):
 if isinstance(n,str):return
 g[n['name']]=n;parents[n['name']]=p
 for c in n['children']:visit(c,n['name'])
visit(B['outliner'][0])
def mat(n,col,tex=False):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1)
 if tex:
  tn=m.node_tree.nodes.new('ShaderNodeTexImage');tn.image=bpy.data.images.load(str(O/'vesna-atlas.png'));tn.image.pack();tn.image.filepath='//vesna-atlas.png';tn.interpolation='Closest';m.node_tree.links.new(tn.outputs['Color'],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);m.node_tree.nodes.active=tn
 return m
fabric=mat('Handpainted | Vesna, nearest',(.45,.32,.2),True)
art=bpy.data.collections.new('01 · Vesna / editable');sc.collection.children.link(art)
arm=bpy.data.armatures.new('Citadel humanoid v1 · furnace keeper');rig=bpy.data.objects.new('Vesna | Armature',arm);art.objects.link(rig);arm.display_type='STICK';bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for n,ng in g.items():
 b=arm.edit_bones.new(n);b.head=C@Vector(ng['origin'])/16;b.tail=b.head+Vector((0,0,.1 if n!='torso' else .25))
 if parents[n]:b.parent=arm.edit_bones[parents[n]]
bpy.ops.object.mode_set(mode='OBJECT')
for n,ng in g.items():
 verts=[];faces=[];uv=[]
 for ID in ng['children']:
  if not isinstance(ID,str):continue
  e=elem[ID];mi=Vector(e['from']);ma=Vector(e['to']);mid=(ma+mi)/2;sz=(ma-mi)/2;o=Vector(e['origin']);r=Euler(tuple(map(math.radians,e['rotation'])),'XYZ').to_matrix()
  def ax(code):
   a=Vector((0,0,0));a[abs(code)-1]=sz[abs(code)-1]*(1 if code>0 else -1);return a
  for side,axes in F.items():
   norm,u,v=map(ax,axes);p1,p2,p3,p4=e['faces'][side]['uv'];cs=[(-1,-1),(1,-1),(1,1),(-1,1)]
   if (C@u).cross(C@v).dot(C@norm)<0:cs.reverse()
   ix=[]
   for i,j in cs:
    pt=(mid+norm+i*u+j*v);zz=C@(o+r@(pt-o)-Vector(ng['origin']))/16;ix.append(len(verts));verts.append(zz);uv.append(((p3 if i>0 else p1)/256,1-(p4 if j>0 else p2)/128))
   faces.append(ix)
 if not verts:continue
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();ul=me.uv_layers.new(name='Local pixel UV');me.materials.append(fabric)
 for l in me.loops:ul.data[l.index].uv=uv[l.vertex_index]
 ob=bpy.data.objects.new(n+' | carved volumes',me);art.objects.link(ob);ob.parent=rig;ob.parent_type='BONE';ob.parent_bone=n;b=arm.bones[n];ob.matrix_parent_inverse=Matrix.Translation((0,-b.length,0))@b.matrix_local.inverted()@Matrix.Translation(b.head_local)
rig.animation_data_create();sc.render.fps=24
for a in B['animations']+[A]:
 action=bpy.data.actions.new(a['name']);action.use_fake_user=True;rig.animation_data.action=action
 for p in rig.pose.bones:p.rotation_mode='XYZ';p.rotation_euler=(0,0,0);p.location=(0,0,0)
 for an in a['animators'].values():
  bn=an['name'];p=rig.pose.bones[bn];Q=p.bone.matrix_local.to_3x3();prev=None
  for k in sorted(an['keyframes'],key=lambda t:t['time']):
   f=1+k['time']*24;d=Vector([float(k['data_points'][0][c]) for c in 'xyz'])
   if k['channel']=='rotation':
    r=Euler([math.radians(x) for x in d],'XYZ').to_matrix();er=(Q.inverted()@C@r@C@Q).to_euler('XYZ',prev) if prev is not None else (Q.inverted()@C@r@C@Q).to_euler('XYZ');p.rotation_euler=er;prev=er.copy();p.keyframe_insert('rotation_euler',frame=f,group=bn)
   elif k['channel']=='position':p.location=Q.inverted()@C@d/16;p.keyframe_insert('location',frame=f,group=bn)
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
rig.animation_data.action=action;sc.frame_start=1;sc.frame_end=258;sc.frame_set(1)
stage=bpy.data.collections.new('02 · review stage, not Minecraft');sc.collection.children.link(stage)
def cube(n,p,s,m):
 bpy.ops.mesh.primitive_cube_add(size=1, location=p);o=bpy.context.object;o.name=n;o.dimensions=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 for c in list(o.users_collection):c.objects.unlink(o)
 stage.objects.link(o);return o
slate=mat('slate',(.105,.142,.146));floor=mat('quarry',(.14,.178,.177));trim=mat('brass line',(.52,.357,.17));bmat=mat('mortar',(.072,.085,.084))
cube('Stone bed',(0,-1.85,-.095),(2.72,5.8,.16),bmat)
for j in range(9):
 for i in range(-1,2):cube('furnace paving',(i*.78+(j%2)*.16,-4.32+j*.64,-.036),(.769,.628,.06),(floor,slate)[(i+j)%3==0])
for x in [-.93,.93]:cube('copper channel',(x,-1.7,-.004),(.012,6.6,.005),trim)
for k in range(7):
 for x in [-.96,.96]:cube('foot rule',(x,-3.6+k*.55,.0001),(.12,.018,.006),trim)
def light(n,pos,r,power,color):
 l=bpy.data.lights.new(n,'AREA');l.energy=power;l.shape='DISK';l.size=r;l.color=color;o=bpy.data.objects.new(n,l);stage.objects.link(o);o.location=pos;o.rotation_euler=(Vector((0,-1,.9))-o.location).to_track_quat('-Z','Y').to_euler()
light('Kiln window key',(-4,-6,5),4,520,(1,.82,.67));light('Blue north-light',(4,-1,4),5,310,(.69,.86,1));light('Back wall bounce',(-2,3,3),3,200,(1,.80,.62))
w=bpy.data.worlds.new('Studio');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.24,.28,.3,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55;w.color=(.10,.13,.14)
camd=bpy.data.cameras.new('Review optics');cam=bpy.data.objects.new('Camera | walk & glass test',camd);stage.objects.link(cam);sc.camera=cam;camd.type='ORTHO'
for fr in range(1,259):
 sc.frame_set(fr);y=(rig.matrix_world@rig.pose.bones['root'].matrix).translation.y;t=(fr-1)/24;fac=max(0,min(1,(t-6.3)/.95));fac=fac*fac*(3-2*fac);target=Vector((0,y,1+.37*fac));off=Vector((-2.8+.65*fac,-5.9,1.65-.82*fac));cam.location=target+off;cam.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr);camd.ortho_scale=2.72-.88*fac;camd.keyframe_insert('ortho_scale',frame=fr)
for o in [cam,camd]:
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
sc.render.engine='BLENDER_WORKBENCH';ds=sc.display.shading;ds.light='STUDIO';ds.studio_light='paint.sl';ds.color_type='TEXTURE';ds.show_shadows=True;ds.show_cavity=True;ds.cavity_type='WORLD';ds.cavity_ridge_factor=.5;ds.cavity_valley_factor=.45;ds.background_type='WORLD';sc.display.render_aa='FXAA';sc.view_settings.view_transform='Standard'
sc.render.resolution_x=720;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=20;sc.frame_set(1);rig.select_set(True);bpy.context.view_layer.objects.active=rig
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.color_type='TEXTURE';area.spaces.active.shading.light='STUDIO';area.spaces.active.overlay.show_overlays=False
sc.render.filepath='//glassblower-preview/';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/'vesna-workshop.blend'),compress=True)
