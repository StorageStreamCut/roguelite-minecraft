"""Build verified R3 assets from frozen inputs using read-only R2 converters; preserve stable UUIDs. Usage: stage_r3.py R2RigSrc Shape Atlas Motion NewStage Id [landmarks file]."""
from pathlib import Path
import hashlib,sys,subprocess,shutil,os,json
R,G,T,M,O=[Path(x).resolve() for x in sys.argv[1:6]];nid=sys.argv[6];assert O.name not in ('revision-r2','revision-r3') and not O.exists(),O
I=O/'inputs';D=O/'out';I.mkdir(parents=True);D.mkdir();inputs=[(G,'shape-uv.json'),(T,T.name),(M,'motion.json')]
for f,name in inputs:shutil.copyfile(f,I/name)
(O/'build-inputs.json').write_text(json.dumps({nm:hashlib.sha256((I/nm).read_bytes()).hexdigest() for _,nm in inputs},indent=2)+'\n');src=O/'builder';src.mkdir()
for nm in ['rigio.py','build_blend.py','verify_source.py']:
 t=(R/nm).read_text().replace('-r2.blend','-r3.blend').replace('-r2.bbmodel','-r3.bbmodel').replace('-r2.geo.json','-r3.geo.json').replace("{a.id}-R2'","{a.id}-R3'").replace("{a.id}_r2'","{a.id}_r3'")
 if nm=='build_blend.py':
  old='    for fc in ac.fcurves:'
  assert t.count(old)==1
  t=t.replace(old,'    slot=rig.animation_data.action_slot\n    assert slot is not None, ac.name\n    fcs=[fc for layer in ac.layers for strip in layer.strips if strip.type==\"KEYFRAME\" for bag in [strip.channelbag(slot)] if bag is not None for fc in bag.fcurves]\n    assert fcs, ac.name\n    for fc in fcs:')
 (src/nm).write_text(t)
a=['--shape',str(I/'shape-uv.json'),'--atlas',str(I/T.name),'--motion',str(I/'motion.json'),'--out',str(D),'--id',nid];env={**os.environ,'BLENDER_USER_CONFIG':str(O/'private'),'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
for nm,cmd in [('convert',[sys.executable,str(src/'rigio.py'),*a]),('build',['blender','-b','-t','1','--python-exit-code','17','-P',str(src/'build_blend.py'),'--',*a]),('reopen',['blender','-b',str(D/f'npc-{nid}-r3.blend'),'-t','1','--python-exit-code','17','-P',str(src/'verify_source.py'),'--',*a])]:
 with (O/(nm+'.log')).open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,env=env)
if nid=='007':
 subprocess.run([sys.executable,str(R/'mara_contract.py'),str(I/'shape-uv.json'),str(O/'contract.json'),'--landmarks',str(R/'mara-landmarks.json')],check=True,env=env);q=json.loads((O/'contract.json').read_text());q['id']='NPC-LAB-007-R3';(O/'contract.json').write_text(json.dumps(q,indent=2)+'\n')
else:shutil.copyfile(sys.argv[7],O/'contract.json')
rt=O/'runtime';ex=Path(__file__).parent.resolve()/'export_minecraft_pose.py';
with (O/'export.log').open('w') as f:subprocess.run(['blender','-b',str(D/f'npc-{nid}-r3.blend'),'-t','2','--python-exit-code','17','-P',str(ex),'--','--id',nid,'--motion',str(I/'motion.json'),'--contract',str(O/'contract.json'),'--out',str(rt)],check=True,env=env,stdout=f,stderr=subprocess.STDOUT)
print('VERIFIED',nid,hashlib.sha256((D/f'npc-{nid}-r3.blend').read_bytes()).hexdigest(),hashlib.sha256((rt/'pose.json').read_bytes()).hexdigest())
