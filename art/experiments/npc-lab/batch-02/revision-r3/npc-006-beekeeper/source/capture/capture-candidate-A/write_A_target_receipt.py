"""Durable exact A target-only receipt, keep same isolated runtime alive for visual decision."""
from pathlib import Path
import json,shutil,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec=json.loads((D/'install-receipt.json').read_text('utf8'));idx=json.loads((D/'target-index.json').read_text('utf8'));audit=json.loads((D/'native-target-audit.json').read_text('utf8'))
plan=json.loads((D/'target-plan.json').read_text('utf8'));n=plan['targetCount'];assert len(idx['targets'])==n and audit['takeCount']==n+1
assert rec==idx['identity']==audit['exactIdentity']
assert all(t['firstRGBAEqualsPNG'] and t['captureMetrics']['writerErrors']==0 for t in audit['takes'].values())
numbered=sum(t['frameCount'] for t in audit['takes'].values());assert numbered>=n+1
A=D/'A-target-runtime-records';assert not A.exists();A.mkdir()
logs={}
for rel in ['logs/client.console.log','logs/server.console.log','logs/server.ready','evidence/client-process.json','evidence/server-process.json']:
 p=R/rel;dst=A/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);logs[rel]=sha(dst)
for rel in ('logs/client.console.log','logs/server.console.log'):
 text=(A/rel).read_text('utf8',errors='replace')
 assert 'R3_ASSET_LOADED' in text and all(rec[k] in text for k in ('asset','sourceBlendSHA256','motionSHA256','atlasSHA256','poseSHA256'))
target=R/'checkpoints/006-motion/2027-01-02-Ada-A-native-target-motion.json';assert not target.exists()
obj=dict(status='TARGET_COMPLETED_WAITING_VISUAL_ROLE_GO_NOT_GAME_PASS',identity=rec,targetPlanSHA256=sha(D/'target-plan.json'),targetScriptSHA256=sha(D/'target_candidate.py'),targetIndexSHA256=sha(D/'target-index.json'),nativeTargetAuditSHA256=sha(D/'native-target-audit.json'),targetStillCount=n,totalTakes=n+1,totalPngFrames=numbered,actualNativeWarmupPNG=sha(R/'evidence'/f"{rec['takeKeyPrefix']}warmup"/'00001.png'),runtimeProcessReceipts={f:json.loads((A/f'evidence/{f}-process.json').read_text('utf8')) for f in ('client','server')},logs=logs,allNativeFirstRawRGBAEqualsDecodedPNG=True,zeroWriterErrors=True,serverAndClientLoadedExactHashes=True,next='Keep same private R3 session for agreed full 1x/.25x only after independent art/geometry/materials+QA and root GO, otherwise stop only R3. No owner approval.')
target.write_text(json.dumps(obj,indent=2),'utf8');print(sha(target),target)
