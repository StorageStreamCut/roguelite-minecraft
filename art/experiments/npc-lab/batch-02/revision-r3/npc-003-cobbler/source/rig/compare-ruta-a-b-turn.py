"""LAB-003 turn-only candidate B: exact A geometry, atlas, landmarks, and six non-turn clips."""
import hashlib,json,sys
from pathlib import Path
A,B=map(Path,sys.argv[1:3]); H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest(); J=lambda f:json.loads(f.read_bytes())
af=A/'runtime/pose.json';bf=B/'runtime/pose.json'; a=J(af); b=J(bf);ma=J(A/'inputs/motion.json');mb=J(B/'inputs/motion.json')
assert H(A/'inputs/shape-uv.json')==H(B/'inputs/shape-uv.json');assert H(A/'inputs/ruta-r3-atlas.png')==H(B/'inputs/ruta-r3-atlas.png')
assert H(A/'contract.json')==H(B/'contract.json')
keys=['schema','npc','coordinateSystem','atlas','bones','parts','landmarks','playlist']; checks={k:a[k]==b[k] for k in keys};assert all(checks.values()),checks
turns={'turn','turn_right'};assert set(a['clips'])==set(b['clips'])==set(ma['clips'])==set(mb['clips'])
assert ma['playlist']==mb['playlist']; unchanged={k:(a['clips'][k]==b['clips'][k] and ma['clips'][k]==mb['clips'][k]) for k in a['clips'] if k not in turns};assert len(unchanged)==6 and all(unchanged.values()),unchanged
leg={k+'_'+s for k in ('thigh','shin','shoe') for s in ('r','l')}
turnResults={}
for k in sorted(turns):
 x,y=ma['clips'][k],mb['clips'][k]; assert x['duration']==y['duration']==2.25;assert x['trajectory']==y['trajectory'];assert x['loop']==y['loop']
 fx,fy=x['frames'],y['frames'];assert len(fx)==len(fy)
 rotationChanged=set(); positionChanged=set(); timesEqual=True
 for p,q in zip(fx,fy):
  timesEqual &= p['t']==q['t'];rotationChanged|={n for n in p['r'].keys()|q['r'].keys() if p['r'].get(n)!=q['r'].get(n)}
  positionChanged|={n for n in p['p'].keys()|q['p'].keys() if p['p'].get(n)!=q['p'].get(n)}
 assert timesEqual and rotationChanged<=leg and positionChanged<={'pelvis'},(k,rotationChanged,positionChanged)
 px,py=a['clips'][k],b['clips'][k];assert px['duration']==py['duration']==2.25 and len(px['frames'])==len(py['frames']);assert all(u['t']==v['t'] and u['root']==v['root'] for u,v in zip(px['frames'],py['frames']))
 turnResults[k]=dict(sourceFrames=len(fx),runtimeFrames=len(px['frames']),changedLocalRotations=sorted(rotationChanged),changedLocalPositions=sorted(positionChanged),authoredRootTrajectoryExact=True,runtimeRootAndTimesExact=True,finalRootYaw=py['frames'][-1]['root'][3])
print(json.dumps(dict(AposeSHA256=H(af),BposeSHA256=H(bf),AblendSHA256=a['sourceBlendSHA256'],BblendSHA256=b['sourceBlendSHA256'],AmotionSHA256=a['motionSHA256'],BmotionSHA256=b['motionSHA256'],identityChecks=checks,nonTurnSourceAndRuntimeClipsExact=unchanged,turns=turnResults,gameRendered=False),indent=2))
