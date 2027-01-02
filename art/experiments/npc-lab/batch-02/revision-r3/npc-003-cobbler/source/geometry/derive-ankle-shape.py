import json,hashlib
from pathlib import Path
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3')
src=next((q/'scratch/ruta-R2-native-baseline-20270102/git-exact').rglob('source/geometry/shape.json'))
H=lambda x: hashlib.sha256(x.read_bytes()).hexdigest()
canon=hashlib.sha256(src.read_bytes().replace(b'\r\n',b'\n')).hexdigest(); assert canon=='596fc4c8b351310084a392062194c6bf218df9cc3b9d83724076f60963ba2e95'
uv=next((q/'scratch/ruta-R2-native-baseline-20270102/git-exact').rglob('inputs/shape-uv.json')); assert H(uv)=='9f512864872ee8e7f192717380725dd599b764b47ceb7eea3726314a151146f4'
s=json.loads(src.read_bytes()); u=json.loads(uv.read_bytes()); assert len(s['B'])==133 and len(s['N'])==25; assert u['N']==s['N'] and [{k:v for k,v in x.items() if k!='uv'} for x in u['B']]==s['B']
new=json.loads(json.dumps(s))
for side,x in [('r',-2.12),('l',2.12)]:
 new['B'].append(dict(n='ankle inset '+side,b='shoe_'+side,c=[x,1.8,0],s=[2.4,1.8,2.5],m='boot',r=[0,0,0],sp=None))
assert new['N']==s['N'] and new['B'][:133]==s['B'] and len(new['B'])==135
p=q/'scratch/ruta-R3-recovery-20270102/geometry';p.mkdir(exist_ok=False)
f=p/'ruta-R3-ankle-shape.json';f.write_text(json.dumps(new,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
delta=dict(scope='geometry-only R3 candidate, two recessed shoe-bone ankle cores; no knee geometry',sourceShapeDiskSHA256=H(src),sourceShapeGitBlobSHA256=canon,sourceShapeUVSHA256=H(uv),resultShapeSHA256=H(f),originalCuboids=133,unchangedCuboids=133,bindRows=25,unchangedBindRows=25,added=new['B'][133:],inputPoseSHA256='da350300512722113fd8e058ab92f87e5cd94a1ad45f687ffe9e9e50411a3e60',nativeBaselineTargetIndexSHA256='b50a3187b11faa931bf2a1c6a49c5764b306f0e7cb50626d3b7c0b8e4cf4f0b8',projectedTrial={'turnFeet2pxGrid':{'visibleCoreRays':253,'filledBackgroundRays':39},'brakeFeet2pxGrid':{'visibleCoreRays':105,'filledBackgroundRays':36},'warmup4pxGrid':{'visibleCoreRays':0,'filledBackgroundRays':0},'turnFront4pxGrid':{'visibleCoreRays':0,'filledBackgroundRays':0},'ankleCrossBoneInner49GapAllAuthored835SamplesBlockMaxBefore':.028,'predictedAfter':0},scopeLimit='Analytic projected trial on exact captured timestamps, not native candidate proof; requires repeat target capture.')
g=p/'shape-delta.json';g.write_text(json.dumps(delta,indent=2)+'\n',encoding='utf8')
print(str(f),H(f),str(g),H(g),sep='\n')
