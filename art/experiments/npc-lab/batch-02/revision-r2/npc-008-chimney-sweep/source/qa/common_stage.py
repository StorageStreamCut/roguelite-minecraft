"""Non-destructive in-memory QA stage. Use inside Blender, never save over source.
Pixel scale in all stand panels is fixed: vertical field 2.50 blocks, target Z=1.09. No subject height normalization.
"""
import bpy,math,pathlib,os,json
from mathutils import Vector
def color_mat(name,rgb):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1);return m
def cub(name,loc,dimensions,ma):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dimensions;o.data.materials.append(ma);return o
def setup(s,keep_action=True):
 # Original workshop files can bind timeline marker cameras, overriding the QA frame at draw time.
 # Remove these camera bindings from the transient in-memory copy, never the source file.
 for marker in list(s.timeline_markers):
  if marker.camera is not None:s.timeline_markers.remove(marker)
 arms=[o for o in s.objects if o.type=='ARMATURE']
 if len(arms)!=1:raise RuntimeError('Expected single NPC armature, found '+str(len(arms)))
 rig=arms[0]; mesh=[]
 for o in list(s.objects):
  if o.type!='MESH':continue
  q=o.parent;reaches=False
  while q:
   if q==rig:reaches=True;break
   q=q.parent
  if reaches or any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers):mesh.append(o);o.hide_render=False
  else:o.hide_render=True
 if not mesh:raise RuntimeError('No attached character geometry')
 if not keep_action:
  acts=[a for a in bpy.data.actions if 'idle' in a.name.lower() and any(fc.data_path.startswith('pose.bones') for fc in a.fcurves)]
  if not acts:raise RuntimeError('No authored idle pose')
  ad=rig.animation_data_create();ad.use_nla=False;ad.action=acts[0];s.frame_set(int(acts[0].frame_range.x))
 else:s.frame_set(s.frame_start)
 # Orphaned old cameras and unrelated stages remain hidden; no source is written.
 neutral=color_mat('QA • basalt',(.160,.184,.198));line=color_mat('QA • quarter block',(.094,.115,.126));mid=color_mat('QA • whole block',(.219,.232,.221));brass=color_mat('QA • foot witness',(.414,.337,.190))
 cub('QA neutral floor',(0,-2,-.032),(30,30,.060),neutral)
 for i in range(-28,17):
  k=i%4==0;cub('QA ground transverse',(0,i/4,-.00095),(12,.010 if k else .003,.0015),mid if k else line)
 for i in range(-16,17):
  k=i%4==0;cub('QA ground longitudinal',(i/4,-2,-.0012),(.008 if k else .002,12,.001),mid if k else line)
 s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='TEXTURE';sh.background_type='VIEWPORT';sh.background_color=(.151,.179,.187);sh.show_shadows=False;sh.show_specular_highlight=False;sh.show_cavity=False;s.display.render_aa='FXAA'
 # A large flat backing makes the plate identical on headless Mesa (Workbench world background can otherwise become black).
 s.world=s.world or bpy.data.worlds.new('QA World');s.world.color=(.151,.179,.187)
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=.18;s.view_settings.gamma=1
 s.render.threads_mode='FIXED';s.render.threads=1;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.image_settings.color_mode='RGB';s.render.film_transparent=False
 ca=bpy.data.cameras.new('QA Fixed World Camera');cam=bpy.data.objects.new('QA Fixed World Camera',ca);s.collection.objects.link(cam);s.camera=cam;ca.type='ORTHO'
 return rig,mesh,cam
def camera(s,cam,angle,target=(0,0,1.09),height=2.5,res=(420,600),tilt=.055):
 s.render.resolution_x,s.render.resolution_y=res;cam.data.ortho_scale=height*max(1,res[0]/res[1]);t=Vector(target);a=math.radians(angle);cam.location=t+Vector((7*math.sin(a),-7*math.cos(a),7*tilt));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
def draw(s,path):
 s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
def bounds(mesh):
 dg=bpy.context.evaluated_depsgraph_get(); vs=[]
 for o in mesh:
  e=o.evaluated_get(dg)
  vs.extend([e.matrix_world @ Vector(b) for b in e.bound_box])
 return [[min(p[k] for p in vs) for k in range(3)],[max(p[k] for p in vs) for k in range(3)]]
