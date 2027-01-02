"""Marek R2 recut: long narrow anatomy, asymmetric travel mantle and real herbarium.
D absolute axes, +Y up, north -Z, 16u/block. Editable geometry only."""
import json,math
from pathlib import Path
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
def omit(*ns):B[:]=[b for b in B if b['n'] not in ns]
put('pelvis',(0,15,0));put('torso',(0,16.3,0));put('head',(0,25.75,-.15));put('belt',(0,17,0));put('back',(0,22,2.1));
for s,sid in ((-1,'r'),(1,'l')):
 for k,x,y,z in [('thigh',1.82,15,0),('shin',1.82,8.05,0),('shoe',1.82,1.65,0),('toe',1.82,0,-2.62),('heel',1.82,0,1.57),('upper',4.45,24.95,0),('lower',4.45,19.8,0),('grip',4.45,14.9,0)]:put(k+'_'+sid,(s*x,y,z))
put('specimen',N['grip_l']['p'])
sc={'torso':(.921,1.075,.884),'head':(.966,1.036,.961),'back':(.86,1.27,1.04),'belt':(.91,1,.91),'specimen':(1,1,1)}
for s in ('r','l'):
 sc.update({'thigh_'+s:(.93,6.95/6,.93),'shin_'+s:(.95,6.4/5.35,.92),'shoe_'+s:(1,1,1),'upper_'+s:(.89,5.15/4.6,.89),'lower_'+s:(.92,4.9/4.15,.92)})
for b in B:
 k=b['b']; f=sc.get(k,(1,1,1));b['c']=v([N[k]['p'][i]+(b['c'][i]-old[k][i])*f[i] for i in range(3)]);b['s']=v([a*c for a,c in zip(b['s'],f)])
# Slender doublet: shaped yoke, offset wrap, narrow waist/lapel and a visible shirt over neck.
remake('quilted doublet',(0,20.64,.06),(6.66,8.8,4.11))
remake('left wrap front',(1.44,20.36,-2.08),(3.1,7.36,.40),(0,-3,8))
remake('right wrap front',(-1.5,20.33,-2.0),(2.94,7.39,.40),(0,3,-4))
remake('patched hem',(0,16.73,.02),(6.49,.76,4.23))
add('torso','standing shirt collar',(0,25.80,-.13),(2.26,1.45,2.28),'linen',(0,0,0),'collar')
remake('rolled scarf',(0,25.12,-.05),(4.5,.92,3.54),(0,0,3),'scarf','scarf')
remake('scarf overlap',(-.81,24.57,-1.92),(2.44,.63,.61),(0,-6,-15))
remake('draped fold',(1.46,23.96,-2.13),(1.24,2.42,.51),(-5,6,17))
add('torso','scarf short trailing fold',(2.04,23.33,-1.93),(.8,2.7,.32),"scarf",(-8,8,19),'scarf_fold')
# Asymmetric mantle on one shoulder only; hangs over the back of the narrow coat, not over both arms.
remake('weather shoulder mantle',(-2.01,24.17,.17),(3.96,2.38,4.14),(0,0,-9),'cloak','mantle')
remake('mantle tab',(-2.19,22.58,-1.93),(2.39,1.84,.69),(5,0,-9),'lightcloth','mantle_tab')
add('torso','mantle right weather flap',(-2.54,22.89,1.68),(2.04,2.91,.73),'cloak',(-6,0,-6),'mantle_flap')
add('torso','mantle stitch facing',(-2.74,21.64,1.91),(1.76,.39,.45),'lightcloth',(-6,0,-6),'mantle_hem')
add('torso','coat left narrow lapel',(2.70,23.16,-1.92),(.49,3.14,.36),'cloth',(0,0,-11),'lapel')
remake('cross baldric',(-.25,20.72,-2.43),(.79,8.83,.38),(0,0,29),'strap','baldric')
remake('baldric edge',(-.66,20.72,-2.63),(.12,8.3,.14),(0,0,29))
remake('bronze clasp',(-1.55,23.31,-2.61),(1.35,.79,.24),(0,0,29))
remake('clasp inset',(-1.55,23.31,-2.75),(.72,.41,.13),(0,0,29))
# First strap starts at one shoulder and ends at opposite hip. Second is the carrying sling for back press.
add('torso','baldric shoulder return',(-2.57,24.78,-.03),(.88,.34,4.73),'strap',(0,0,-8),'strap')
add('torso','baldric back return',(-.86,21.55,2.29),(.78,7.15,.38),'strap',(0,0,29),'strap')
add('torso','pack strap shoulder left',(2.39,24.75,.07),(.72,.39,4.51),'strap',(0,0,5),'strap')
add('torso','pack strap chest left',(2.41,23.46,-2.17),(.65,2.85,.29),'strap',(0,0,4),'strap')
add('torso','pack strap left side loop',(2.91,17.55,1.44),(.49,2.5,1.05),'strap',(0,6,-6),'strap')
# Belt and real folded side bag; not a pouch placed over chest jewelry.
remake('broad girdle',(0,17.02,.04),(6.83,1.22,4.43))
remake('square buckle',(-.41,17.06,-2.34),(1.30,.98,.30))
remake('buckle hole',(-.41,17.06,-2.52),(.78,.44,.12))
remake('foldover satchel',(3.35,15.2,.72),(1.97,3.4,2.54),(2,0,-7),'strap','satchel')
remake('satchel flap',(3.51,16.35,-.65),(1.92,1.61,.39),(-7,0,-7),'edge','satchel_flap')
remake('satchel latch',(3.54,15.72,-.92),(.45,.66,.23),(-7,0,-7),'metal')
add('belt','satchel shoulder gusset',(4.20,15.04,.69),(.46,2.64,2.15),'edge',(2,0,-7),'gusset')
add('belt','satchel lid turn',(3.64,16.91,.36),(1.74,.44,2.10),'strap',(2,0,-7),'lid')
add('belt','satchel strap end',(3.2,17.94,-1.31),(.79,2.05,.37),'strap',(0,0,21),'strap')
add('belt','paper sample tucked in',(3.61,17.15,.90),(1.18,1.14,1.58),'paper',(0,4,0),'paper')
# Three bottles now have significantly different silhouettes: broad medicine flask, tall thin
# reagent bottle and squat ink pot. Clear tied loops at waist; retain exact material identifiers.
for i,(x,y,z,w,h,d,m) in enumerate([(-2.12,19.15,-2.30,1.23,1.75,.89,'jade'),(-.68,19.12,-2.41,.84,2.06,.76,'amber'),(1.05,18.86,-2.39,1.30,1.16,.85,'ink')],1):
 pre='flask '+str(i)+' '
 remake(pre+'belly',(x,y,z),(w,h,d),(0,0,-2 if i==1 else 2 if i==3 else 0),m,'flask')
 nw=w*(.64 if i!=3 else .85)
 remake(pre+'neck',(x,y+h/2+.18,z),(nw,.40 if i!=2 else .57,d*.83),m=m)
 remake(pre+'cork',(x,y+h/2+.45,z),(nw+.11,.37,d*.88))
 remake(pre+'leather loop',(x,y-.22,z),(w+.12,.37,d+.15),sp='bottle_loop')
 remake(pre+'reflection',(x-w*.29,y+.15,z-d*.5-.028),(.13,h*.29,.08))
# Press built from two actual boards, four distinct smaller folio lumps and a tall pair of binding straps.
# Box centres/rails stagger, web tension runs under rails and around pages, thumbwings at both ends.
remake('press folios',(.12,20.97,2.98),(4.73,7.68,.76),sp='folios')
remake('press outer board',(.15,21.16,3.82),(5.15,8.18,.52),sp='outer_board')
add('back','press inner board',(.18,21.08,2.33),(5.20,8.20,.50),'wood',(0,0,-1),'inner_board')
add('back','press folded folio top',(-.18,24.66,3.12),(4.23,.81,1.0),'paper',(0,0,-3),'folios')
add('back','press folded folio heel',(.35,17.28,3.14),(4.6,.90,.91),'paper',(0,0,1),'folios')
for i,y in enumerate((18.16,19.40,20.91,22.39,23.75)):
 add('back','sample page edge '+str(i),(.2+ .12*(-1)**i,y,3.15),(4.75+.10*(i%2),.12,.69),'paper',(0,0,(-1)**i*2),'pageedge')
remake('press end rail top',(.13,24.73,4.10),(5.5,.6,.51))
remake('press end rail bottom',(.12,17.37,4.12),(5.47,.66,.52))
remake('pressed specimen ticket',(.22,21.02,4.11),(1.93,3.27,.13),(0,0,-5),'paper','label')
for s in (-1,1):
 remake('press canvas web '+str(s),(.15+s*1.63,21.16,4.14),(.55,7.8,.22))
 remake('press screw '+str(s),(.15+s*2.02,24.74,4.44),(.59,.59,.31))
 remake('press wing '+str(s),(.15+s*2.02,24.74,4.64),(.94,.24,.14),(0,0,18*s))
 add('back','press lower screw '+str(s),(.15+s*2.02,17.37,4.44),(.59,.59,.31),'metal',(0,0,0),'clamp')
 add('back','press lower wing '+str(s),(.15+s*2.02,17.37,4.64),(.94,.24,.14),'gold',(0,0,-18*s),'clamp')
 add('back','press web upper return '+str(s),(.15+s*1.63,25.17,3.11),(.54,.18,2.35),'cloth',(0,0,0),'strap')
 add('back','press web lower return '+str(s),(.15+s*1.63,17.0,3.11),(.54,.18,2.35),'cloth',(0,0,0),'strap')
for i in range(3):remake('sample imprint '+str(i),(.21+(.13 if i%2 else -.15),20.01+i*.78,4.19),(.73,.24,.09),(0,0,(-1)**i*28))
# Long split coat skirts. Separate front panels, side returns, draping rear tails on their real
# thighs. No full outer box around the leg that forces both panels to move as one skirt.
for s,sid in ((-1,'r'),(1,'l')):
 x=s*1.82; th='thigh_'+sid; sh='shin_'+sid; so='shoe_'+sid; u='upper_'+sid; l='lower_'+sid
 remake(th+' wool breeches',(x,11.43,.04),(3.01,7.5,3.35))
 remake(th+' split indigo coat tail',(x,13.50 if s<0 else 13.67,.43),(3.31,5.70 if s<0 else 5.19,3.71),(3,0,-s*1),'tunic','body_tail')
 remake(th+' embroidered tail edge',(x,10.70 if s<0 else 11.13,.32),(3.26,.39,3.75),(3,0,-s),'hem','hem')
 add(th,'outer split panel '+sid,(x+s*.21,12.58 if s<0 else 12.97,-1.68),(2.97,5.6 if s<0 else 4.93,.62),'cloth',(7,s*3,-s*5),'coat_panel')
 add(th,'faced front hem '+sid,(x+s*.33,9.94 if s<0 else 10.64,-2.0),(2.82,.38,.45),'lightcloth',(7,s*3,-s*5),'hem')
 add(th,'rear coat vent '+sid,(x+s*.16,12.22 if s<0 else 12.39,1.93),(2.83,5.74 if s<0 else 5.2,.64),'cloak',(-5,s*3,s*4),'rear_vent')
 add(th,'rear vent edge '+sid,(x+s*.24,9.51 if s<0 else 9.91,2.17),(2.72,.38,.50),'hem',(-5,s*3,s*4),'hem')
 # Narrow long shin, knit lining extends beyond knee by 0.75u, tested after motion.
 remake(sh+' felt gaiter',(x,5.45,.03),(2.96,6.85,3.02),sp='gaiter')
 remake(sh+' boot shaft',(x,3.43,.06),(3.10,3.64,3.18),sp='boot')
 remake(sh+' boot shaft band 0',(x,4.44,.03),(3.20,.43,3.28))
 remake(sh+' boot shaft band 1',(x,5.21,.02),(3.13,.31,3.24))
 add(sh,'gaiter folded lip '+sid,(x,6.45,.02),(3.09,.49,3.12),'hem',(0,0,s*2),'gaiter_cuff')
 add(sh,'boot heel reinforcement '+sid,(x,3.04,1.51),(2.42,2.62,.39),'edge',(0,0,0),'boot')
 # Sole and held prop extents untouched; narrow tapered cuffs & mantle sleeve on one side only.
 remake(u+' upper sleeve',(s*4.45,22.25,0),(2.83,5.43,3.10),sp='sleeve')
 remake(u+' shoulder cap',(s*4.45,24.36,.07),(3.36 if s<0 else 3.04,2.03 if s<0 else 1.58,3.55 if s<0 else 3.02),(0,0,-s*5),'cloak' if s<0 else 'cloth','mantle' if s<0 else 'sleeve')
 remake(u+' edge of cap',(s*4.48,23.50 if s<0 else 23.79,.02),(3.42 if s<0 else 2.98,.31,3.59 if s<0 else 3.08),(0,0,-s*5))
 remake(l+' linen shirt',(s*4.45,18.29,.0),(2.54,3.48,2.74),sp='cuff')
 remake(l+' rolled layered cuff',(s*4.45,19.43,-.03),(2.82,1.01,2.92),(0,0,-s*3),sp='cuff')
 remake(l+' forearm',(s*4.45,16.49,-.02),(2.09,2.7,2.32))
 remake(l+' wrist binding',(s*4.45,15.72,-.09),(2.31,.84,2.53),(0,0,s*3))
 # move palm relative to grip deliberately to guarantee held botanical specimen aligns; preserve source widths.
 remake(l+' palm',(s*4.45,15.07,-.12),(2.26,1.86,2.32))
 remake(l+' thumb',(s*4.45-.96*s,15.16,-.97),(.80,1.16,.96),(2,0,4*s))
 add(l,'cuff inside fold '+sid,(s*4.44,18.86,.11),(2.69,.55,2.69),'linen',(0,0,s*4),'cuff')
# Narrow mature face with stepped hair from one temple, pointed angular beard, open loupe.
remake('painted face',(0,29.24,-.18),(6.35,6.8,5.79),sp='face')
remake('nose bridge',(.03,29.12,-3.18),(.95,1.65,.71))
remake('nose tip',(.04,28.49,-3.54),(1.15,.55,.49))
remake('iron-grey chin tuft',(.05,26.24,-2.92),(2.05,1.37,.78),(11,0,0),sp='beard')
remake('lower beard point',(.03,25.42,-2.91),(1.06,1.02,.69),(8,0,0),sp='beard')
remake('hair cap',(.01,32.20,-.06),(6.43,1.33,5.86),(0,0,0))
remake('right swept forelock',(-1.79,31.98,-3.07),(2.28,.78,.55),(0,0,19),'silver','hair_sweep')
remake('temple forelock',(-2.77,31.45,-2.67),(.91,1.44,.83),(3,0,7),'silver','hair_sweep')
add('head','temple fine step',(-2.90,30.77,-2.35),(.57,1.22,.84),'silver',(0,0,3),'hair_sweep')
add('head','back hair crown step',(.22,31.7,2.92),(5.88,1.59,.77),'hair',(0,0,-4),'hair_sweep')
add('head','back hair taper',(.40,30.91,2.98),(4.53,.92,.79),'hair',(0,0,-7),'hair_sweep')
remake('pinned topknot',(1.17,33.11,1.64),(2.29,1.24,2.13),(0,7,-5))
remake('knot tie',(1.15,32.95,1.87),(2.39,.46,1.39),(0,4,-3))
remake('brass pin',(1.22,33.31,1.64),(3.14,.22,.29),(0,0,13))
remake('earring bead',(3.36,27.78,-.23),(.36,.51,.36))
for s in [-1,1]:
 remake('ear '+str(s),(s*3.25,28.89,-.14),(.63,1.57,1.12))
 remake('temple '+str(s),(s*3.03,30.54,.48),(.56,2.25,3.62))
remake('loupe side arm',(2.64,29.79,-3.07),(.89,.22,.28),(0,0,12))
remake('loupe tassel',(2.74,28.82,-3.09),(.15,1.69,.17),(0,0,7))
for j,(x,y,sx,sy) in enumerate([(1.44,30.16,1.69,.17),(1.44,28.50,1.69,.18),(.62,29.34,.16,1.70),(2.25,29.34,.16,1.70)],1):
 remake('head loupe frame'+(' '+str(j) if j>1 else ''),(x,y,-3.19),(sx,sy,.20))
# Hand tools belong to the hand, not the forearm. Transfer the flesh meshes to the grip
# node at unchanged bind locations; wrists remain inside the sleeve housing. This matters
# for specimen motions that roll the wrist.
for b in B:
 if b['b'].startswith('lower_') and (b['n'].endswith(' palm') or b['n'].endswith(' thumb')):
  b['b']='grip_'+b['b'][-1]
# A separate hinged coat over narrow trousers, with hem details ending outside the
# undercoat volume instead of fighting coplanar faces. Shoulder-side satchel as existing belt.
for side,sign in (('r',-1),('l',1)):
 x=sign*1.82; th='thigh_'+side
 remake(th+' split indigo coat tail',(x,13.55 if sign<0 else 13.72,.13),(3.24,5.08 if sign<0 else 4.77,3.54),(0,0,0))
 remake(th+' embroidered tail edge',(x,11.02 if sign<0 else 11.34,.12),(3.30,.37,3.60),(0,0,0))
 remake('rear coat vent '+side,(x+sign*.16,12.25 if sign<0 else 12.43,2.12),(2.81,5.61 if sign<0 else 5.2,.56),(-5,sign*2,sign*3))
 remake('rear vent edge '+side,(x+sign*.23,9.52 if sign<0 else 9.91,2.42),(2.74,.34,.50),(-5,sign*2,sign*3))
 # Deep overlap at knee, no flats from intersecting boot/lining surfaces
 remake('shin_'+side+' felt gaiter',(x,5.45,.03),(2.91,6.85,2.94))
 # The two original boot sole shapes stay authoritative.
# Static QA return: locate the hem in the local coordinates of the rotated panel.
# Its edging protrudes over the facing rather than intersecting the same pixels.
from scipy.spatial.transform import Rotation as RR
from numpy import array
for side in ('r','l'):
 for panel,band,normal in [('outer split panel ','faced front hem ',-1),('rear coat vent ','rear vent edge ',1)]:
  p=next(x for x in B if x['n']==panel+side);w,h,d=p['s'];edge_size=.39 if normal<0 else .34
  c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-h/2+.10,normal*(d/2-.07)])
  remake(band+side,c,(w+.02,edge_size,.32),p['r'])
# Add a thin pointed specimen leaf hinge but keep original collectible size/hold.
add('specimen','botanical label',(4.72,15.61,-.95),(.58,.93,.12),'paper',(-8,0,-17),'label')
assert len(set(e['n'] for e in B))==len(B);assert all(e['b'] in N and min(e['s'])>0 for e in B)
(D/'shape.json').write_text(json.dumps({'N':N,'B':B},indent=1)+'\n');print(len(B),'cuboids;',len(N),'nodes')
