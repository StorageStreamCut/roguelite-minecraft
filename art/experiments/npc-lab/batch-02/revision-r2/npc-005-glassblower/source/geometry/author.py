"""Vesna R2: strong shoulders, narrow waist, offset heavy burn-hide apron, real glass pipe.
D axes 16u/block +Y up, front -Z. N/B contract, no changes to source R1 or runtime."""
from pathlib import Path
import math,json
from scipy.spatial.transform import Rotation as RR
from numpy import array
D=Path(__file__).parent.resolve()
orig=json.loads((D/'base-shape.json').read_text()); N=orig['N']; B=orig['B']; old={k:tuple(v['p']) for k,v in N.items()}
def v(v):return [round(float(x),5) for x in v]
def put(k,p):N[k]['p']=list(p)
def add(b,n,c,s,m,r=(0,0,0),sp=None):B.append(dict(n=n,b=b,c=v(c),s=v(s),m=m,r=v(r),sp=sp))
def remake(n,c,s,r=None,m=None,sp=None):
 b=next(q for q in B if q['n']==n);b['c']=v(c);b['s']=v(s)
 if r is not None:b['r']=v(r)
 if m is not None:b['m']=m
 if sp is not None:b['sp']=sp
def label(b,n):
 xs=[q for q in B if q['b']==b and (q['n']==n or q['n']==b+' '+n)]
 assert len(xs)==1,(b,n,[x['n'] for x in xs]);return xs[0]['n']
def edge(panel,n,w_extra,h,depth,side=1,raise_by=.10,m='hide',sp='hem'):
 p=next(x for x in B if x['n']==panel);w,H,d=p['s'];normal=side*(d/2-depth*.25)
 c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-H/2+raise_by,normal]);add(p['b'],n,c,(w+w_extra,h,depth),m,p['r'],sp)
def omit(*ns):B[:]=[b for b in B if b['n'] not in ns]
put('pelvis',(0,12.55,0));put('torso',(0,13.2,0));put('head',(0,22.9,0));put('belt',(0,14.2,0));put('back',(0,19.1,2.4))
for sign,sid in ((-1,'r'),(1,'l')):
 for k,x,y,z in [('thigh',1.95,12.55,0),('shin',1.95,6.65,0),('shoe',1.95,1.35,0),('upper',5.46,22.0,0),('lower',5.46,17.5,0),('grip',5.46,12.55,-.10)]:put(k+'_'+sid,(sign*x,y,z))
put('vessel',(5.46,12.25,-1.72));N['work_pipe']={'parent':'grip_r','p':[-5.46,12.52,-1.84]}
sc={'pelvis':(.93,1,.95),'torso':(.94,1.01,1),'belt':(.81,1,.90),'back':(1,1,1),'head':(.99,.97,.972),'vessel':(1,1,1)}
for sid in ('r','l'):
 sc.update({'thigh_'+sid:(1.00,1,.98),'shin_'+sid:(1.0,1,.99),'shoe_'+sid:(1,1,1),'upper_'+sid:(1.085,4.5/4.05,1.04),'lower_'+sid:(1.05,4.95/3.85,1.03)})
for b in B:
 k=b['b']; f=sc.get(k,(1,1,1));b['c']=v([N[k]['p'][i]+(b['c'][i]-old[k][i])*f[i] for i in range(3)]);b['s']=v([a*c for a,c in zip(b['s'],f)])
# Anatomical V: narrow waist, forward short rib-cage, shaped side pieces that taper down
# under the arm rather than a giant equal-width cylinder. Shoulder mantle is laminated shirt.
remake('corded_workshirt',(0,18.05,.08),(6.83,9.3,4.42))
remake('padded_chest',(0,20.47,.05),(8.82,4.10,5.00))
for s,sid in ((-1,'r'),(1,'l')):
 add('torso','tapered rib seam '+sid,(s*3.47,18.75,.10),(1.39,4.34,4.62),'blue',(0,0,-s*12),'shirt_side')
 add('torso','reinforced shoulder yoke '+sid,(s*2.35,22.08,.12),(4.34,1.31,5.06),'blue',(0,0,s*2),'yoke')
remake('undershirt_neck',(0,22.94,0),(3.36,1.1,2.94))
remake('standing_linen_collar',(0,22.48,-1.93),(3.52,.62,.56))
remake('torso swept_scarf',(-1.48,22.25,-1.98),(3.58,1.02,1.26),(7,0,-11))
remake('swept_scarf',(1.37,22.11,-2.01),(3.15,.88,1.25),(6,0,15))
remake('scarf_knot',(-2.39,21.64,-2.42),(1.29,1.35,1.11),(0,-5,-16))
remake('tuft_of_scarf',(-2.80,20.89,-2.69),(.94,1.60,.55),(-7,0,-19))
remake('copper_scarf_pin',(-2.70,21.71,-3.04),(.53,.58,.24),(0,0,-16))
# The reinforced apron broadens along the heated upper chest but narrows on the waist.
# A real wraparound side return protects one arm against splatter. Unequal edges and
# bias cut; the front is not repeated as identical panels below belt.
remake('flameproof_bib',(-.34,18.97,-2.68),(6.56,5.25,.62),(-3,-2,-3),sp='burn_bib')
add('torso','flameproof waist continuation',(-.05,15.95,-2.53),(5.89,2.83,.56),'apron',(-4,0,5),'burn_waist')
remake('hide_side_crease',(-3.85,18.39,-1.15),(.93,5.50,3.54),(0,-9,-8),sp='hide_return')
add('torso','upper right flame flange',(-3.46,20.60,-2.30),(1.38,2.27,.83),'apron',(-2,-12,-12),'flange')
add('torso','left flame return',(3.29,18.09,-1.72),(.59,4.41,2.22),'apron',(-4,7,10),'hide_return')
add('torso','burn bib leather seam',(-.12,16.76,-2.83),(5.60,.39,.39),'hide',(-4,0,5),'burn_seam')
add('torso','right apron suspension',(-2.65,21.89,-2.58),(.80,2.70,.47),'strap',(0,0,-5),'suspension')
add('torso','left apron suspension',(2.62,21.81,-2.51),(.72,2.45,.42),'strap',(0,0,9),'suspension')
for n,x,y,z in [('torso heavy_bib_rivet',-2.67,21.20,-2.91),('torso heavy_bib_rivet 2',-.24,21.25,-3.08),('heavy_bib_rivet',2.52,20.95,-2.88)]:remake(n,(x,y,z),(.32,.33,.23),sp='rivet')
remake('cross_body_lanyard',(.83,19.22,-2.98),(.82,6.29,.40),(0,0,-31),sp='strap')
add('torso','lanyard shoulder turnover',(2.64,22.38,.03),(.79,.34,4.83),'strap',(0,0,5),'strap')
add('torso','lanyard clasp',(1.52,20.44,-3.19),(.99,.75,.27),'brass',(0,0,-31),'clasp')
remake('tailored_waist_gusset',(0,12.91,.10),(6.88,2.75,4.54))
# Thicker waist band, asym tools to rear quarter instead of blocking the hands.
remake('wide_belt',(0,14.34,.04),(7.13,1.14,4.83),sp='belt')
remake('spare_chalk_pouch',(-3.03,13.20,2.07),(1.89,2.65,1.95),(0,-8,-6),sp='pouch')
remake('pouch_flap',(-3.09,14.28,2.07),(2.12,.73,2.24),(0,-8,-6),sp='pouch_flap')
add('belt','chalk pouch side gusset',(-3.84,13.18,2.11),(.37,2.27,1.68),'hide',(0,-8,-6),'gusset')
add('belt','chalk keeper tab',(-3.14,14.10,3.15),(.53,1.26,.26),'strap',(0,0,-5),'strap')
add('belt','chalk pouch rivet',(-3.15,13.82,3.26),(.30,.34,.19),'brass',(0,0,0),'rivet')
for n,x in [('belt square_clasp_side',-.63),('square_clasp_side',.63)]:remake(n,(x-.28,14.31,-2.63),(.25,1.0,.38))
for n,y in [('belt square_clasp_bar',13.79),('square_clasp_bar',14.82)]:remake(n,(-.28,y,-2.63),(1.51,.25,.38))
# Back pack: tool carrier with actual slim mouth and foot ferrule. Long shafts do not
# intersect the rear of the head; rear angled strap wraps over right shoulder and round hip.
def rod(n,c,length,rz):remake(n,c,(.46,length,.46),(0,0,rz))
rod('blowpipe',(-4.38,19.92,3.98),17.82,14)
rod('punty_rod',(-3.30,19.30,4.41),15.28,14)
for n,shaft,L in [('back mouthpiece','blowpipe',17.82),('mouthpiece','punty_rod',15.28)]:
 a=next(b for b in B if b['n']==shaft);cc=array(a['c'])+RR.from_euler('xyz',a['r'],degrees=True).apply([0,L/2-.06,0]);remake(n,cc,(.67,1.12,.67),a['r'])
remake('pipe_quiver',(-2.91,15.77,4.22),(2.44,8.35,1.88),(0,0,14),sp='quiver')
p=next(x for x in B if x['n']=='pipe_quiver');q=array(p['c']);rot=RR.from_euler('xyz',p['r'],degrees=True)
for n,y,s in [('quiver_lip',p['s'][1]/2-.26,(2.57,.61,2.06)),('quiver_cap',-p['s'][1]/2+.26,(2.57,.68,2.05))]:remake(n,q+rot.apply([0,y,0]),s,p['r'])
add('back','quiver leather saddle',q+rot.apply([0,2.1,1.0]),(2.55,.65,.34),'strap',p['r'],'quiver_band')
add('back','quiver lower keeper',q+rot.apply([0,-2.55,.98]),(2.50,.58,.36),'strap',p['r'],'quiver_band')
add('back','quiver real shoulder loop',(-3.58,19.69,3.05),(1.02,1.7,.53),'strap',(0,0,14),'strap')
remake('crossing_cinch',(.88,18.50,2.6),(.88,8.21,.41),(0,0,-31),sp='back_harness')
add('back','quiver diagonal linking strap',(-1.27,15.36,3.01),(.65,3.01,.57),'strap',(-14,0,-48),'strap')
add('back','quiver keeper belt rail',(-1.94,14.9,2.8),(2.16,.54,.56),'strap',(0,0,14),'strap')
add('back','quiver ring horizontal',(-2.95,18.20,5.22),(1.32,.27,.39),'brass',(0,0,14),'quiver_ring')
# Athletic arms and asymmetrically thick right working glove. Preserve hand centres
# as true rigid loops around tool, mount all palm/thumb/finger pieces to the grip.
for sign,sid in ((-1,'r'),(1,'l')):
 x=sign*5.46; u='upper_'+sid;l='lower_'+sid;g='grip_'+sid
 remake(label(u,'rolled_work_sleeve'),(x,20.0,0),(3.54 if sign<0 else 3.40,4.33,4.01),sp='sleeve')
 add(u,'shoulder shaping '+sid,(x+sign*.09,21.60,.09),(3.81,1.46,4.12),'blue',(0,0,-sign*5),'shoulder')
 remake(label(u,'rolled_linen_cuff'),(x,18.00,.03),(3.63 if sign<0 else 3.42,1.28,4.04),sp='cuff')
 remake(label(u,'seam_on_cuff'),(x,17.71,-2.07),(3.02,.29,.12))
 if sid=='r':
  remake(label(l,'forearm'),(x,15.20,.02),(2.43,4.50,2.84))
  remake('kiln_gauntlet',(x,15.00,.04),(3.02,4.42,3.22),sp='gauntlet')
  remake('lower_r gauntlet_binding',(x,13.24,-.02),(3.14,.44,3.40),sp='gauntlet_band')
  remake('gauntlet_binding',(x,16.88,-.02),(3.21,.56,3.43),sp='gauntlet_band')
  add(l,'gauntlet wrist flange',(x,13.16,.07),(3.32,.59,3.59),'hide',(0,0,0),'gauntlet_flange')
  add(l,'gauntlet reinforced outer guard',(x-.24,15.10,1.55),(2.58,3.48,.57),'hide',(0,0,-3),'gauntlet_guard')
  add(l,'gauntlet brass stud',(x-.21,16.43,1.89),(.39,.39,.24),'brass',(0,0,0),'rivet')
 else:
  remake(label(l,'forearm'),(x,15.24,.0),(2.39,4.5,2.79))
  remake('cloth_wrap',(x,13.89,-.03),(2.68,1.11,2.96),(0,0,4),sp='wrap')
 c=(x,12.30,-.20);remake(label(l,'hand'),c,(2.49 if sid=='r' else 2.45,1.76,2.60))
 remake(label(l,'thumb'),(x-sign*.99,12.42,-.95),(.71,1.12,1.27),(2,0,sign*4))
 for b in B:
  if b['b']==l and (b['n'].endswith(' hand') or b['n']=='hand' or b['n'].endswith(' thumb') or b['n']=='thumb'):b['b']=g
 if sid=='r':
  add(g,'closed glove gripping fingers',(x-.16,12.30,-1.72),(1.31,1.46,.65),'hide',(0,0,-3),'gauntlet_fingers')
  add(g,'glove knuckle seam',(x-.13,12.46,1.09),(1.92,.36,.25),'strap',(0,0,-3),'gauntlet_guard')
 else:add(g,'bottle neck fingers',(x-.23,12.38,-1.57),(1.10,1.05,.56),'skin',(2,0,0),'fingers')
# Split working pants; thick right apron hangs to top of knee and wraps outside the hip,
# left free leg under short protective overlap. No second symmetric leather board.
for sign,sid in ((-1,'r'),(1,'l')):
 x=sign*1.95; th='thigh_'+sid;sh='shin_'+sid
 remake(label(th,'breeches'),(x,9.73,.06),(3.45,6.12,3.75),sp='breeches')
 p=label(th,'fire_apron_tasset')
 if sid=='r':
  remake(p,(x-.03,10.05,-2.10),(3.73,5.35,.67),(-3,-5,-4),sp='burn_tasset')
  edge(p,'right tasset formed hem',-.04,.38,.42,-1,.16,'hide','burn_hem')
  add(th,'right tasset side drape',(x-1.47,10.03,-1.25),(.80,4.52,2.26),'apron',(-4,-9,-6),'burn_return')
  add(th,'right fold returning tongue',(x+.81,11.06,-2.40),(1.12,2.90,.43),'hide',(-2,1,-17),'fold')
  for i,n in enumerate(['thigh_r tasset_trim','thigh_r tasset_trim 2']):remake(n,(x-1.10+i*.65,8.02,-2.44),(.26,.65,.20),(0,0,13),sp='repair')
 else:
  remake(p,(x+.33,11.55,-2.16),(2.76,2.55,.62),(-2,4,11),sp='short_tasset')
  edge(p,'left folded apron facing',.02,.35,.37,-1,.09,'hide','burn_hem')
  for i,n in enumerate(['thigh_l tasset_trim','tasset_trim']):remake(n,(x+.1+i*.7,11.11,-2.51),(.25,.48,.12),(0,0,13),sp='repair')
 # Worn reinforced cloth gusset carries the joint from thigh to shin, top overlaps.
 remake(label(sh,'knitted_knee_gusset'),(x,6.58,.03),(3.06,2.45,3.19),sp='gusset')
 remake(label(sh,'boot_shaft'),(x,3.65,.14),(3.16,4.75,3.24),sp='boot')
 remake(label(sh,'boot_mouth'),(x,5.77,.13),(3.33,.81,3.50),sp='boot_cuff')
 remake(label(sh,'boot_strap'),(x,3.20,.12),(3.24,.52,3.36),sp='boot_strap')
 add(sh,'boot shaft side guard '+sid,(x+sign*.84,3.28,-1.48),(1.13,2.64,.36),'hide',(0,0,-sign*4),'boot_guard')
 add(sh,'boot toe strap buckle '+sid,(x+sign*1.57,3.22,-.23),(.25,.58,.66),'brass',(0,0,0),'buckle')
# Faces stay recognisable. Smaller tied bun, stepped silver hair, actual separate smoke lens,
# each eyecup with rim split into four metal rails and an inset glass slab rather than painted lines.
remake('face',(0,26.57,-.03),(7.05,6.90,6.42),sp='face')
remake('bridge_of_nose',(-.17,26.43,-3.39),(1.34,1.40,.68),sp='nose')
remake('grey_nape',(0,27.04,2.61),(6.96,4.28,1.81),sp='hair')
remake('combed_crown',(0,29.52,.12),(7.28,1.31,6.55),sp='hair')
remake('side_part',(-1.09,30.01,-.21),(5.01,.66,5.87),(0,0,3),sp='hair')
remake('tied_silver_bun',(-.31,28.27,3.77),(2.98,2.13,1.92),(0,0,-7),'beard','hair')
remake('clay_hairpin',(-.13,28.50,4.72),(3.35,.28,.31),(0,0,-15),'brass','pin')
add('head','bun lower twisted fold',(1.16,27.79,3.94),(1.24,1.31,1.60),'beard',(0,6,9),'hair')
add('head','silver temple step',(-3.12,28.54,-2.02),(.72,1.90,1.56),'beard',(0,0,4),'hair')
for sign,sid in ((-1,'r'),(1,'l')):
 en='head ear' if sign<0 else 'ear';ln='head temple_lock' if sign<0 else 'temple_lock';rn='head antique_goggle_rim' if sign<0 else 'antique_goggle_rim';gn='head smoked_lens' if sign<0 else 'smoked_lens'
 remake(en,(sign*3.55,26.16,.05),(.65,1.64,1.16))
 remake(ln,(sign*3.35,28.04,.82),(.69,2.57,4.43),(0,0,sign*3),sp='hair')
 c=array((sign*1.74,29.07,-3.43));r=(0,0,-sign*5);rr=RR.from_euler('xyz',r,degrees=True)
 remake(rn,c+rr.apply([0,.66,0]),(2.72,.24,.68),r,'brass','rim')
 for tag,local,size in [('bottom',(0,-.66,0),(2.72,.24,.68)),('outer',(1.22,0,0),(.28,1.46,.68)),('inner',(-1.22,0,0),(.28,1.46,.68))]:add('head','goggle rim '+sid+' '+tag,c+rr.apply(local),size,'brass',r,'rim')
 remake(gn,c+rr.apply([0,0,-.15]),(2.21,1.17,.23),r,'smoke','lens')
 add('head','goggle strap temple '+sid,(sign*3.48,28.88,.18),(.45,.76,6.53),'strap',(0,0,sign*3),'goggle_strap')
 add('head','goggle strap buckle '+sid,(sign*3.67,28.92,1.72),(.29,.64,.97),'brass',(0,0,sign*3),'buckle')
remake('goggle_strap',(0,28.93,3.32),(7.17,.77,.50),sp='goggle_strap')
remake('nose_bridge',(0,29.00,-3.45),(1.31,.45,.58),sp='rim')
# Left cold sample with stepped faceted bottle and separately turned lip. Original relative
# grip and vertical marker maintained; asymmetric clear neck can be inspected without floating.
remake('bottle_foot',(5.46,9.40,-2.14),(1.65,.31,1.51),sp='glass_foot')
remake('seed_pod',(5.46,10.32,-2.14),(2.15,1.65,2.0),sp='glass_body')
remake('shoulder',(5.46,11.28,-2.14),(1.72,.49,1.56),sp='glass_shoulder')
remake('neck',(5.46,11.93,-2.12),(.85,1.02,.82),sp='glass_neck')
remake('rolled_lip',(5.46,12.50,-2.12),(1.14,.31,1.05),m='amber',sp='glass_rim')
add('vessel','bottle east bevel facet',(6.33,10.32,-2.12),(.46,1.25,1.48),'glass',(0,0,0),'glass_facet')
add('vessel','bottle west bevel facet',(4.59,10.32,-2.12),(.46,1.25,1.48),'glass',(0,0,0),'glass_facet')
# Short working blowpipe, rigid to real hand. Hollow square mouthpiece: no face across
# opening. A dark inner continuation hides shaft cap inside the 0.30×0.30 lumen.
x=-5.46; z=-1.84
add('work_pipe','work_pipe shaft',(x,9.37,z),(.44,11.18,.44),'iron',(0,0,0),'pipe')
add('work_pipe','work_pipe grip wrap',(x,12.23,z),(.61,1.67,.61),'hide',(0,0,0),'pipegrip')
add('work_pipe','work_pipe mouth throat',(x,14.92,z),(.61,.48,.61),'brass',(0,0,0),'rim')
for i,(dx,dy,sx,sz) in enumerate([(-.255,0,.18,.69),(.255,0,.18,.69),(0,-.255,.36,.18),(0,.255,.36,.18)]):
 add('work_pipe','work_pipe mouthpiece rail '+str(i),(x+dx,15.35,z+dy),(sx,.38,sz),'brass',(0,0,0),'mouthpiece')
add('work_pipe','work_pipe tip dark ferrule',(x,3.86,z),(.40,.69,.40),'iron',(0,0,0),'pipe')
add('work_pipe','work_pipe hot gather',(x,3.29,z),(1.05,.80,1.05),'amber',(0,0,0),'hot_glass')
add('work_pipe','work_pipe hot collar',(x,3.72,z),(.64,.33,.67),'glass',(0,0,0),'hot_glass')
add('work_pipe','work_pipe glass facet',(x-.37,3.28,z-.31),(.34,.55,.44),'glass',(0,0,0),'hot_glass')
assert len(set(e['n'] for e in B))==len(B);assert all(e['b'] in N and min(e['s'])>0 for e in B)
(D/'shape.json').write_text(json.dumps({'N':N,'B':B},indent=1)+'\n');print(len(B),'cuboids;',len(N),'nodes')
