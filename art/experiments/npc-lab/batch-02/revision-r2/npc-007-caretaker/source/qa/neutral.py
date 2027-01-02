import os,sys,pathlib,bpy,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import common_stage as st
files=json.loads(os.environ['QA_NEUTRAL_FILES'])
for tag,inpath,out in files:
 bpy.ops.wm.open_mainfile(filepath=str(pathlib.Path(inpath).resolve()));s=bpy.context.scene
 arm,mesh,cam=st.setup(s,False);out=pathlib.Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
 bx=st.bounds(mesh);center=list(arm.matrix_world.translation);ctr=(center[0],center[1],1.09)
 # Only re-center world root translation in XY; no image normalization or resizing.
 for a,n in [(0,'front'),(90,'profile'),(180,'back'),(35,'three-quarter')]:
  st.camera(s,cam,a,ctr);st.draw(s,out/(n+'.jpg'));assert s.camera==cam,'Source marker overwrote fixed QA camera'
 (out/'projection.json').write_text(json.dumps({'engine':'Blender 4.3.2 Workbench','source':pathlib.Path(inpath).name,'candidate':tag,'height_field_blocks':2.5,'pixel_height':600,'pixels_per_block':240,'world_target':ctr,'bbox':bx,'action':arm.animation_data.action.name,'render_scale':'fixed for all six NPCs, unchanged when comparing revisions'},indent=2))
