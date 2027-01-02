"""Derive isolated compact E geometry from archived exact C (never D)."""
from pathlib import Path
import copy, hashlib, json, zipfile
out=Path(__file__).parent
inp=out.parent/'geometry-b4ea5ef71090.zip'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(inp.read_bytes())=='b4ea5ef710905279802bcfa06eb3c8906917908655b2bd99c005f20829085dd7'
with zipfile.ZipFile(inp) as z: raw=z.read('C/shape.json')
assert sha(raw)=='6abdd99c9500c381f5e6d017efbb9abd1df7625f9b44b6a5fe88acc2c549539c'
C=json.loads(raw); E=copy.deepcopy(C)
idx={q['n']:q for q in E['B']}
assert len(idx)==172
for side,c,size in [('r',[-4.38,16.8,.15],[1.0,1.3,1.2]),('l',[4.38,16.9,0],[1.5,1.6,1.5])]:
    q=dict(n='elbow inset core '+side,b='lower_'+side,c=c,s=size,r=[0,0,0],m='coat',sp='sleeve')
    assert q['n'] not in idx
    E['B'].append(q)
assert C['N']==E['N'] and C['B']==E['B'][:172]
assert len(E['N'])==19 and len(E['B'])==174
target=out/'shape.json'; delta=out/'shape-delta.json'
assert not target.exists() and not delta.exists(), 'Refuse overwriting an existing candidate'
eb=(json.dumps(E,ensure_ascii=False,indent=1)+'\n').encode('utf-8')
target.write_bytes(eb)
receipt=dict(revision='007-R3-E-recessed-elbow-core',status='SOURCE_PATCH_NOT_GAME_PASS',source_sha256=sha(raw),shape_sha256=sha(eb),boxes=len(E['B']),unchanged_bind_rows=19,changed=[],added=E['B'][172:],removed=[],witness_source_blend='e22001fa2b63f93838b428407ebdaaae75d8762393ce5458507dda7a6e26ef28',returned_D_source='7b73dc26ab8ed30ce27f7727512e60e312fc4ce1c6ed6087f1fe14df36c39934',notes='C restored byte-identical cuboid data. Only compact lower-bone core per side; no D large underlaps or D gusset size changes. Geometry role owns shape only. Preserve D approved toe atlas correction independently and localized upper_r sleeve underside tone per art/material role. New native capture mandatory.')
delta.write_bytes((json.dumps(receipt,ensure_ascii=False,indent=1)+'\n').encode('utf-8'))
print('E shape',sha(eb),'delta',sha(delta.read_bytes()),'source script',sha(Path(__file__).read_bytes()))
