"""Diagnostic only. Preserve original audit d13af869 exactly; derive opposite turn by original IK."""
from pathlib import Path
import hashlib, json
from copy import deepcopy
here=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
raw=here/'motion-regenerated.json'
shape=here.parent/'inputs'/'C'/'shape-uv.json'
src=here/'choreograph.py'
assert sha(raw)=='d13af86973df13241114e8d9d3891230f03923b1902c58a41782d869b2ead67b'
assert sha(src)=='093f71d610ddce5c471c19d0c0a159e5c7fd421cef97a67c8ae5a5e124632fb4'
assert sha(shape)=='bbaedec979353f9ee6f8d5eabbbaea344d5039870f9dfc534eb504d948cc171b'
s=src.read_text('utf8')
changes=[
("if n=='turn':return vec([0,0,0]),-28*ease(u,.04,.39)-28*ease(u,.36,.71)-11*ease(u,.71,.96)",
 "if n=='turn':return vec([0,0,0]),28*ease(u,.04,.39)+28*ease(u,.36,.71)+11*ease(u,.71,.96)"),
("elif n=='turn':\n   if sd=='r':\n    s1=ease(u,.09,.36);s2=ease(u,.70,.94);fyaw=-34*s1-33*s2;",
 "elif n=='turn':\n   if sd=='l':\n    s1=ease(u,.09,.36);s2=ease(u,.70,.94);fyaw=34*s1+33*s2;"),
("s1=ease(u,.39,.66);fyaw=-67*s1;", "s1=ease(u,.39,.66);fyaw=67*s1;"),
("swayturn=(.38*hump(u,.02,.14,.27,.39)-.40*hump(u,.28,.42,.61,.74)+.38*hump(u,.60,.72,.84,.97))",
 "swayturn=(-.38*hump(u,.02,.14,.27,.39)+.40*hump(u,.28,.42,.61,.74)-.38*hump(u,.60,.72,.84,.97))"),
("lead=(-10.8*hump(u,.01,.24,.68,.98))", "lead=(10.8*hump(u,.01,.24,.68,.98))"),
("-.7*hump(u,.03,.20,.58,.90),-3.8*hump(u,.0,.10,.39,.65),0",
 "-.7*hump(u,.03,.20,.58,.90),3.8*hump(u,.0,.10,.39,.65),0")]
for a,b in changes:
    assert s.count(a)==1, a
    s=s.replace(a,b)
derived=here/'choreograph-turn-right-diagnostic.py'
assert not derived.exists()
derived.write_text(s,'utf8')
env={'__name__':'diagnostic','__file__':str(derived)}
exec(compile(s,str(derived),'exec'),env)
app=env['Caretaker'](json.loads(shape.read_text('utf8')))
d=env['CLIPS']['turn']
count=round(60*d)
frames=[];traj=[]
for i in range(count+1):
    f,w=app.pose('turn',d*i/count)
    frames.append(f);traj.append(w)
assert not app.errors, app.errors[:5]
assert traj[0]['yaw']==0 and traj[-1]['yaw']==67
original=json.loads(raw.read_text('utf8'))
extended=deepcopy(original)
extended['clips']['turn_right']={'duration':d,'loop':False,'frames':frames,'trajectory':traj}
assert extended['playlist']==original['playlist']
assert all(extended['clips'][k]==v for k,v in original['clips'].items())
out=here/'motion-with-opposite-diagnostic.json'
assert not out.exists()
out.write_text(json.dumps(extended,ensure_ascii=False,separators=(',',':')),'utf8')
receipt={'scope':'separate diagnostic only, not owner approval or native PASS', 'base_motion_sha256':sha(raw),'original_source_sha256':sha(src),'shape_sha256':sha(shape),'derived_source_sha256':sha(derived),'diagnostic_motion_sha256':sha(out),'clip':'turn_right','duration':d,'frames':len(frames),'reach_error_count':len(app.errors),'root_yaws':[traj[0]['yaw'],traj[-1]['yaw']],'original_seven_clips_identical':True,'playlist_identical':True}
r=here/'turn-right-diagnostic-receipt.json'
assert not r.exists()
r.write_text(json.dumps(receipt,indent=2),'utf8')
print(json.dumps(receipt))
