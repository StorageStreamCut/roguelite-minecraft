from pathlib import Path
import importlib.util,json,hashlib,sys
D=Path(__file__).resolve().parent
S=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3\scratch\ruta-R2-native-baseline-20270102\git-exact\art\experiments\npc-lab\batch-02\revision-r2\npc-003-cobbler\inputs\shape-uv.json')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
original=D/'motion-r2-original.json'
assert sha(original)=='d662c3a888351f3645f3b83efbe2810d1ce1dc55b2bc5aa30b4665755168374b'
assert sha(S)=='9f512864872ee8e7f192717380725dd599b764b47ceb7eea3726314a151146f4'
src=D/'choreograph-r2-exact.py'
assert sha(src)=='650370ffb47afebe5eadb1c704df34338808baaaba8f884bf79a6bf5d941b055'
code=src.read_text('utf8')
old='  # The hip first seats over the foot; shoulder counter-rotates independently. No common global scale.'
new="  if tr and getattr(self,'mirror_turn',False): swayturn=-swayturn;armlead=-armlead\n"+old
assert code.count(old)==1
adapter=D/'choreograph-turn-adapter.py'
assert not adapter.exists()
adapter.write_text(code.replace(old,new),'utf8')
spec=importlib.util.spec_from_file_location('adapter',adapter);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class OppositeTurn(m.Cobbler):
 mirror_turn=True
 def travel(self,n,t):
  p,y=super().travel(n,t)
  return (p,-y) if n=='turn' else (p,y)
 def feet(self,n,t,sd,world):
  if n!='turn':return super().feet(n,t,sd,world)
  a,r=super().feet(n,t,{'r':'l','l':'r'}[sd],(world[0],-world[1]))
  M=m.np.diag([-1.,1.,1.])
  return M@a,m.SO.from_matrix(M@r.as_matrix()@M)
shape=json.loads(S.read_text());base=json.loads(original.read_text())
normal=m.Cobbler(shape);repro=normal.export()
orig=base['clips']['turn']
app=OppositeTurn(shape);d=orig['duration'];N=len(orig['frames'])-1
f=[];p=[]
for i in range(N+1):
 a,b=app.pose('turn',d*i/N);f.append(a);p.append(b)
assert not app.errors,app.errors
assert p[-1]['yaw']==64 and orig['trajectory'][-1]['yaw']==-64
result=json.loads(original.read_text());result['clips']['turn_right']={'duration':d,'loop':False,'frames':f,'trajectory':p}
assert result['playlist']==base['playlist'] and all(result['clips'][n]==c for n,c in base['clips'].items())
out=D/'motion-r3-diagnostic.json';assert not out.exists()
out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),'utf8')
rec=dict(sourceMotionSHA256=sha(original),sourceShapeUVSHA256=sha(S),originalChoreographSHA256=sha(src),adapterSHA256=sha(adapter),diagnosticSHA256=sha(out),originalSevenClipsExactlyRetained=True,playlistExactlyRetained=True,nonmirroredRegenerationExact={n:repro['clips'][n]==c for n,c in base['clips'].items()},oppositeTurnFrames=len(f),oppositeTurnYaw=p[-1]['yaw'],oppositeTurnErrors=app.errors,scope='isolated source diagnostic only; not a native or owner approval',method='reflect actual original IK feet side-swap and local x; negate turn root yaw, torso sway and arm-lead; original props remain assigned; no changes to original seven clips or playlist')
(D/'diagnostic-motion-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))


