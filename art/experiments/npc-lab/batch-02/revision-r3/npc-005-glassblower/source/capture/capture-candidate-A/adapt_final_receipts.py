from pathlib import Path
import ast
D=Path(__file__).resolve().parent
P=D.parents[2]/'marek-R3-recovery-20270102'/'motion'/'capture-candidate-A'
b=(P/'make_motion_visual_witness.py').read_text('utf8').replace('Marek-R3-A-e709ceae-','Vesna-R3-A-7ee65658-')
a=b.index('plans=');z=b.index('\nresult={}',a)
b=b[:a]+"""plans={
'locomotion':[
 ('path-main-1x','start',2.1),('path-main-1x','walk',3.025),('path-main-1x','brake',6.4375),('path-main-1x','turn',7.8625),
 ('path-opposite-1x','other turn',7.8625),('path-opposite-025x','marked endpoint',9.25),('feet-walk-025x','heel',2.45),('feet-walk-025x','toe',3.0),
 ('feet-brake-turn-main-025x','brake close',6.4375),('feet-brake-turn-main-025x','minimum footwear',7.8625),('feet-brake-turn-main-025x','former sole worst',8.508333333),('feet-brake-turn-opposite-025x','opposite worst',7.8625)],
'work-actual-1x':[
 ('glass-detail-1x','raise glass',10.65),('glass-detail-1x','inspect primary',11.45),('glass-detail-1x','inspect secondary',12.35),('glass-detail-1x','clear face',12.625),
 ('pipe-wide-1x','prepare whole pipe',14.25),('pipe-wide-1x','raise complete pipe',14.85),('pipe-detail-1x','lip minimum',15.791666667),('pipe-detail-1x','breath',15.86),('pipe-detail-1x','rim plane',16.0),('pipe-detail-1x','roll',16.35),('pipe-detail-1x','nose clear',16.47916667),('pipe-wide-1x','release whole pipe',17.9)],
'work-actual-025x':[
 ('glass-detail-025x','raise glass',10.65),('glass-detail-025x','inspect primary',11.45),('glass-detail-025x','inspect secondary',12.35),('glass-detail-025x','clear face',12.625),
 ('pipe-wide-025x','prepare whole pipe',14.25),('pipe-wide-025x','raise complete pipe',14.85),('pipe-detail-025x','lip minimum',15.791666667),('pipe-detail-025x','breath',15.86),('pipe-detail-025x','rim plane',16.0),('pipe-detail-025x','roll',16.35),('pipe-detail-025x','nose clear',16.47916667),('pipe-wide-025x','release whole pipe',17.9)]}"""+b[z:]
ast.parse(b);(D/'make_motion_visual_witness.py').write_text(b,'utf8')
b=(P/'write_motion_receipt.py').read_text('utf8').replace('LAB-004 exact candidate A','LAB-005 exact candidate A').replace('stage-marek-r3-A-b52','stage-vesna-r3-A-b52').replace('Marek-R3-A-e709ceae-','Vesna-R3-A-7ee65658-').replace('npc-004-r3.blend','npc-005-r3.blend').replace("len(mf['videos'])==13 and len(target['targets'])==67","len(mf['videos'])==15 and len(target['targets'])==80").replace("('support','optical','actualThumbCork1TopContact')","('support','heldGlassFocus','mouthpieceContact')")
a=b.index('sup=json.loads');z=b.index('\np=R/',a)
b=b[:a]+"""sup=json.loads((D.parent/'support-work-audit-A.json').read_text('utf8'));foot=json.loads((D.parent/'footwear-audit-A.json').read_text('utf8'))
assert sup['poseSHA256']==foot['poseSHA256']==rec['poseSHA256'] and not sup['failedDeclaredWindows']
assert all(v['intersectingSamples']==0 for v in foot['results'].values())
assert len(native['takes'])==96 and len(vs)==15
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
out=dict(npc='LAB-005',status='MOTION_INTERNAL_PASS',ownerApproval='NOT_GRANTED',scope='Exact Vesna A internal animation gate only. Native direct 1x and separate .25x evidence; no other NPC/R2 approvals.',identity=rec,targetIndexSHA256=sha(D/'target-index.json'),sourceSupportWorkAuditSHA256=sha(D.parent/'support-work-audit-A.json'),predeclaredSHA256=sha(D.parent/'support-predeclared.json'),nativeMotionAuditSHA256=sha(D/'native-motion-audit.json'),cameraBuildReceiptSHA256=sha(D/'capture-build-receipt.json'),diagnosticMotionReceiptSHA256=sha(D.parent/'turn-clearance-A-receipt.json'),baselineReceiptSHA256=sha(R/'checkpoints/005-motion/2027-01-02-Vesna-R2-native-baseline-motion.json'),visualWitnessReceiptSHA256=sha(visual),nativeTakeCount=len(allT),nativePngCount=sum(x['frameCount'] for x in allT),videoCount=len(vs),decodedFrameCount=mf['decodedFrames'],videoBytes=mf['bytes'],verifiedMediaManifestSHA256=sha(D/'media/verified-media.json'),nativeTakes=allT,logs=logs,routeBlocks=2.352,markedTwoBlockOvershoot=.352,oppositeTurnsNativeDegrees=[82,-82],originalSixNonTurnClipsRetained=True,turnRootTrajectoriesRetained=True,turnClearanceSourceAuditSHA256=sha(D.parent/'footwear-audit-A.json'),routeMarkersSHA256=sha(D/'route-markers.json'),pureClearanceEvaluationSHA256=sha(D.parent/'turn-clearance-pure-eval.json'),referenceSamplesReceiptSHA256=sha(D.parent/'reference-review/reference-samples.json'),targetMotionCheckpointSHA256=sha(R/'checkpoints/005-motion/2027-01-02-Vesna-A-native-target-motion.json'),QAFreezeSHA256=sha(R/'checkpoints/005-qa/2027-01-02-Vesna-A-native-target-freeze-final.json'),stopVerification=vis['stopVerification'])"""+b[z:]
b=b.replace('checkpoints/004-motion/2027-01-02-Marek-A-motion-receipt.json','checkpoints/005-motion/2027-01-02-Vesna-A-motion-receipt.json')
ast.parse(b);(D/'write_motion_receipt.py').write_text(b,'utf8')
print('Vesna final receipt and actual visual witness scripts prepared; not executed before approved full capture.')
