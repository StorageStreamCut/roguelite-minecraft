"""LAB-006 turn-only clearance optimization on frozen source. No source/candidate mutation."""
from pathlib import Path
import numpy as np,json,hashlib,sys,importlib.util,math
from scipy.optimize import minimize
D=Path(__file__).resolve().parent
S=D.parent.parent/'ada-R2-native-baseline-20270102/git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-006-beekeeper/inputs/shape-uv.json'
A=D/'motion-r2-original.json';src=D/'choreograph-r2-exact.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(A)=='0d0bc130d1524b783c19782f286a802323c88f3ab29d11d2abfff96eb8ef569d'
spec=importlib.util.spec_from_file_location('adapter',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
shape=json.loads(S.read_text());app=m.Beekeeper(shape);P=app.P
# Parameters D-units: intermediate planted radius R, transient R early/later and L middle plus optional extra lift.
def clearance_basis(t,sd,world):
 u=m.clamp(t/m.CLIPS['turn']);s1=m.ease(u,.09,.36);s2=m.ease(u,.70,.94);sr=m.ease(u,.39,.66)
 yaw=28*s1+26*s2 if sd=='l' else 54*sr
 side=m.vec([1,0,0] if sd=='l' else [-1,0,0])
 radial=m.ry(world[1]).inv().apply(m.ry(yaw).apply(side))
 up=m.vec([0,1,0]);basis=np.zeros((3,7))
 if sd=='l':
  basis[:,0]=radial*(s1-s2);basis[:,1]=radial*math.sin(math.pi*s1);basis[:,2]=radial*math.sin(math.pi*s2)
  basis[:,4]=up*math.sin(math.pi*s1);basis[:,5]=up*math.sin(math.pi*s2)
 else:
  basis[:,3]=radial*math.sin(math.pi*sr);basis[:,6]=up*math.sin(math.pi*sr)
 return basis
B={sd:[b for b in shape['B'] if b['b']=='shoe_'+sd] for sd in ('r','l')}
def boxes_at(sd,t,world):
 a,r=app.feet('turn',t,sd,world)
 out=[]
 for b in B[sd]:
  c=a+r.apply(m.vec(b['c'])-P['shoe_'+sd]);R=(r*m.rot(b.get('r',[0,0,0]))).as_matrix();h=m.vec(b['s'])/2
  out.append((b['n'],c,R,h))
 return out
# Precompute exact separating axes/half-projection radii; clearance adds translation only.
def precompute(hz):
 base=[];radius=[];coef=[];labels=[]
 for t in np.unique(np.r_[np.linspace(0,2.50,round(2.50*hz)+1),np.linspace(0,2.50,round(2.50*40)+1)]):
  w=app.travel('turn',t);r=boxes_at('r',t,w);l=boxes_at('l',t,w);q=clearance_basis(t,'l',w)-clearance_basis(t,'r',w)
  for n,a,G,h in r:
   for k,b,H,j in l:
    axes=np.concatenate((G.T,H.T,np.cross(G.T[:,None,:],H.T[None,:,:]).reshape(9,3)),axis=0)
    lens=np.linalg.norm(axes,axis=1);valid=lens>1e-8;axes[valid]/=lens[valid,None];axes[~valid]=0
    base.append(axes@(b-a));rr=np.abs(axes@G)@h+np.abs(axes@H)@j;rr[~valid]=1e6;radius.append(rr);coef.append(axes@q);labels.append((float(t),n,k))
 return np.array(base),np.array(radius),np.array(coef),labels
z,r,k,l=precompute(240);old=(np.abs(z)-r).max(axis=1);j=int(old.argmin())
samples=[]
for radiusD in np.arange(0.,2.025,.025):
 p=np.array([radiusD,0,0,0,0,0,0]);g=(np.abs(z+np.einsum('ijk,k->ij',k,p))-r).max(axis=1);ix=int(g.argmin());samples.append((float(radiusD),float(g[ix]),int((g<0).sum()),l[ix]))
ok=[v for v in samples if v[1]>=.10 and v[2]==0]
assert ok,('Pure Ada radius unavailable within2 D', max(samples,key=lambda v:v[1]))
pick=min(ok,key=lambda v:v[0])
p=np.array([pick[0],0,0,0,0,0,0])
# Recheck value at rounded deterministic radius.
p[0]=round(p[0],3);g=(np.abs(z+np.einsum('ijk,k->ij',k,p))-r).max(axis=1);ix=int(g.argmin())
assert g[ix]>=.08 and (g<0).sum()==0
result={'scope':'Ada pure radius scan all actual shoe meshes @240Hz, direct authored targets, no runtime claim','shapeSHA256':sha(S),'originalMotionSHA256':sha(A),'paramsD':p.tolist(),'pairs':len(g),'minimumNewSignedGapD':float(g[ix]),'minimumNewSignedGapBlocks':float(g[ix])/16,'limitingNew':l[ix],'newIntersectingPairs':int((g<0).sum()),'oldWorstGapBlocks':float(old[j])/16,'oldIntersectingPairs':int((old<0).sum()),'oldWorst':l[j],'scan':samples}
out=D/'turn-clearance-pure-eval.json';assert not out.exists();out.write_text(json.dumps(result,indent=2),'utf8');print(json.dumps({k:v for k,v in result.items() if k!='scan'}),sha(out))
