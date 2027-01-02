from pathlib import Path
import json,hashlib
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
files=[R/'checkpoints/006-motion/2027-01-02-Ada-R2-native-baseline-motion.json',D/'capture-baseline/target-index.json',D/'support-work-audit-R2-true-edge.json',D/'support-predeclared.json',D/'turn-clearance-pure-eval.json',D/'turn-clearance-A-receipt.json',D/'motion-r3-A-turn-clearance.json',D/'capture-stage-ada-camera/capture-build-receipt.json',D/'capture-candidate-A/full_capture.py',D/'capture-candidate-A/audit_native_motion.py',D/'reference-review/reference-samples.json']
out=R/'checkpoints/006-motion/2027-01-02-Ada-A-motion-staged-handoff.json';assert not out.exists()
d={'scope':'LAB-006 only, R2 immutable, owner NOT_GRANTED. Model not confirmed by interface.','state':'MOTION_A_FROZEN_WAITING_EXACT_RIG_EXPORT_AND_QA_TARGET_FREEZE','files':{str(p.relative_to(R)).replace('\\','/'):sha(p) for p in files},'nativeBaseline':{'takes':91,'numberedPNG':113,'serverPID20124Stopped':True,'clientPID26588Stopped':True,'port25684NoListener':True,'production1976Preserved':True,'actualNativeTurnReturn':{'sourceSec':9.3875,'exportSATBlocks':-.008323891312241094,'frame':'evidence/Ada-R2-d26ff060-turn-sole-worst-ada-feet-detail/00002.png'}},'A_source':{'leftIntermediateRadialD':.25,'mainTrajectoryExact':True,'sixOtherClipsExact':True,'bothEndpointsExact':True,'mainTurnYaw':54,'oppositeDiagnosticYaw':-54,'duration':2.5,'noExtraLift':True,'pureSourceMinimumSATBlocks':.007308791577403884},'next':'Await geometry/materials+rig frozen A export; run all144 footwear SAT240+authored, actual649 source support/work. Confirm source checks and targeted plan including old/new exact times, await independent QA+root GO before any install/launch. No other NPC.'}
out.write_text(json.dumps(d,indent=2),'utf8');print(out,sha(out))

