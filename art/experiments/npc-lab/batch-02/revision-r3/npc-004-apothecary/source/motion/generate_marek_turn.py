"""LAB-004 turn-only correction, exact six original clips/playlist and independent opposite turn."""
from pathlib import Path
import importlib.util,json,hashlib
D=Path(__file__).resolve().parent
S=D.parent.parent/'marek-R2-native-baseline-20270102/git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-004-apothecary/inputs/shape-uv.json'
A=D/'motion-r2-original.json';src=D/'choreograph-r2-exact.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(A)=='eca6af48e9c2544846d7304fa23abfe46821e50818e8a7de31e97b2f671fc18e'
assert sha(S)=='9ff90de11611c931973960acfff64636bf5cc91075f0d86b5b19494fd909a1f4'
pure=json.loads((D/'turn-clearance-pure-eval.json').read_text('utf8'));assert pure['newIntersectingPairs']==0 and pure['minimumNewSignedGapD']>=.08
RADIUS_D=pure['paramsD'][0];assert pure['paramsD'][1:]==[0]*6
code=src.read_text('utf8');old='  hips=vec([1.2+w*3.1*math.cos(a-.10)+.14*idle,w*4.9*math.cos(a)+2.4*ia-2.4*va+lead*.17,w*1.7*math.sin(a-.44)+1.85*swayturn-.75*ia+.85*vb])'
assert code.count(old)==1
p=D/'choreograph-turn-adapter.py';assert not p.exists();p.write_text(code.replace(old,"  if tr and getattr(self,'mirror_turn',False): swayturn=-swayturn;lead=-lead\n"+old),'utf8')
spec=importlib.util.spec_from_file_location('adapter',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class ClearTurn(m.Apothecary):
 def feet(self,n,t,sd,world):
  a,r=super().feet(n,t,sd,world)
  if n!='turn' or sd!='l':return a,r
  u=m.clamp(t/m.CLIPS['turn']);s1=m.ease(u,.12,.37);s2=m.ease(u,.68,.91);yaw=37*s1+36*s2
  radial=m.ry(world[1]).inv().apply(m.ry(yaw).apply(m.vec([1,0,0])))
  return a+radial*(RADIUS_D*(s1-s2)),r
class OppositeClearTurn(ClearTurn):
 mirror_turn=True
 def travel(self,n,t):
  p,y=super().travel(n,t)
  return (p,-y) if n=='turn' else (p,y)
 def feet(self,n,t,sd,world):
  if n!='turn':return super().feet(n,t,sd,world)
  a,r=super().feet(n,t,{'r':'l','l':'r'}[sd],(world[0],-world[1]))
  M=m.np.diag([-1.,1.,1.]);return M@a,m.SO.from_matrix(M@r.as_matrix()@M)
shape=json.loads(S.read_text());base=json.loads(A.read_text());result=json.loads(A.read_text());stats={}
repro=m.Apothecary(shape).export();old=base['clips']['turn']
for name,app in [('turn',ClearTurn(shape)),('turn_right',OppositeClearTurn(shape))]:
 d=old['duration'];N=len(old['frames'])-1;frames=[];traj=[]
 for i in range(N+1):
  a,b=app.pose('turn',d*i/N);frames.append(a);traj.append(b)
 assert not app.errors,app.errors
 if name=='turn':assert traj==old['trajectory'] and frames[0]==old['frames'][0] and frames[-1]==old['frames'][-1]
 else:
  assert all(t['p']==o['p'] and t['yaw']==-o['yaw'] and t['t']==o['t'] for t,o in zip(traj,old['trajectory']))
  assert frames[0]==old['frames'][0] and frames[-1]==old['frames'][-1]
 result['clips'][name]=dict(old,frames=frames,trajectory=traj)
 ppmax=max(float(m.norm(m.vec(f['p']['pelvis'])-m.vec(g['p']['pelvis']))) for f,g in zip(frames,old['frames']))
 diff={k:max(float(m.norm(m.vec(f['r'].get(k,[0,0,0]))-m.vec(g['r'].get(k,[0,0,0])))) for f,g in zip(frames,old['frames'])) for k in set().union(*(f['r'].keys() for f in frames))}
 stats[name]={'frames':len(frames),'duration':d,'yawEnd':traj[-1]['yaw'],'rootTrajectoryRetainedOrMirroredExactly':True,'exactInitialAndFinalPose':True,'IKReachErrors':app.errors,'changedJointMaxEulerDifferenceVsOriginalDegrees':{k:v for k,v in diff.items() if v>1e-6},'maxPelvisAdjustmentD':ppmax}
assert result['playlist']==base['playlist'] and all(result['clips'][k]==c for k,c in base['clips'].items() if k!='turn')
out=D/'motion-r3-A-turn-clearance.json';assert not out.exists();out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),'utf8')
rec=dict(scope='Marek A turn-only source, no game/owner approval',originalMotionSHA256=sha(A),motionSHA256=sha(out),sourceShapeUVSHA256=sha(S),originalChoreographSHA256=sha(src),adapterSHA256=sha(p),optimizerReceiptSHA256=sha(D/'turn-clearance-optimization.json'),pureRadiusCheckSHA256=sha(D/'turn-clearance-pure-eval.json'),originalSixOtherClipsExact=True,playlistExactlyRetained=True,originalRegenerationExactlyRetained={n:repro['clips'][n]==c for n,c in base['clips'].items()},intermediatePlantedRadialOffsetD=RADIUS_D,intermediatePlantedRadialOffsetBlocks=RADIUS_D/16,method='Original left-first three deliberate steps, +73° unchanged trajectory, left radial outward offset eases with first swing .12-.37, fixed planted .37-.68, retracts with last swing .68-.91; no extra lift. Opposite mirrors same two IK chains, body turn lead/sway only, left specimen and right cork gestures stay assigned. Exact initial/final pose.',turns=stats)
(D/'turn-clearance-A-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))
