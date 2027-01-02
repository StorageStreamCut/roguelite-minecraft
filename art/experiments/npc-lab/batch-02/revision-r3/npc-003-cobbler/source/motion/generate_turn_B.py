"""LAB-003 B: exact A six non-turn clips and playlist, only original 3-step turns clear intermediate boot plant."""
from pathlib import Path
import importlib.util,json,hashlib,math
D=Path(__file__).resolve().parent
S=D.parent/'stage-ruta-r3-diagnostic-b52/inputs/shape-uv.json'
A=D/'motion-r3-diagnostic.json';src=D/'choreograph-turn-adapter.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(A)=='d0d1f48f768452f924f4eee9837c26887a56de8f7cdc7d4b781ec25ba087a16d'
assert sha(S)=='5f61bb686e0592cc945c9f05a7f4971b683ea9106fcf9ce7d39e99540698e7ff'
opt=json.loads((D/'turn-clearance-optimization.json').read_text('utf8'));assert opt['originalMotionSHA256']==sha(A)
# Optimization converged on ~1.415D radial offset only. Use modest rounded safety margin 1.46D;
# no new transient orbit, lift, cadence, toe pitch, root yaw, or plant-duration changes.
RADIUS_D=1.46
spec=importlib.util.spec_from_file_location('adapter',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class ClearTurn(m.Cobbler):
 def feet(self,n,t,sd,world):
  a,r=super().feet(n,t,sd,world)
  if n!='turn' or sd!='r':return a,r
  u=m.clamp(t/m.CLIPS['turn'])
  s1=m.ease(u,.12,.37);s2=m.ease(u,.68,.91);yaw=-34*s1-30*s2
  radial=m.ry(world[1]).inv().apply(m.ry(yaw).apply(m.vec([-1,0,0])))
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
for name,app in [('turn',ClearTurn(shape)),('turn_right',OppositeClearTurn(shape))]:
 old=base['clips'][name];d=old['duration'];N=len(old['frames'])-1
 frames=[];traj=[]
 for i in range(N+1):
  a,b=app.pose('turn',d*i/N);frames.append(a);traj.append(b)
 assert not app.errors,app.errors
 assert traj==old['trajectory'] and frames[0]==old['frames'][0] and frames[-1]==old['frames'][-1]
 result['clips'][name]=dict(old,frames=frames,trajectory=traj)
 diff={k:max(float(m.norm(m.vec(f['r'].get(k,[0,0,0]))-m.vec(g['r'].get(k,[0,0,0])))) for f,g in zip(frames,old['frames'])) for k in set().union(*(f['r'].keys() for f in frames))}
 ppmax=max(float(m.norm(m.vec(f['p']['pelvis'])-m.vec(g['p']['pelvis']))) for f,g in zip(frames,old['frames']))
 stats[name]={'frames':len(frames),'duration':d,'yawEnd':traj[-1]['yaw'],'rootTrajectoryExactlyRetained':True,'exactInitialAndFinalPose':True,'IKReachErrors':app.errors,'changedJointMaxEulerDifferenceDegrees':{k:v for k,v in diff.items() if v>1e-6},'maxPelvisAdjustmentD':ppmax}
assert result['playlist']==base['playlist'] and all(result['clips'][k]==c for k,c in base['clips'].items() if k not in ('turn','turn_right'))
out=D/'motion-r3-B-turn-clearance.json';assert not out.exists();out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),'utf8')
rec=dict(scope='B turn-only separate source; no native or owner approval',previousMotionSHA256=sha(A),motionSHA256=sha(out),sourceShapeUVSHA256=sha(S),optimizerReceiptSHA256=sha(D/'turn-clearance-optimization.json'),exactSixNonTurnClipsRetained=True,playlistExactlyRetained=True,intermediatePlantedRadialOffsetD=RADIUS_D,intermediatePlantedRadialOffsetBlocks=RADIUS_D/16,method='Original 3-step turn. Right foot outward radial offset grows via original eased swing1 (.12–.37), stays fixed .37–.68, retracts with original swing2 (.68–.91); no additional lift/rotation/timing. Left middle swing untouched. Opposite mirrors same two IK chains and original body sway/armlead; original props remain assigned. Exact initial/final pose and trajectory.',turns=stats)
(D/'turn-clearance-B-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))
