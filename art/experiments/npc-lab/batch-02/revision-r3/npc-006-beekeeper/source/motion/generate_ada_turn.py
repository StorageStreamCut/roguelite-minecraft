"""LAB-006 turn-only correction, exact six original clips/playlist and independent opposite turn."""
from pathlib import Path
import importlib.util,json,hashlib
D=Path(__file__).resolve().parent
S=D.parent.parent/'ada-R2-native-baseline-20270102/git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-006-beekeeper/inputs/shape-uv.json'
A=D/'motion-r2-original.json';src=D/'choreograph-r2-exact.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(A)=='0d0bc130d1524b783c19782f286a802323c88f3ab29d11d2abfff96eb8ef569d'
assert sha(S)=='a81fdb71053b196756a2f461ecc5d827617a566ba9c900a2144e5f8630f9ef82'
pure=json.loads((D/'turn-clearance-pure-eval.json').read_text('utf8'));assert pure['newIntersectingPairs']==0 and pure['minimumNewSignedGapD']>=.08
RADIUS_D=pure['paramsD'][0];assert pure['paramsD'][1:]==[0]*6
code=src.read_text('utf8');old='  hips=vec([1.+w*3.1*math.cos(a-.16)+.20*idle, w*4.8*math.cos(a)-1.9*ia+2.6*ba+.18*lead,w*2.7*math.sin(a-.49)+2.4*swayturn-1.6*ia-.9*squeeze])'
assert code.count(old)==1
p=D/'choreograph-turn-adapter.py';assert not p.exists();p.write_text(code.replace(old,"  if tr and getattr(self,'mirror_turn',False): swayturn=-swayturn;lead=-lead\n"+old),'utf8')
spec=importlib.util.spec_from_file_location('adapter',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class ClearTurn(m.Beekeeper):
 def feet(self,n,t,sd,world):
  a,r=super().feet(n,t,sd,world)
  if n!='turn' or sd!='l':return a,r
  u=m.clamp(t/m.CLIPS['turn']);s1=m.ease(u,.09,.36);s2=m.ease(u,.70,.94);yaw=28*s1+26*s2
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
repro=m.Beekeeper(shape).export();old=base['clips']['turn']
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
rec=dict(scope='Ada A turn-only source, no game/owner approval',originalMotionSHA256=sha(A),motionSHA256=sha(out),sourceShapeUVSHA256=sha(S),originalChoreographSHA256=sha(src),adapterSHA256=sha(p),pureRadiusCheckSHA256=sha(D/'turn-clearance-pure-eval.json'),originalSixOtherClipsExact=True,playlistExactlyRetained=True,originalRegenerationExactlyRetained={n:repro['clips'][n]==c for n,c in base['clips'].items()},intermediatePlantedRadialOffsetD=RADIUS_D,intermediatePlantedRadialOffsetBlocks=RADIUS_D/16,method='Original left-first three calm steps, +54 degrees unchanged trajectory, left radial outward offset eases first swing .09-.36, fixed planted .36-.70, retracts with last swing .70-.94; no extra lift. Opposite mirrors two IK chains and turn lead/sway only; left comb and right smoker remain assigned. Exact endpoints.',turns=stats)
(D/'turn-clearance-A-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))
