"""LAB-005 exact candidate A motion receipt after all native capture/media/visual checks."""
from pathlib import Path
import json,csv,hashlib,shutil,sys
from PIL import Image
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
S=D.parent.parent/'stage-vesna-r3-A-b52'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix']
assert prefix=='Vesna-R3-A-7ee65658-' and sha(S/'out/npc-005-r3.blend')==rec['sourceBlendSHA256'] and sha(S/'inputs/motion.json')==rec['motionSHA256']
assert sha(S/'runtime/pose.json')==rec['poseSHA256'] and sha(S/'runtime/atlas.png')==rec['atlasSHA256']
mf=json.loads((D/'media/verified-media.json').read_text('utf8'));native=json.loads((D/'native-motion-audit.json').read_text('utf8'));target=json.loads((D/'target-index.json').read_text('utf8'));vs={v['take']:v for v in mf['videos']}
assert len(mf['videos'])==15 and len(target['targets'])==80
assert mf['identity']==rec and native['exactIdentity']==rec and target['identity']==rec
allT=[]
for take,v in sorted(native['takes'].items()):
 e=R/'evidence'/take;rows=list(csv.DictReader((e/'frames.csv').open()))
 assert len(rows)==v['frameCount'] and sha(e/'frames.csv')==v['frameCsvSha256']
 h=hashlib.sha256();first=last=None;raw=[]
 for f in rows:
  p=e/(f['frame'].zfill(5)+'.png');digest=sha(p)
  if take not in vs:
   with Image.open(p) as im:im.verify()
   raw.append(dict(png=p.name,sha256=digest,sourceTime=float(f['source_sec'])))
  h.update(bytes.fromhex(digest));first=first or p.name;last=p.name
 vout={k:x for k,x in v.items() if k not in ('support','heldGlassFocus','mouthpieceContact')}
 vout['orderedRawPngHash']=h.hexdigest();vout['first']=first;vout['last']=last
 if take in vs:
  video=D/'media'/(take+'.mp4');m=vs[take]
  assert sha(video)==m['videoSHA256'] and m['decodedFrames']==len(rows)==m['nativeFrameCount'] and m['nativePngSequenceHashSha256OfOrderedFileHashes']==h.hexdigest()
  vout['encodeReceiptSHA256']=sha(D/'media'/(take+'.encode.json')) 
  vout['video']=m;vout['reviewIndexSHA256']=sha(D/'review-frames'/take/'index.json')
 else:vout['targetRawPNGs']=raw
 allT.append(vout)
for rel in ('logs/server.console.log','logs/client.console.log','evidence/server-process.json','evidence/client-process.json','logs/close-client.signal','logs/server.ready'):
 src=R/rel;dst=D/'A-runtime-records'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
logs={str(p.relative_to(D)).replace('\\','/'):sha(p) for p in (D/'A-runtime-records').rglob('*') if p.is_file()}
for name in ('client','server'):
 l=(D/'A-runtime-records/logs'/f'{name}.console.log').read_text('utf8',errors='replace')
 assert all(rec[k] in l for k in ('sourceBlendSHA256','motionSHA256','poseSHA256','atlasSHA256')) and 'turn_right' in l
# User-visible proof exists only in native evidence; visual witness receipt must be explicitly provided by animation role.
visual=Path(sys.argv[1]);vis=json.loads(visual.read_text('utf8'));assert vis['asset']==rec['asset'] and vis['motionVisualPass'] is True
sup=json.loads((D.parent/'support-work-audit-A.json').read_text('utf8'));foot=json.loads((D.parent/'footwear-audit-A.json').read_text('utf8'))
assert sup['poseSHA256']==foot['poseSHA256']==rec['poseSHA256'] and not sup['failedDeclaredWindows']
assert all(v['intersectingSamples']==0 for v in foot['results'].values())
assert len(native['takes'])==98 and len(vs)==15
for n,v in native['takes'].items():
 if 'support' in v:
  assert not v['support']['failedWindows'],(n,v['support']['failedWindows'])
  assert v['actualHeldVesselGripSAT']['intersectingSamples']==v['frameCount'] and v['actualRightGlovePipeWrapSAT']['intersectingSamples']==v['frameCount']
  assert v['actualBottleHeadClearance']['intersectingSamples']==0 and v['actualBackTubesHairClearance']['intersectingSamples']==0
  assert v['actualPipeNonMouthHeadClearance']['intersectingSamples']==0 and v['actualMouthRailsNoseHairClearance']['intersectingSamples']==0
  assert v['actualPipeMinimumVertexYBlocks']>0
  if 'mouthpieceContact' in v:assert all(w['passes'] for w in v['mouthpieceContact'].values()),(n,v['mouthpieceContact'])
 if 'path-' in n and n in vs:
  assert v['cameraPositionDistinct']==1 and abs(v['root']['serverDelta'][2]-2.352)<.0001 and abs(abs(v['root']['serverYawDelta'])-82)<.001
out=dict(npc='LAB-005',status='MOTION_INTERNAL_PASS',ownerApproval='NOT_GRANTED',scope='Exact Vesna A internal animation gate only. Native direct 1x and separate .25x evidence; no other NPC/R2 approvals.',identity=rec,targetIndexSHA256=sha(D/'target-index.json'),sourceSupportWorkAuditSHA256=sha(D.parent/'support-work-audit-A.json'),predeclaredSHA256=sha(D.parent/'support-predeclared.json'),nativeMotionAuditSHA256=sha(D/'native-motion-audit.json'),cameraBuildReceiptSHA256=sha(D/'capture-build-receipt.json'),diagnosticMotionReceiptSHA256=sha(D.parent/'turn-clearance-A-receipt.json'),baselineReceiptSHA256=sha(R/'checkpoints/005-motion/2027-01-02-Vesna-R2-native-baseline-motion.json'),visualWitnessReceiptSHA256=sha(visual),nativeTakeCount=len(allT),nativePngCount=sum(x['frameCount'] for x in allT),videoCount=len(vs),decodedFrameCount=mf['decodedFrames'],videoBytes=mf['bytes'],verifiedMediaManifestSHA256=sha(D/'media/verified-media.json'),nativeTakes=allT,logs=logs,routeBlocks=2.352,markedTwoBlockOvershoot=.352,oppositeTurnsNativeDegrees=[82,-82],originalSixNonTurnClipsRetained=True,turnRootTrajectoriesRetained=True,turnClearanceSourceAuditSHA256=sha(D.parent/'footwear-audit-A.json'),routeMarkersSHA256=sha(D/'route-markers.json'),pureClearanceEvaluationSHA256=sha(D.parent/'turn-clearance-pure-eval.json'),referenceSamplesReceiptSHA256=sha(D.parent/'reference-review/reference-samples.json'),targetMotionCheckpointSHA256=sha(R/'checkpoints/005-motion/2027-01-02-Vesna-A-native-target-motion.json'),supplementalElbowAuditSHA256=sha(D/'native-elbow-supplement-audit.json'),QAFreezeSHA256=sha(R/'checkpoints/005-qa/2027-01-02-Vesna-A-native-target-freeze-final.json'),stopVerification=vis['stopVerification'])
p=R/'checkpoints/005-motion/2027-01-02-Vesna-A-motion-receipt.json';assert not p.exists();p.write_text(json.dumps(out,indent=2),'utf8')
print(p,sha(p),'takes',out['nativeTakeCount'],'png',out['nativePngCount'],'video',out['videoCount'],'decoded',out['decodedFrameCount'])
