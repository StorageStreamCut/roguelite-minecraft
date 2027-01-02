"""LAB-003 compare original frozen R2 to derived R3 diagnostic source/runtime."""
import hashlib,json,sys,numpy as np
from pathlib import Path
base,src,stage=map(Path,sys.argv[1:4]); H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest(); J=lambda f:json.loads(f.read_bytes())
of=base/'runtime-augmented/pose.json'; nf=stage/'runtime/pose.json'; A=J(of); B=J(nf)
sa=J(src/'inputs/shape-uv.json'); sb=J(stage/'inputs/shape-uv.json'); ma=J(src/'inputs/motion.json'); mb=J(stage/'inputs/motion.json')
assert sa['N']==sb['N']; old={v['n']:v for v in sa['B']}; new={v['n']:v for v in sb['B']}
assert all(new[k]==v for k,v in old.items()); assert set(new)-set(old)=={'ankle inset r','ankle inset l'},set(new)-set(old)
assert ma['playlist']==mb['playlist']; assert all(mb['clips'][k]==v for k,v in ma['clips'].items()); assert set(mb['clips'])-set(ma['clips'])=={'turn_right'}
assert A['bones']==B['bones']; assert A['landmarks']==B['landmarks']; assert A['playlist']==B['playlist']; assert A['coordinateSystem']==B['coordinateSystem']
pa={v['name']:v for v in A['parts']}; pb={v['name']:v for v in B['parts']}; assert set(pb)-set(pa)=={'ankle inset r','ankle inset l'}; assert set(pa)<=set(pb)
part_err=0.; unchanged=0; vertex_blocks=[]; boneids=[]
for k,v in pa.items():
 w=pb[k]; assert w['bone']==v['bone']; x=np.array(v['quads']); y=np.array(w['quads']); assert np.array_equal(x[:,:,3:],y[:,:,3:]),k
 err=float(np.max(np.abs(x[:,:,:3]-y[:,:,:3])));part_err=max(err,part_err); unchanged+=v==w
 vertex_blocks.append(x[:,:,:3].reshape(-1,3));boneids.extend([v['bone']]*24)
 assert err<5e-6,(k,err)
assert len(pa)==133 and len(pb)==135
V=np.concatenate(vertex_blocks); boneids=np.array(boneids); V=np.column_stack([V,np.ones(len(V))])
clips={}; assert set(B['clips'])-set(A['clips'])=={'turn_right'}
for name,a in A['clips'].items():
 b=B['clips'][name]; assert all(a[k]==b[k] for k in a if k!='frames'); fa,fb=a['frames'],b['frames'];assert len(fa)==len(fb)
 assert all(x['t']==y['t'] and x['root']==y['root'] for x,y in zip(fa,fb))
 X=np.array([v['skin'] for v in fa]).reshape(-1,len(A['bones']),3,4);Y=np.array([v['skin'] for v in fb]).reshape(-1,len(B['bones']),3,4);d=float(np.max(np.abs(X-Y)))
 # Derive conservative skin displacement for all prior part vertices, on identical rest geometry.
 vx=np.einsum('tbij,bj->tbi',X[:,boneids],V);vy=np.einsum('tbij,bj->tbi',Y[:,boneids],V); e=float(np.max(np.linalg.norm(vx-vy,axis=2)))
 assert e<5e-6,(name,e); clips[name]=dict(frames=len(fa),exact=fa==fb,maxMatrixComponentDifference=d,maxPriorVertexDisplacementB=e)
print(json.dumps(dict(R2poseSHA256=H(of),R3poseSHA256=H(nf),sourceGeometryOriginalRowsExact=133,sourceGeometryAdded=sorted(set(new)-set(old)),sourceOriginalClipsExact=7,originalRuntimePartsExactlyEqual=unchanged,maxRestVertexComponentErrorB=part_err,originalRuntimeClips=clips,bonesExact=True,landmarksExact=True,playlistExact=True,gameRendered=False),indent=2))
