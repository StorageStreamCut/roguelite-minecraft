"""Ivo R2, chimney sweep: wiry young worker, heavy jacket, compact radial spring brush.
D absolute axes, 16u/block +Y up, north -Z. Rest N/B only; no runtime edit."""
from pathlib import Path
import math,json
from scipy.spatial.transform import Rotation as RR
from numpy import array
D=Path(__file__).parent.resolve()
orig=json.loads((D/'base-shape.json').read_text()); N=orig['N']; B=orig['B']; old={k:tuple(v['p']) for k,v in N.items()}
def v(v):return [round(float(x),6) for x in v]
def put(k,p):N[k]['p']=list(p)
def add(b,n,c,s,m,r=(0,0,0),sp=None):B.append(dict(n=n,b=b,c=v(c),s=v(s),m=m,r=v(r),sp=sp))
def remake(n,c,s,r=None,m=None,sp=None):
 b=next(q for q in B if q['n']==n);b['c']=v(c);b['s']=v(s)
 if r is not None:b['r']=v(r)
 if m is not None:b['m']=m
 if sp is not None:b['sp']=sp
def edge(panel,n,w_extra,h,depth,side=1,raise_by=.10,m='hide',sp='hem'):
 p=next(x for x in B if x['n']==panel);w,H,d=p['s'];normal=side*(d/2-depth*.25)
 c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-H/2+raise_by,normal]);add(p['b'],n,c,(w+w_extra,h,depth),m,p['r'],sp)
def seggeom(a,b,w,d):
 delta=array(b)-array(a);dx,dy,dz=delta;h=float(math.sqrt(sum(delta**2)));return (array(a)+array(b))/2,(w,h,d),(math.degrees(math.asin(dz/h)),0,math.degrees(math.atan2(-dx,dy)))
def seg_existing(n,a,b,w,d,mat=None,sp=None):
 c,s,r=seggeom(a,b,w,d);remake(n,c,s,r,m=mat,sp=sp)
def seg_new(b,n,a,q,w,d,m,sp=None):
 c,s,r=seggeom(a,q,w,d);add(b,n,c,s,m,r,sp)
# New pelvis is real parent for both hips & jacket; all other source rig names retained.
N['pelvis']={'parent':'root','p':[0,11.75,0]};N['torso']['parent']='pelvis';put('torso',(0,12.05,0));put('head',(0,23.5,0));put('cap',(0,28.65,0));put('hair',(0,28.36,0));put('belt',(0,13.2,0));put('back',(0,19.1,3.55));put('coat',(0,17.4,0));put('scarf',(0,22.45,0));put('rodcase',(0,17.7,2.85))
for sign,sid in ((-1,'r'),(1,'l')):
 N['thigh_'+sid]['parent']='pelvis'
 for k,x,y,z in [('thigh',1.83,11.75,0),('shin',1.83,6.05,0),('shoe',1.83,1.62,-.13),('upper',4.85,22.30,0),('lower',4.85,16.60,0),('grip',4.85,11.90,-.40)]:put(k+'_'+sid,(sign*x,y,z))
put('flue_brush',(-4.85,11.90,-1.78))
N={'root':N['root'],'pelvis':N['pelvis'],**{k:x for k,x in N.items() if k not in ('root','pelvis')}}
sc={'torso':(.94,1.12,1.04),'head':(.972,1.10,1.04),'cap':(.98,1,1.025),'hair':(.98,1.05,1.025),'belt':(.96,1.02,1.05),'back':(1,1,1),'coat':(.96,1.06,1.08),'scarf':(.99,.97,1.04),'rodcase':(1,1,1),'flue_brush':(1,1,1)}
for side in ('r','l'):
 sc.update({'thigh_'+side:(.96,5.7/6.018,.97),'shin_'+side:(1.,4.43/4.162,1.02),'shoe_'+side:(1,1,1),'upper_'+side:(1.04,5.70/4.60,1.07),'lower_'+side:(1.06,4.70/3.5,1.04)})
for b in B:
 k=b['b']; f=sc.get(k,(1,1,1));b['c']=v([N[k]['p'][i]+(b['c'][i]-old[k][i])*f[i] for i in range(3)]);b['s']=v([a*c for a,c in zip(b['s'],f)])
# Long reinforced coat, dark slate-blue chest and narrow waist. Distinct from Vesna's
# heavy V-shaped forge apron: double-breasted practical jacket, elbow gussets and climbing ties.
remake('twill waist',(0,16.43,.08),(6.44,8.52,4.35),sp='twill')
remake('shoulder yoke',(0,20.38,.11),(7.56,4.28,5.06),sp='yoke')
add('torso','work jacket lower lining',(0,13.49,.12),(6.48,2.79,4.66),'ink',(0,0,0),'coat_waist')
add('pelvis','hip inner jacket gusset',(0,12.20,.12),(6.24,2.31,4.18),'ink',(0,0,0),'coat_waist')
for sign,side in ((-1,'r'),(1,'l')):
 add('coat','storm side overlap '+side,(sign*3.23,17.54,.21),(.90,6.53,4.62),'dusk',(0,0,sign*4),'coat_side')
 add('coat','tapered waist side facing '+side,(sign*3.13,15.10,-1.73),(.56,3.69,1.50),'azure',(0,sign*7,sign*4),'seam')
 add('coat','rear elbow-side seam '+side,(sign*3.19,17.48,2.30),(.49,6.93,.36),'ash',(0,0,sign*3),'repair')
 add('torso','shoulder overlayer '+side,(sign*2.35,22.14,.11),(3.36,1.38,5.08),'dusk',(0,0,sign*4),'yoke')
remake('neck',(0,23.01,.04),(3.33,1.82,3.04),sp='neck')
remake('storm lapel right',(-1.68,20.32,-2.62),(2.81,3.57,.65),(-4,-2,-10),sp='storm_lapel')
remake('storm lapel left',(1.66,20.14,-2.62),(2.67,4.10,.64),(-3,4,13),sp='storm_lapel')
add('coat','storm right lapel turn',(-2.44,18.54,-2.77),(1.20,1.94,.44),'dusk',(-5,0,-13),'storm_lapel')
remake('waistcoat fly',(-.34,16.51,-2.34),(.57,5.34,.40),(0,0,2),sp='seam')
for i in range(4):remake('copper toggle '+str(i),(.02,18.42-i*1.35,-2.66),(.69,.37,.31),(0,0,3),sp='toggle')
# Climbing belt and actual side case. Satchel is tucked back enough not to intercept left
# glove on the gait, with rolled flap, side gusset, visible rivet and hanger.
remake('wide climbing belt',(0,13.23,.03),(6.68,1.21,4.87),sp='belt')
remake('antique brass buckle',(.45,13.23,-2.58),(1.40,.89,.35),sp='buckle')
add('belt','buckle black inset',(.45,13.23,-2.80),(.81,.43,.13),'sable',(0,0,0),'buckle')
remake('tool satchel',(2.93,11.60,1.25),(1.89,3.05,2.35),(0,-7,-5),sp='satchel')
remake('pouch gusset',(3.06,12.47,-.00),(1.99,1.15,.42),(-7,-7,-5),sp='satchel_flap')
remake('pouch pin',(3.10,12.22,-.27),(.40,.39,.19),sp='pin')
add('belt','pouch gusset outside fold',(3.79,11.62,1.25),(.44,2.58,2.04),'oak',(0,-7,-5),'satchel')
add('belt','pouch belt hook',(3.05,13.21,1.50),(.69,1.20,.47),'hide',(0,0,-5),'belt')
remake('habitually folded wiping rag',(2.85,10.06,-.55),(1.56,1.84,.42),(0,4,-7),sp='rag')
# Rod sling leaves left shoulder and hand free for sight. Broad diagonal across the chest
# actually returns over the right shoulder and hooks around the rear tapered leather case.
remake('shoulder strap at chest',(.01,17.58,-2.84),(.88,10.39,.40),(0,0,29),sp='strap')
remake('strap keeper',(-1.22,19.75,-3.07),(1.19,.56,.27),(0,0,29),sp='buckle')
remake('back retaining strap',(.15,17.70,2.70),(.93,9.79,.43),(0,0,-29),sp='strap')
add('coat','shoulder sling overhead return',(-2.47,22.38,.07),(.92,.44,5.25),'hide',(0,0,-5),'strap')
add('coat','rod sling stabilizing belt link',(2.60,13.95,1.31),(.73,2.75,.65),'oak',(0,0,8),'strap')
add('back','rod sling back slider',(-1.74,18.57,3.24),(.64,3.86,.52),'hide',(0,0,-41),'strap')
# Rust neckerchief shifted up under jaw, true fold/flap, not painted rectangle.
remake('loose neckerchief',(0,22.84,-.07),(5.80,1.33,4.75),(0,0,2),sp='scarf')
remake('neckerchief knot',(-1.72,22.28,-2.42),(1.56,1.27,1.09),(0,0,-13),sp='scarf_knot')
remake('fork of scarf',(-2.07,21.14,-2.71),(1.14,1.92,.47),(-5,0,-19),sp='scarf_fold')
add('scarf','short scarf overlapping tail',(-1.25,21.34,-2.57),(.89,1.58,.44),'rust',(-4,0,11),'scarf_fold')
# Youthful original face, narrow compact asymcap and russet soot-marked hair. A visor of
# real thickness incl reinforced rim and supporting buckle, correct shading/contact marker.
remake('painted face',(0,26.75,-.02),(6.45,6.42,6.02),sp='face')
remake('nose',(-.02,26.28,-3.15),(1.12,1.15,.75),sp='nose')
for s,sd in ((-1,'R'),(1,'L')):
 remake(sd+' ear',(s*3.23,26.61,-.05),(.64,1.52,1.24))
 remake(sd+' sideburn',(s*3.22,27.80,.43),(.55,2.31,1.71),sp='hair')
remake('shaggy nape',(0,27.66,2.83),(6.38,4.01,1.04),sp='hair')
remake('forelock',(-1.84,29.03,-3.04),(2.36,1.14,.66),(0,0,7),sp='forelock')
add('hair','soot-marked temple fringe',(-2.83,28.42,-2.55),(.78,1.60,.95),'beard',(0,0,5),'hair')
add('hair','side turned nape lock',(2.51,26.51,3.09),(1.12,1.30,.65),'curl',(0,0,-9),'hair')
remake('low crown',(-.36,30.12,.46),(7.34,1.55,6.37),(0,0,5),sp='cap_crown')
remake('sloping crown',(-.70,30.97,.65),(5.82,.70,4.83),(0,0,5),sp='cap_crown')
remake('felt band',(-.03,29.63,-.03),(7.02,.68,6.42),sp='cap_band')
remake('soft peak',(.28,29.36,-3.48),(6.76,.49,1.70),(-7,0,0),sp='peak')
add('cap','cap turned peak lip',(.29,29.10,-4.01),(6.49,.22,.59),'hide',(-7,0,0),'peak')
remake('crown button',(-.70,31.43,.70),(.71,.21,.65),sp='button')
remake('cap repair stitch',(3.16,30.15,.32),(.24,.63,2.36),(0,0,4),sp='repair')
add('cap','back cap sewn overlap',(-.26,29.74,3.52),(6.25,.68,.37),'ink',(0,0,4),'cap_band')
# Long wiry arms, compact lower legs. Thick jacket elbow folds are separately articulated
# and wrist cuff ends above hand. Glove meshes follow grip instead of forearm.
for sign,side in ((-1,'r'),(1,'l')):
 x=sign*4.85; X=sign*1.83;u='upper_'+side;low='lower_'+side;g='grip_'+side;t='thigh_'+side;sh='shin_'+side;fo='shoe_'+side
 remake('coat sleeve '+side,(x,19.37,.04),(2.97,5.13,3.75),sp='sleeve')
 remake('sleeve head '+side,(x,21.52,.05),(3.34,1.70,4.16),(0,0,-sign*3),sp='yoke')
 remake('seamed elbow '+side,(x,17.18,.27),(3.12,1.15,3.71),sp='elbow_gusset')
 add(u,'elbow repair patch '+side,(x+sign*.20,17.76,1.78),(2.11,1.45,.36),'azure',(-3,0,-sign*5),'repair')
 remake('undersleeve '+side,(x,14.74,-.03),(2.65,3.47,2.98),sp='undersleeve')
 remake('cuff '+side,(x,13.39,-.10),(2.86,.79,3.10),sp='cuff')
 add(low,'outer cuff folded layer '+side,(x,13.76,.04),(2.76,.54,3.22),'ash',(0,0,sign*3),'cuff')
 # Climbing glove padding remains fixed to actual palm, not the long forearm.
 remake('fingerless gauntlet '+side,(x,11.99,-.29),(2.52,1.89,2.74),sp='glove')
 remake('knuckle edge '+side,(x,11.39,-.71),(2.27,.64,1.95),sp='knuckle')
 remake('thumb patch '+side,(x-sign*1.05,11.99,-.93),(.65,1.07,1.25),(0,0,sign*4),sp='thumb')
 for b in B:
  if b['n'] in ('fingerless gauntlet '+side,'knuckle edge '+side,'thumb patch '+side):b['b']=g
 add(g,'gripping fingers '+side,(x-sign*.13,11.86,-1.55),(1.25,.98,.58),'hide',(0,0,sign*3),'fingers')
 add(g,'gauntlet back pad '+side,(x,12.20,1.04),(1.93,.76,.31),'sable',(0,0,sign*3),'glove')
 # Old sole surfaces exact, narrow hips compact trouser, covered knee and truly layered boot upper.
 remake('breeches '+side,(X,9.16,.14),(3.30,5.35,3.64),sp='trouser')
 remake('coat tail '+side,(X,11.05,2.01),(3.08,2.60,.61),(0,0,sign*4),sp='coat_tail')
 if side=='r':
  add(t,'long rear working seam',(X-.12,10.05,2.14),(.60,4.15,.46),'ash',(0,0,-3),'repair')
  add(t,'rear coat short hem',(X,9.77,2.14),(3.12,.38,.63),'dusk',(0,0,-4),'hem')
 remake('cuff gusset '+side,(X,7.35,.03),(3.48,1.72,3.77),sp='gusset')
 remake('hose '+side,(X,4.15,.06),(3.01,5.27,3.07),sp='hose')
 remake('leather knee '+side,(X,6.12,-1.58),(2.91,1.40,.56),sp='repair')
 remake('boot shaft '+side,(X,3.54,.04),(3.30,3.92,3.46),sp='boot')
 remake('rolled boot top '+side,(X,5.31,.04),(3.53,.76,3.67),sp='boot_cuff')
 remake('boot fastening '+side,(X+1.66*sign,4.20,-.08),(.30,.63,1.13),sp='buckle')
 add(sh,'boot fastening lower strap '+side,(X,4.20,.04),(3.41,.56,3.56),'russet',(0,0,0),'boot_strap')
 add(sh,'boot ankle keeper strap '+side,(X,2.59,.18),(3.42,.51,3.63),'sable',(0,0,0),'boot_strap')
 add(sh,'boot back pull strap '+side,(X,4.30,1.72),(.72,1.63,.40),'hide',(0,0,sign*3),'boot_strap')
 # Extra welt lip and stitched heel layer located strictly above original sole bottom.
 add(fo,'boot welt split seam '+side,(X,.61,-.60),(3.59,.26,4.86),'russet',(0,0,0),'boot_welt')
 add(fo,'heel stacked upper layer '+side,(X,.67,1.19),(3.30,.41,1.18),'sable',(0,0,0),'heel')
 add(fo,'toe cap front stitch '+side,(X,.93,-2.11),(3.35,.34,.64),'sable',(0,0,0),'boot_repair')
# Three disassembled chimney rods in a genuine sloping leather quiver, moved behind
# right shoulder (opposite left sight arm). All ferrules on their rod axes, separate lengths.
rodends=[((.86,12.06,3.60),(-4.43,31.62,6.44)),((1.55,12.03,4.17),(-5.23,33.11,6.86)),((2.21,12.20,3.78),(-3.78,30.65,6.22))]
for j,(a,b) in enumerate(rodends):
 a=array(a);b=array(b);axis=(b-a)/math.sqrt(sum((b-a)**2))
 seg_existing('bound ash rod '+str(j),a,b,.58,.56,'oak','rod')
 seg_existing('threaded ferrule '+str(j),b-axis*.82,b,.73,.68,'brass','threaded_ferrule')
 seg_new('rodcase','rod mid coupling '+str(j),a+axis*4.15,a+axis*4.71,.69,.65,'iron','threaded_ferrule')
qa=array((1.54,12.33,3.62));qb=array((-.86,20.02,4.69));c,s,r=seggeom(qa,qb,3.58,2.36)
remake('rod quiver',c,s,r,sp='rodcase')
axis=(qb-qa)/math.sqrt(sum((qb-qa)**2))
for n,p,size in [('dulled top hoop',qb-axis*.26,(3.75,.62,2.50)),('case bottom',qa+axis*.18,(3.73,.67,2.41))]:remake(n,p,size,r,sp='quiver_hoop')
for i,pos in enumerate((2.15,5.25)):
 pp=qa+axis*pos;remake('registered flue tag',pp+array([.10,.14,1.33]),(1.34,1.79,.20),r,sp='tag') if i==1 else None
 add('rodcase','quiver leather retaining belt '+str(i),pp,(3.67,.66,2.51),'hide',r,'quiver_hoop')
 add('rodcase','quiver retaining clasp '+str(i),pp+array([0,0,1.30]),(1.16,.65,.31),'brass',r,'buckle')
add('back','quiver shoulder hook',(-.95,20.42,3.56),(1.05,1.52,.61),'hide',(0,0,12),'strap')
add('back','quiver hip saddle link',(1.52,13.02,3.0),(2.25,.70,.79),'hide',(0,0,13),'strap')
# Compact functional radial flue brush, not floor broom and not decorative magic. Actual
# oiled staff extends above and below grip with aligned ferrule/socket and central spring hub.
x=-4.85;z=-1.78
seg_existing('oiled handle',(x,5.14,z),(x,12.65,z),.71,.70,'oak','brush_handle')
add('flue_brush','brush shaft grip wrap',(x,11.89,z),(.79,1.42,.79),'hide',(0,0,0),'brush_handle')
add('flue_brush','brush grip butt cap',(x,12.66,z),(.81,.31,.79),'brass',(0,0,0),'brush_lock')
remake('ferrule',(x,5.17,z),(1.05,1.15,1.08),sp='brush_lock')
add('flue_brush','brush tightening screw collar',(x,4.76,z),(1.26,.40,1.22),'brass',(0,0,0),'brush_lock')
remake('brush spine',(x,4.30,z),(.96,1.68,.96),sp='brush_spine')
add('flue_brush','brush lower spring hub',(x,3.48,z),(1.16,.34,1.16),'iron',(0,0,0),'brush_spine')
# Retain 39 original spring tine names: different radial length across three ring rows.
# One existing tine is attached at its actual root to the spring_test bone, plus just one
# curved terminal continuation. Motion drives it down around local Z at small amplitude.
N['spring_test']={'parent':'flue_brush','p':[x+.43,4.30,z]}
for ring,y,R in ((0,4.64,2.16),(1,4.30,2.43),(2,3.91,2.11)):
 for k in range(13):
  q=2*math.pi*k/13+(ring-1)*.25;cx=math.cos(q);cz=math.sin(q)
  radius=R+(.09 if (k+ring)%3==0 else -.06 if k%4==0 else 0)
  a=array((x+.43*cx,y,z+.43*cz));tipy=y-.34-.13*(k%2);b=array((x+radius*cx,tipy,z+radius*cz))
  name='spring tine '+str(ring)+'.'+str(k)
  seg_existing(name,a,b,.30 if ring==1 else .27,.33,'steel' if (k+ring)%3==0 else 'oil','spring_tine')
  if ring==1 and k==0:
   p=next(z0 for z0 in B if z0['n']==name);p['b']='spring_test'
   seg_new('spring_test','spring_test curved wire tip',b,b+array([.25,-.04,.07]),.27,.30,'steel','spring_tip')
# A few visibly bent short terminal curls on the outer circumference (not more primitives
# substituting for quality). These base endpoints already exist on their particular ring.
for k in (3,7,10):
 q=2*math.pi*k/13;R=2.43+(.09 if (k+1)%3==0 else -.06 if k%4==0 else 0);b=array((x+R*math.cos(q),4.30-.34-.13*(k%2),z+R*math.sin(q)))
 seg_new('flue_brush','curved outer spring end '+str(k),b,b+array([.22*math.cos(q),.09,.22*math.sin(q)]),.27,.28,'steel','spring_tip')
# AD / motion return: move actual rust scarf tabs onto clothing surface, not a painted
# imitation. Fan rod ends clearly apart and move the entire existing quiver 0.45u back,
# preserving its three lower entries and local attachment hoop geometry. Extend existing
# support links, trim hidden hip gusset rear to free walking movement.
for name,delta in [('neckerchief knot',-.44),('fork of scarf',-.57),('short scarf overlapping tail',-.63)]:
 p=next(x for x in B if x['n']==name);p['c'][2]+=delta
rodends=[((.86,12.06,3.60),(-4.42,32.45,6.44)),((1.55,12.03,4.17),(-6.01,33.42,6.86)),((2.21,12.20,3.78),(-3.17,31.80,6.22))]
for j,(a,b) in enumerate(rodends):
 a=array(a);b=array(b);axis=(b-a)/math.sqrt(sum((b-a)**2))
 seg_existing('bound ash rod '+str(j),a,b,.58,.56,'oak','rod')
 seg_existing('threaded ferrule '+str(j),b-axis*.82,b,.73,.68,'brass','threaded_ferrule')
 seg_existing('rod mid coupling '+str(j),a+axis*4.15,a+axis*4.71,.69,.65,'iron','threaded_ferrule')
for p in B:
 if p['b']=='rodcase':p['c'][2]+= .45
remake('rod sling back slider',(-1.74,18.57,3.48),(.64,3.86,.94),(0,0,-41))
remake('quiver shoulder hook',(-.95,20.42,3.83),(1.05,1.52,1.00),(0,0,12))
remake('quiver hip saddle link',(1.52,13.02,3.29),(2.25,.70,1.13),(0,0,13))
remake('hip inner jacket gusset',(0,12.20,.12),(6.24,2.31,3.62))
# Butt end alone shortened to clear cuff while retaining grasp centre and full working radius.
seg_existing('oiled handle',(x,5.14,z),(x,12.18,z),.71,.70,'oak','brush_handle')
remake('brush shaft grip wrap',(x,11.89,z),(.79,.78,.79))
remake('brush grip butt cap',(x,12.155,z),(.81,.25,.79))
assert len(set(e['n'] for e in B))==len(B);assert all(e['b'] in N and min(e['s'])>0 for e in B)
(D/'shape.json').write_text(json.dumps({'N':N,'B':B},indent=1)+'\n');print(len(B),'cuboids;',len(N),'nodes')
