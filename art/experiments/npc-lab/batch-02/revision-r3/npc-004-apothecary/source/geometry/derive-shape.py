import json,hashlib
from pathlib import Path
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3')
src=next((q/'scratch/marek-R2-native-baseline-20270102/git-exact').rglob('source/geometry/shape.json'))
H=lambda x: hashlib.sha256(x.read_bytes()).hexdigest()
canon=hashlib.sha256(src.read_bytes().replace(b'\r\n',b'\n')).hexdigest(); assert canon=='f06e460da67b0dbe1670c802ea28ee8ca88cd5195d45c0f29d8d61189fe97bbd'
uv=next((q/'scratch/marek-R2-native-baseline-20270102/git-exact').rglob('inputs/shape-uv.json')); assert H(uv)=='9ff90de11611c931973960acfff64636bf5cc91075f0d86b5b19494fd909a1f4'
s=json.loads(src.read_bytes()); u=json.loads(uv.read_bytes());assert len(s['B'])==169 and len(s['N'])==23;assert u['N']==s['N'] and [{k:v for k,v in x.items() if k!='uv'} for x in u['B']]==s['B']
new=json.loads(json.dumps(s)); edits=[]
for side,x,dy,sc,tr,ls in [('r',-1.82,.6,.88,.4,.9),('l',1.82,.5,.9,.3,.92)]:
 for b in new['B']:
  if b['n']=='lower_'+side+' rolled layered cuff':
   before=json.loads(json.dumps(b)); b['c'][1]=round(b['c'][1]-dy,5);b['s'][0]=round(b['s'][0]*sc,5);b['s'][2]=round(b['s'][2]*sc,5);edits.append(dict(before=before,after=b))
  elif b['n']=='lower_'+side+' linen shirt':
   before=json.loads(json.dumps(b));b['c'][1]=round(b['c'][1]-tr/2,5);b['s'][0]=round(b['s'][0]*ls,5);b['s'][1]=round(b['s'][1]-tr,5);b['s'][2]=round(b['s'][2]*ls,5);edits.append(dict(before=before,after=b))
 new['B'].append(dict(n='ankle inset '+side,b='shoe_'+side,c=[x,1.85,.12],s=[2.3,1.4,2.3],m='shoe',r=[0,0,0],sp=None))
assert len(edits)==4 and new['N']==s['N'] and len(new['B'])==171 and sum(x==y for x,y in zip(new['B'][:169],s['B']))==165
p=q/'scratch/marek-R3-recovery-20270102/geometry';p.mkdir(exist_ok=False)
f=p/'marek-R3-A-shape.json';f.write_text(json.dumps(new,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
delta=dict(scope='geometry-only R3 A two compact recessed ankle boot cores; 4 existing cuff-linen local adjustments; no hair/knee geometry',sourceShapeDiskSHA256=H(src),sourceShapeGitBlobSHA256=canon,sourceShapeUVSHA256=H(uv),resultShapeSHA256=H(f),originalCuboids=169,unchangedCuboids=165,unchangedBindRows=23,edited=edits,added=new['B'][169:],inputPoseSHA256='02d787811509357952e258bc1cd0a627828d50cdf5e7deca30dd6548ca7d898f',nativeBaselineTargetIndexSHA256='267efa2e6b8291280ceb817e6607100092f6bc8e739a1387950f245eac3108cf',projectionTrial={'ankleWalkR2px':{'visibleCoreRays':192,'filledBackgroundRays':75},'ankleBrake2px':{'visibleCoreRays':137,'filledBackgroundRays':65},'ankleTurnR2px':{'visibleCoreRays':28,'filledBackgroundRays':28},'cuffTriangleLeftOriginal81':{'upperSleeveRestored':81,'newMiss':0},'cuffTriangleRightOriginal141':{'upperSleeveRestored':135,'newMiss':0},'wristExtrinsicSilhouetteNewMiss':{'left':78,'right':83,'enclosed':0}},scopeLimit='Analytic projected trial on exact captured timestamps, not native candidate proof; requires repeat target capture.')
g=p/'shape-delta.json';g.write_text(json.dumps(delta,indent=2)+'\n',encoding='utf8');print(str(f),H(f),str(g),H(g),sep='\n')
