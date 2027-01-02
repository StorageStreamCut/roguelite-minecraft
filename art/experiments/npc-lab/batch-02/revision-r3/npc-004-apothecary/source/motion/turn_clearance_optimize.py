"""LAB-004 turn-only clearance optimization on frozen source. No source/candidate mutation."""
from pathlib import Path
import numpy as np,json,hashlib,sys,importlib.util,math
from scipy.optimize import minimize
D=Path(__file__).resolve().parent
S=D.parent.parent/'marek-R2-native-baseline-20270102/git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-004-apothecary/inputs/shape-uv.json'
A=D/'motion-r2-original.json';src=D/'choreograph-r2-exact.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(A)=='eca6af48e9c2544846d7304fa23abfe46821e50818e8a7de31e97b2f671fc18e'
spec=importlib.util.spec_from_file_location('adapter',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
shape=json.loads(S.read_text());app=m.Apothecary(shape);P=app.P
# Parameters D-units: intermediate planted radius R, transient R early/later and L middle plus optional extra lift.
def clearance_basis(t,sd,world):
 u=m.clamp(t/m.CLIPS['turn']);s1=m.ease(u,.12,.37);s2=m.ease(u,.68,.91);sr=m.ease(u,.39,.66)
 yaw=37*s1+36*s2 if sd=='l' else 73*sr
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
 for t in np.linspace(0,2.15,round(2.15*hz)+1):
  w=app.travel('turn',t);r=boxes_at('r',t,w);l=boxes_at('l',t,w);q=clearance_basis(t,'l',w)-clearance_basis(t,'r',w)
  for n,a,G,h in r:
   for k,b,H,j in l:
    axes=np.concatenate((G.T,H.T,np.cross(G.T[:,None,:],H.T[None,:,:]).reshape(9,3)),axis=0)
    lens=np.linalg.norm(axes,axis=1);valid=lens>1e-8;axes[valid]/=lens[valid,None];axes[~valid]=0
    base.append(axes@(b-a));rr=np.abs(axes@G)@h+np.abs(axes@H)@j;rr[~valid]=1e6;radius.append(rr);coef.append(axes@q);labels.append((float(t),n,k))
 return np.array(base),np.array(radius),np.array(coef),labels
z,r,k,l=precompute(120)
# Use all actual shoe meshes, including welt, soles, heel, straps, buckle. 0.08 D=0.005 block positive clearance bound.
def evaluate(p,detail=False,data=(z,r,k,l)):
 a,b,c,n=data
 g=(np.abs(a+np.einsum('ijk,k->ij',c,p))-b).max(axis=1);i=int(g.argmin());return (float(g[i]),n[i],int((g<0).sum())) if detail else float(g[i])
margin=.08
bounds=[(0,3.0), (0,1.8),(0,1.8),(0,1.8), (0,.25),(0,.25),(0,.25)]
weights=np.array([1.,1.15,1.15,1.15,4.,4.,4.])
tests=[]
for initial in ([1.4,.15,.15,.4,0,0,0],[2.0,.25,.25,.6,0,0,0],[1.3,.6,.6,.6,0,0,0],[2.4,.7,.7,.7,.1,.1,.1]):
 res=minimize(lambda p:float(np.sum(weights*p*p)),np.array(initial),method='COBYLA',constraints=[{'type':'ineq','fun':lambda p:evaluate(p)-margin}],bounds=bounds,options={'maxiter':420,'catol':.002,'rhobeg':.2,'tol':.001})
 p=np.maximum(0,np.minimum([v[1] for v in bounds],res.x));g=evaluate(p,True);tests.append(dict(params=p.tolist(),gapD=g[0],limiting=g[1],intersectionPairs=g[2],weightedCost=float(np.sum(weights*p*p)),success=bool(res.success),message=str(res.message)));print(tests[-1],flush=True)
ok=[x for x in tests if x['gapD']>=margin-.002]
assert ok,tests
q=min(ok,key=lambda x:x['weightedCost']);p=np.array(q['params'])
# Fine 240Hz check; optimize once more if interpolation density misses narrow clearance.
fine=precompute(240);f=evaluate(p,True,fine)
if f[0]<margin-.002:
 res=minimize(lambda p:float(np.sum(weights*p*p)),p,method='COBYLA',constraints=[{'type':'ineq','fun':lambda p:evaluate(p,False,fine)-margin}],bounds=bounds,options={'maxiter':350,'catol':.002,'rhobeg':.1,'tol':.001})
 p=np.maximum(0,np.minimum([v[1] for v in bounds],res.x));f=evaluate(p,True,fine)
assert f[0]>=margin-.002 and f[2]==0,(p,f)
result={'scope':'Marek separate candidate source-only optimization, all actual shoe geometry, planted anchors conditioned on original 3-step intervals and identical endpoint stance/yaw. No runtime/owner claim.','originalMotionSHA256':sha(A),'shapeUVSHA256':sha(S),'adapterSha256':sha(src),'originalMinimumGapD':evaluate(np.zeros(7),True),'paramsD':p.tolist(),'paramsNames':['lIntermediateRadius','lFirstTransientRadial','lLastTransientRadial','rMiddleTransientRadial','lFirstExtraLift','lLastExtraLift','rMiddleExtraLift'],'testedVariants':tests,'clearanceFine240HzD':f,'targetMinimalPositiveGapD':margin,'maximumLateralCorrectionD':float(max(np.linalg.norm(clearance_basis(t,s,app.travel('turn',t))@p) for t in np.linspace(0,2.15,541) for s in ('r','l')))}
out=D/'turn-clearance-optimization.json';assert not out.exists();out.write_text(json.dumps(result,indent=2),'utf8');print(json.dumps(result))
