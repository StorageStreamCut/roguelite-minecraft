"""LAB-003 turn-only clearance optimization on frozen source. No source/candidate mutation."""
from pathlib import Path
import numpy as np,json,hashlib,sys,importlib.util,math
from scipy.optimize import minimize
D=Path(__file__).resolve().parent
S=D.parent/'stage-ruta-r3-diagnostic-b52/inputs/shape-uv.json'
A=D/'motion-r3-diagnostic.json';src=D/'choreograph-turn-adapter.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(A)=='d0d1f48f768452f924f4eee9837c26887a56de8f7cdc7d4b781ec25ba087a16d'
spec=importlib.util.spec_from_file_location('adapter',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
shape=json.loads(S.read_text());app=m.Cobbler(shape);P=app.P
# Parameters D-units: intermediate planted radius R, transient R early/later and L middle plus optional extra lift.
def clearance_basis(t,sd,world):
 u=m.clamp(t/m.CLIPS['turn']);s1=m.ease(u,.12,.37);s2=m.ease(u,.68,.91);sl=m.ease(u,.39,.66)
 # Use original foot yaw and side. Added radial terms constant between step endpoints; transient terms zero on planted intervals.
 yaw=-34*s1-30*s2 if sd=='r' else -64*sl
 side=m.vec([-1,0,0] if sd=='r' else [1,0,0])
 radial=m.ry(world[1]).inv().apply(m.ry(yaw).apply(side))
 up=m.vec([0,1,0]);basis=np.zeros((3,7))
 if sd=='r':
  basis[:,0]=radial*(s1-s2);basis[:,1]=radial*math.sin(math.pi*s1);basis[:,2]=radial*math.sin(math.pi*s2)
  basis[:,4]=up*math.sin(math.pi*s1);basis[:,5]=up*math.sin(math.pi*s2)
 else:
  basis[:,3]=radial*math.sin(math.pi*sl);basis[:,6]=up*math.sin(math.pi*sl)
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
 for t in np.linspace(0,2.25,round(2.25*hz)+1):
  w=app.travel('turn',t);r=boxes_at('r',t,w);l=boxes_at('l',t,w);q=clearance_basis(t,'l',w)-clearance_basis(t,'r',w)
  for n,a,G,h in r:
   for k,b,H,j in l:
    axes=np.concatenate((G.T,H.T,np.cross(G.T[:,None,:],H.T[None,:,:]).reshape(9,3)),axis=0)
    lens=np.linalg.norm(axes,axis=1);valid=lens>1e-8;axes[valid]/=lens[valid,None];axes[~valid]=0
    base.append(axes@(b-a));rr=np.abs(axes@G)@h+np.abs(axes@H)@j;rr[~valid]=1e6;radius.append(rr);coef.append(axes@q);labels.append((float(t),n,k))
 return np.array(base),np.array(radius),np.array(coef),labels

z,r,k,l=precompute(240)
p=np.array([1.46,0.,0.,0.,0.,0.,0.])
g=(np.abs(z+np.einsum('ijk,k->ij',k,p))-r).max(axis=1);i=int(g.argmin());old=(np.abs(z)-r).max(axis=1);j=int(old.argmin())
result={'scope':'B pure deterministic radius direct exact authored foot volume targets, all actual shoe meshes at240Hz, no runtime claim','shapeSHA256':sha(S),'newMotionSHA256':sha(D/'motion-r3-B-turn-clearance.json'),'paramsD':p.tolist(),'pairs':len(g),'minimumNewSignedGapD':float(g[i]),'minimumNewSignedGapBlocks':float(g[i])/16,'limitingNew':l[i],'newIntersectingPairs':int((g<0).sum()),'oldWorstGapBlocks':float(old[j])/16,'oldIntersectingPairs':int((old<0).sum()),'oldWorst':l[j]}
assert g[i]>=.08 and (g<0).sum()==0
o=D/'turn-clearance-pure-eval-B.json';assert not o.exists();o.write_text(json.dumps(result,indent=2),'utf8');print(json.dumps(result),sha(o))
