"""Vesna A frozen input and strict runtime comparison; source not native proof."""
from pathlib import Path
import numpy as np,json,hashlib,sys
D=Path(sys.argv[1]);B=Path(sys.argv[2]);R=B/'git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-005-glassblower'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rd=lambda p:json.loads(p.read_bytes())
P,Q=rd(B/'runtime-augmented/pose.json'),rd(D/'runtime/pose.json')
base,shape=rd(R/'inputs/shape-uv.json'),rd(D/'inputs/shape-uv.json')
m,n=rd(R/'inputs/motion.json'),rd(D/'inputs/motion.json')
old,new={x['n']:x for x in base['B']},{x['n']:x for x in shape['B']}
added=sorted(new.keys()-old.keys());removed=sorted(old.keys()-new.keys())
changes={k:sorted(x for x in old[k] if old[k][x]!=new[k].get(x)) for k in old if old[k]!=new.get(k)}
assert len(old)==155 and len(new)==157 and len(changes)==6 and len(added)==2 and not removed
assert base['N']==shape['N'] and len(shape['N'])==20
assert all(set(v)<={'c','s'} for v in changes.values()),changes
assert added==['elbow inner bridge l','elbow inner bridge r']
assert all('rolled_work_sleeve' in k or 'rolled_linen_cuff' in k or 'seam_on_cuff' in k for k in changes),changes
assert P['bones']==Q['bones'] and P['landmarks']==Q['landmarks'] and len(Q['landmarks'])==379
assert P['playlist']==Q['playlist']==m['playlist']==n['playlist']
assert set(Q['clips'])==set(P['clips'])|{'turn_right'} and set(n['clips'])==set(m['clips'])|{'turn_right'}
po={a['name']:a for a in P['parts']};pn={a['name']:a for a in Q['parts']}
partChanges={k:[i for i in po[k] if po[k][i]!=pn[k].get(i)] for k in po if po[k]!=pn[k]}
assert set(partChanges)==set(changes),partChanges
for k in changes:
    a,b=po[k],pn[k]
    assert a['bone']==b['bone'] and np.array_equal(np.array(a['quads'])[:,:,3:],np.array(b['quads'])[:,:,3:])
assert set(pn)-set(po)==set(added)
clipCmp={}
for k in P['clips']:
    if k!='turn':assert m['clips'][k]==n['clips'][k],k
    oo,nn=P['clips'][k],Q['clips'][k]
    assert len(oo['frames'])==len(nn['frames']) and oo['duration']==nn['duration']
    assert [f['root'] for f in oo['frames']]==[f['root'] for f in nn['frames']],k
    A=np.array([f['skin'] for f in oo['frames']]);G=np.array([f['skin'] for f in nn['frames']])
    dev=np.max(np.abs(A-G),axis=(0,2));dif={bone:float(v) for bone,v in zip(P['bones'],dev) if v!=0}
    clipCmp[k]=dict(sourceExact=m['clips'][k]==n['clips'][k],runtimeExact=oo==nn,frameCount=len(A),maxElementError=float(dev.max()),changedBoneMaxElement=dif)
    if k!='turn':assert oo==nn,(k,dif)
    else:
        moving={'pelvis','torso','head','belt','back','thigh_r','thigh_l','shin_r','shin_l','shoe_r','shoe_l','toe_r','toe_l','heel_r','heel_l','upper_r','upper_l','lower_r','lower_l','grip_r','grip_l','vessel','work_pipe'}
        # Root, trajectory, playback and authored turn first/last transforms preserved.
        assert np.allclose(A[0],G[0],atol=2e-6) and np.allclose(A[-1],G[-1],atol=2e-6)
        assert not(set(dif)-moving)
        # Descendant world skin matrices may differ due to pelvis translation even with unchanged local channels.
r=Q['clips']['turn_right'];t=Q['clips']['turn'];assert r['duration']==t['duration']==2.2
assert len(r['frames'])==len(t['frames'])
assert all(a['root'][:3]==b['root'][:3] and abs(a['root'][3]+b['root'][3])<1e-6 for a,b in zip(r['frames'],t['frames']))
result=dict(scope='Vesna A exact source geometry/motion/export comparison; native evidence separate',sourceBlendSHA256=H(D/'out/npc-005-r3.blend'),poseSHA256=H(D/'runtime/pose.json'),atlasSHA256=H(D/'runtime/atlas.png'),shapeUVSHA256=H(D/'inputs/shape-uv.json'),motionSHA256=H(D/'inputs/motion.json'),originalCuboids=len(old),unchangedOriginalCuboids=len(old)-len(changes),changes=changes,added=added,removed=removed,originalUVFaces=155*6,changedExistingUVFaces=0,bones=len(Q['bones']),identicalActualLandmarks=len(Q['landmarks']),originalPlaylistExact=True,clips=clipCmp,oppositeTurn=dict(duration=r['duration'],frames=len(r['frames']),mainYaw=t['frames'][-1]['root'][3],rightYaw=r['frames'][-1]['root'][3],sameTrajectoryOppositeYaw=True))
out=D/'compare-r2-A.json';assert not out.exists();out.write_text(json.dumps(result,indent=2));print(json.dumps(result));print('SHA256',H(out))
