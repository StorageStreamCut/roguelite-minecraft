"""Ruta R2: a recut from her own R1 rest mesh, using unit-space absolute pivot/box records.
Positive Y up, face north (-Z), 16 units/block. No motion, textures or runtime updates here.
"""
from pathlib import Path
import json, math, sys
D=Path(__file__).resolve().parent
origin=json.loads((D/'base-shape.json').read_text()); N=origin['N']; B=origin['B']; old={k:tuple(v['p']) for k,v in N.items()}
def pi(v):return [round(float(x),5) for x in v]
def put(k,p):N[k]['p']=pi(p)
def add(b,n,c,s,m,r=(0,0,0),sp=None):B.append(dict(n=n,b=b,c=pi(c),s=pi(s),m=m,r=pi(r),sp=sp))
def remake(n,c,s,r=None):
 b=next(q for q in B if q['n']==n);b['c']=pi(c);b['s']=pi(s)
 if r is not None:b['r']=pi(r)
def omit(*names):B[:]=[b for b in B if b['n'] not in names]
def mapped(x,a,b,scale):return [b[i]+(x[i]-a[i])*scale[i] for i in range(3)]
put('pelvis',(0,10.35,0)); put('torso',(0,10.95,0)); put('head',(0,19.9,-.18));
for k in ('face','hair','headwear'):put(k,mapped(old[k],old['head'],N['head']['p'],(1.05,.925,1.055)))
put('belt',(0,11.86,0));put('back',(0,15.95,2.38));
for s,side in ((-1,'r'),(1,'l')):
 for pre,x,y,z in [('upper',5.35,19,-.10),('lower',5.35,15.25,-.10),('grip',5.35,11.75,-.10),('thigh',2.12,10.35,0),('shin',2.12,5.55,0),('shoe',2.12,1.45,0)]:put(pre+'_'+side,(s*x,y,z))
for child,parent in [('shoe_last','grip_l'),('wax_dauber','grip_r')]:put(child,mapped(old[child],old[parent],N[parent]['p'],(1,1,1)))
# Belt-mounted workspace sits over the rear quarter, clear of the arms that actually do the work.
put('belt_pocket',(-3.55,11.88,1.0));put('awl_sheath',(3.12,11.86,1.62))
# Each zone has its own cut; the upper body and legs have deliberately different ratios.
SC={'pelvis':(1.15,.88,1.24),'torso':(1.22,1.08,1.29),'back':(1.19,1.04,1.10),'belt':(1.13,.97,1.215),'head':(1.052,.925,1.055),'hair':(1.05,.925,1.08),'headwear':(1.052,.93,1.06),'face':(1.04,.94,1.05),'belt_pocket':(1,1,1),'awl_sheath':(1,1,1),'shoe_last':(1,1,1),'wax_dauber':(1,1,1)}
for s in ('r','l'):
 SC.update({'thigh_'+s:(1.105,4.8/5.8,1.13),'shin_'+s:(1.10,4.1/5.55,1.11),'shoe_'+s:(1.075,1,1.02),'upper_'+s:(1.095,3.75/3.70,1.14),'lower_'+s:(1.085,3.5/3.68,1.11)})
for b in B:
 k=b['b']; f=SC[k]; b['c']=pi(mapped(b['c'],old[k],N[k]['p'],f));b['s']=pi([v*t for v,t in zip(b['s'],f)]);
# The broad barrel is not a plain chest rectangle. Waist/chest/yoke are distinct volumes,
# and their overlap is intentional internal construction, not a row of floating plates.
remake('madder bodice',(0,15.14,.12),(8.38,6.74,4.78));remake('yoke',(0,18.55,.18),(8.61,1.65,4.93));remake('doublet hem',(0,12.42,.16),(8.42,1.35,4.96));remake('neck',(.02,20.05,-.10),(2.86,1.83,2.98));remake('linen front',(0,18.64,-2.14),(3.48,1.73,.46));remake('indigo waistband',(0,10.91,.16),(7.68,2.2,4.39));
# Diceless net of the apron: an upper bib edge projected forwards, separate lower body,
# asymmetric wrap wing on the tool side, then two flaps articulated at their own hip.
remake('apron bib',(-.36,15.48,-2.46),(5.88,4.63,.67),(-5,0,-2));remake('lower apron seam',(0,13.09,-2.51),(7.44,1.17,.77),(-2,0,0));
add('torso','rolled bib lip',(-.44,17.74,-2.72),(5.81,.38,.72),'boottrim',(-6,0,-2),'rolled_lip')
add('torso','right apron side return',(-3.87,14.18,-1.48),(1.04,3.81,2.44),'apron',(-2,-13,3),'return')
add('torso','left apron welt return',(3.53,13.17,-2.24),(.64,1.72,1.13),'boottrim',(-5,12,-5))
# Collared work blouse: rear collar stand, two differently folded revere pieces in front.
remake('turned collar -1',(-1.35,18.90,-2.08),(2.84,1.03,1.10),(4,-4,-15));remake('turned collar 1',(1.18,18.71,-2.11),(2.53,.81,1.06),(-2,3,18));
add('back','linen collar stand',(0,19.10,2.17),(5.32,.68,.78),'linen',(-5,0,0),'collar')
# Strap runs follow the apron into a belt loop rather than forming an unreachable X ornament.
for s in (-1,1):
 side='r' if s<0 else 'l'
 remake('front harness '+str(s),(s*2.7,17.87,-2.51),(.77,3.26,.42),(0,0,-s*13));remake('harness buckle '+str(s),(s*2.80,18.3,-2.77),(1.00,.64,.31),(0,0,-s*13));
 remake('cross harness '+str(s),(s*1.52,16.08,2.68),(.81,6.6,.38),(0,0,-s*24));
 remake('apron back badge '+side,(s*2.74,12.86,2.58),(1.51,.63,.40));
 add('torso','strap shoulder turn '+side,(s*2.86,19.22,-.13),(.81,.37,4.89),'harness',(0,0,s*2));
remake('neck strap',(0,18.96,2.58),(5.42,.52,.45));remake('rear binding',(0,12.79,2.64),(7.44,.55,.42));
add('back','belt join tab',(0,12.61,2.73),(1.58,1.13,.50),'harness',(0,0,4));
# Hollow squared belt ring with a genuine empty center; no painted counterpart to fight its profile.
for x in (-.58,.58):add('back','rear ring side '+str(x),(x,12.10,3.08),(.24,1.18,.40),'brass');
for y in (11.57,12.62):add('back','rear ring rail '+str(y),(0,y,3.08),(1.39,.24,.40),'brass');
add('back','released strap tail',(.56,10.82,2.79),(.62,2.22,.39),'boottrim',(7,0,24),'harness_tail');
remake('sweat darkened belt',(0,11.85,.06),(8.33,1.03,5.38));remake('brass buckle',(.82,11.91,-2.81),(1.52,1.02,.37));remake('buckle pin',(.83,11.94,-3.02),(.79,.43,.14));remake('guild weave',(-1.83,11.91,-2.69),(2.34,.62,.23));remake('hanging belt tongue',(-.76,11.19,-2.83),(.66,1.56,.40),(0,0,-18));remake('chalk stick',(2.20,12.71,-2.43),(.52,1.49,.50),(0,0,-11));
for s,side in ((-1,'r'),(1,'l')):
 x=s*2.12
 remake('short coat tail '+side,(x,10.15,.19),(3.82,2.0,4.55));remake('rear split panel '+side,(x,9.40,2.32),(3.80,3.15,.64),(5,0,s*2));
 remake('split apron '+side,(x+.04 if s<0 else x+.18,8.85 if s<0 else 9.40,-2.50),(3.73 if s<0 else 3.17,4.29 if s<0 else 3.64,.72),(-5 if s<0 else -3,0,-4 if s<0 else 7));
 remake('welted edge '+side,(x-.03 if s<0 else x+.32,6.82 if s<0 else 7.72,-2.67),(3.68 if s<0 else 3.12,.34,.57),(-6,0,-4 if s<0 else 7));
 remake('shoulder cap '+side,(s*5.31,18.50,.01),(3.37,1.62,4.02),(0,0,-s*3));remake('rolled linen '+side,(s*5.35,14.79,-.08),(3.05,1.55,3.74),(-3,0,s*4));
 add('lower_'+side,'return under cuff '+side,(s*5.35,14.05,.05),(2.77,.44,3.53),'flax',(-3,0,-s*3),'cuff_under');
 remake('toe cap '+side,(x,.78,-2.56),(3.53,.78,1.50),(-3,0,0));remake('instep strap '+side,(x,1.68,-.88),(3.52,.46,1.33),(3,0,s*3));
 # Folding top of right boot is broader than main quarter; left shoe patched in contrasting leather.
 remake('turned cuff '+side,(x,4.34 if s<0 else 4.12,.10),(3.65,.91 if s<0 else .60,3.85),(-3 if s<0 else 4,0,s*2));
add('thigh_r','turned apron edge',(-3.84,8.89,-1.75),(.57,3.60,1.77),'boottrim',(-5,-5,-5),'wing_edge');
add('thigh_l','overlapping apron facing',(.82,10.07,-2.93),(1.15,2.54,.55),'boottrim',(-2,0,-16),'lap_seam');
add('thigh_l','crescent knee bolster',(2.13,6.82,-1.53),(2.91,1.31,.86),'boottrim',(-9,0,4),'kneepad');
# Single large bloom-shaped pouch (gusset, fold-down flap, asymmetric side ears), rather than a
# rectangular drawing on the front apron. It is tucked onto the right hip's back quarter.
remake('wax pocket',(-3.47,10.73,2.51),(2.14,2.24,1.56),(0,-10,7));remake('pouch flap',(-3.63,11.42,3.37),(2.27,.99,.47),(-12,-10,8));remake('pouch stud',(-3.62,11.32,3.61),(.38,.37,.24),(0,-10,0));
add('belt_pocket','pouch gusset',(-4.37,10.78,2.56),(.54,1.82,1.46),'boottrim',(0,0,5),'gusset');add('belt_pocket','waxed thread spool',(-3.29,11.92,2.67),(.96,.75,.70),'flax',(-4,0,-7),'thread');
# Conical rear edge of screwdriver-like awl: a grip and ferrule over a deep leather sheath.
remake('awl sheath',(3.91,10.41,2.12),(.97,2.89,1.27),(1,-7,-13));remake('pearwood awl handle',(4.32,12.19,2.15),(.72,1.19,.82),(1,-7,-13));remake('ferrule',(4.20,11.66,2.14),(.76,.38,.87),(1,-7,-13));
# Brush-side sleeve wears a narrow leather guard; the opposite arm is freer to turn the last.
remake('wrist wrap r',(-5.35,12.85,-.06),(2.43,1.10,2.79),(0,0,-4));
add('lower_r','wrist guard back',(-5.38,13.10,.99),(2.31,1.37,.68),'boottrim',(-5,0,-3),'guard');
# Deliberate wide hair knot on the rear quarter, slanting tails, shorter folded fabric top.
remake('chignon',(.78,23.24,3.55),(3.73,2.32,2.34),(0,-9,6));remake('coil band',(1.19,24.31,3.69),(2.28,.78,1.80),(0,0,-9));
remake('kerchief crown',(-.12,26.24,.08),(7.38,1.05,6.16),(-3,0,-2));remake('woven band',(0,25.69,-.02),(7.54,.98,6.24),(1,0,-3));remake('short tail',(3.57,24.88,2.88),(1.37,1.95,.58),(12,-4,-28));
# Art director return: remove the flat bib panel and rigid horizontal ledge. Re-cut the same
# apron budget as two overlapping hides, narrower and asymmetric at the chest. Edges grow
# apart toward the lower flap; the thin rolled edge lives under the leading suspension strap.
remake('apron bib',(-1.35,15.50,-2.50),(3.36,4.87,.55),(-5,-3,-9))
remake('left apron welt return',(1.18,15.28,-2.62),(3.27,4.65,.54),(-4,4,12))
for patch in B:
 if patch['n']=='left apron welt return':patch['n']='apron crossfall facing';patch['m']='apron';patch['sp']='tapered_facing'
remake('rolled bib lip',(-1.02,17.92,-2.63),(2.81,.27,.39),(-5,-3,-9))
remake('lower apron seam',(.37,13.07,-2.53),(6.37,1.08,.46),(-4,3,7))
for side in (-1,1):
 remake('front harness '+str(side),(side*2.50,17.84,-2.49),(.77,3.55,.40),(0,0,-side*13))
 remake('harness buckle '+str(side),(side*2.63,18.33,-2.74),(.99,.60,.29),(0,0,-side*13))
# QA return on the moving model: the darker bottom of the knee visually detached the
# calf at flexion. Make the inner knitted lining carry through the joint and allow more
# overlap under the existing knee fold. Keep insert, breeches, action/foot pivots distinct.
for x,side in ((-2.12,'r'),(2.12,'l')):
 remake('wool hose '+side,(x,4.59,.05),(3.29,3.54,3.51))
 remake('knee '+side,(x,5.89,.10),(3.51,1.81,3.65))
# Core output (UVs, materials and animation assigned downstream).
assert len(set(e['n'] for e in B))==len(B); assert all(e['b'] in N and min(e['s'])>0 for e in B)
(D/'shape.json').write_text(json.dumps({'N':N,'B':B},ensure_ascii=False,indent=1)+'\n');print(len(B),'cuboids;',len(N),'nodes;','saved',D/'shape.json')
