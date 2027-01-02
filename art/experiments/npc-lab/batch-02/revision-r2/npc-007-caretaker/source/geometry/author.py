"""Mara R2, civic caretaker: layered mourning cape, real long-handled reed sweep.
D absolute axes 16 units/block +Y up, north -Z. No changes to canonical source."""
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
def edge(panel,n,w_extra,h,depth,side=1,raise_by=.10,m='emb',sp='hem'):
 p=next(x for x in B if x['n']==panel);w,H,d=p['s'];normal=side*(d/2-depth*.25)
 c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-H/2+raise_by,normal]);add(p['b'],n,c,(w+w_extra,h,depth),m,p['r'],sp)
def omit(*ns):B[:]=[b for b in B if b['n'] not in ns]
put('pelvis',(0,12.20,0));put('torso',(0,12.60,0));put('head',(0,21.9,0));put('belt',(0,14.4,0));put('back',(0,18.75,2.1))
for sign,sid in ((-1,'r'),(1,'l')):
 for k,x,y in [('upper',4.38,20.5),('lower',4.38,16.4),('grip',4.38,12.2),('thigh',1.83,12.20),('shin',1.83,6.45),('shoe',1.83,1.20)]:put(k+'_'+sid,(sign*x,y,0))
put('reed_brush',(-4.38,12.20,-1.82))
sc={'torso':(.86,1.0,.86),'head':(.948,.93,.97),'belt':(.81,1,.86),'back':(.93,1,.90),'reed_brush':(1,1,1)}
for side in ('r','l'):
 sc.update({'thigh_'+side:(.96,1,.97),'shin_'+side:(.96,5.25/5.45,.95),'shoe_'+side:(1,1,1),'upper_'+side:(1.,4.10/4.2,.95),'lower_'+side:(1.,4.20/4.1,.95)})
for b in B:
 k=b['b']; f=sc.get(k,(1,1,1));b['c']=v([N[k]['p'][i]+(b['c'][i]-old[k][i])*f[i] for i in range(3)]);b['s']=v([a*c for a,c in zip(b['s'],f)])
# Dark narrower coat leaves the shoulders to the thick mantle. Layered asymmetric front,
# flared wool collar, narrow waist; no square torso or duplicate ornamental plate.
remake('long charcoal working coat',(0,17.13,.14),(6.64,8.35,4.27),sp='coat')
remake('wine waistcoat',(0,17.06,-2.16),(3.10,7.15,.42),sp='waistcoat')
add('torso','tailored work coat waist',(0,14.36,.1),(6.05,2.26,4.36),'coat',(0,0,0),'waist')
add('pelvis','hip lining inner gusset',(0,12.51,.13),(5.81,2.19,3.98),'coat',(0,0,0),'waist')
for i,(s,side) in enumerate(((-1,'r'),(1,'l'))):
 suffix='' if i==0 else ' 2'
 remake('torso lapel facing'+suffix,(s*1.58,19.36,-2.27),(.93,4.3,.51),(0,0,-s*16),sp='lapel')
 remake('torso under collar'+suffix,(s*1.08,21.00,-1.24),(2.35,.93,2.79),(0,0,s*7),sp='collar')
 remake('torso side seam'+suffix,(s*3.23,16.77,.16),(.30,5.2,.39),(0,0,s*2),sp='seam')
 remake('torso welt pocket'+suffix,(s*2.35,15.46,-2.23),(1.44,.42,.29),(0,0,s*9),sp='pocket')
for i in range(4):remake('torso aged buttons'+('' if i==0 else ' '+str(i+1)),(.52,19.22-i*1.26,-2.56),(.37,.40,.25),sp='button')
add('torso','raised collar nape',(0,21.22,1.98),(4.38,.99,.96),'collar',(-7,0,0),'collar')
# True TWO TIER pelerine. Upper wraps from full rear across shoulder and forward side
# returns, middle of back has thickness/curved stack. Lower layer lies behind it,
# tapered asymmetric broad pair of separate wool folds with individual aligned edging.
remake('shoulder cape back',(0,19.66,2.30),(8.58,3.38,1.32),(-3,0,-1),sp='cape_upper')
remake('scalloped back yoke',(0,18.30,2.98),(8.19,.67,.67),(-3,0,-1),sp='cape_upper_hem')
for s,side in ((-1,'r'),(1,'l')):
 add('torso','cape corner return '+side,(s*3.72,19.66,1.80),(1.62,3.45,2.98),'collar',(-2,s*13,-s*7),'cape_upper')
 add('torso','cape forward shoulder fold '+side,(s*3.16,20.57,-1.66),(2.26,1.69,1.73),'collar',(4,s*6,-s*6),'cape_upper')
 add('torso','cape underfold lining '+side,(s*3.56,18.31,1.94),(1.55,.61,2.72),'lining',(-3,s*13,-s*7),'cape_lining')
# Lower cape tier (rear) visibly different from upper yoke: uneven right long and shorter left
# fold, separate center overlap and returning curved panel. Both end above hip with firm attachment.
for side,s,x,y,H,W,rz in [('r',-1,-1.94,16.47,5.31,4.16,-5),('l',1,1.83,16.78,4.62,3.94,4)]:
 name='cape lower rear fold '+side
 add('torso',name,(x,y,2.40),(W,H,1.0),'coat',(-3,s*3,rz),'cape_lower')
 edge(name,'cape lower turned hem '+side,.05,.43,.70,1,.16,'collar','cape_hem')
 add('torso','cape lower lining return '+side,(x+s*1.36,y+.10,2.08),(.81,H-.37,1.85),'lining',(-3,s*8,rz-2*s),'cape_lining')
add('torso','cape central gathered ridge',(-.25,17.40,3.02),(1.29,4.9,.61),'coat',(-3,1,-7),'cape_lower')
# Restrained yew sprig shape seated on upper yoke, not a mystical glowing emblem; two small
# shaped bronze sticks and needle pixels on cloth. Actual back bone follows torso.
remake('back cypress sprig',(-.53,19.91,3.17),(.35,1.55,.23),(0,0,24),sp='yew')
remake('back cypress sprig 2',(.53,19.91,3.17),(.35,1.52,.23),(0,0,-24),sp='yew')
remake('cypress stem',(0,19.52,3.18),(.21,1.61,.24),sp='yew')
add('back','yew stitched fixing pin',(0,18.83,3.28),(.42,.27,.15),'bronze',(0,0,0),'yew')
# Real belt pouch at lower right rear-quarter, subtle rag loop; no tablet held.
remake('work belt',(0,14.33,.08),(6.29,1.13,4.60),sp='belt')
remake('brass clasp',(.65,14.33,-2.40),(1.09,.79,.31),sp='buckle')
remake('clasp inset',(.65,14.33,-2.56),(.56,.39,.14))
remake('tablet pouch',(2.77,13.03,1.24),(1.95,2.56,2.05),(0,-8,-6),sp='pouch')
remake('gabled flap',(2.90,13.93,.19),(2.08,.96,.43),(-9,-8,-6),sp='pouch_flap')
remake('pouch bead',(2.94,13.46,-.08),(.37,.39,.21),sp='buckle')
add('belt','pouch rounded gusset',(3.61,12.98,1.31),(.49,2.12,1.83),'leather',(0,-8,-6),'pouch')
add('belt','pouch belt tab',(2.96,14.22,1.68),(.70,1.26,.53),'leather',(0,0,-8),'belt')
remake('rag fold',(-2.51,12.91,-2.38),(1.42,2.67,.54),(0,-5,9),sp='rag')
add('belt','rag folded retaining corner',(-2.73,13.45,-2.68),(.84,1.13,.37),'linen',(0,0,7),'rag')
# The R1 hand geometry sat under forearms. Keep actual palms/fingers on grip, wrist cuffs
# slimmer and higher to clear a genuinely long working shaft. Distinct dark sleeve cap.
for s,sd in ((-1,'r'),(1,'l')):
 x=s*4.38;b='upper_'+sd;t='lower_'+sd;g='grip_'+sd; th='thigh_'+sd;sh='shin_'+sd;fo='shoe_'+sd
 remake(b+' sleeve',(x,18.64,.0),(2.58,4.13,3.12),sp='sleeve')
 remake(b+' half cape shoulder',(s*4.37,20.31,.08),(3.28,1.77,4.17),(0,0,-s*6),sp='cape_upper')
 remake(b+' cape binding',(x,19.50,.07),(3.32,.37,4.20),(0,0,-s*6),sp='cape_upper_hem')
 add(b,'cape shoulder back fold '+sd,(x-.04*s,19.66,1.88),(2.91,1.34,.93),'collar',(-6,0,-s*6),'cape_upper')
 remake(t+' cuffed forearm',(x,14.78,.02),(2.31,3.27,2.66),sp='sleeve')
 remake(t+' mended cuff',(x,13.64,.02),(2.54,.79,2.81),sp='cuff')
 add(t,'cuff turned outer patch '+sd,(x,13.36,1.12),(2.39,.46,.53),'linen',(0,0,s*3),'cuff')
 remake(t+' glove',(x,12.26,-.10),(2.12,1.64,2.56),sp='glove')
 remake(t+' thumb',(x-.87*s,12.40,-1.02),(.67,1.05,1.26),(0,0,s*5),sp='thumb')
 for part in B:
  if part['n'] in (t+' glove',t+' thumb'):part['b']=g
 # Grip fingers cover the near wood face, while shaft remains outside sleeve. Left grip
 # receives the upper section only in work; it is an actual separate palm otherwise.
 add(g,'sweep gripping fingers '+sd,(x-.12*s,12.20,-1.62),(1.12,.97,.66),'leather',(0,0,s*3),'fingers')
 add(g,'glove knuckle seam '+sd,(x,12.28,1.12),(1.56,.36,.19),'boot',(0,0,s*3),'glove')
 # Split below belt and subtle rear separate skirt lining; hip inner gusset prevents daylight.
 X=s*1.83
 remake(th+' trouser',(X,9.37,.03),(3.10,5.74,3.60),sp='trouser')
 remake(th+' split coat tail',(X,10.82,.21),(3.40,3.55,4.12),(0,0,0),sp='coat_tail')
 remake(th+' worn outer tail',(X,9.15,.22),(3.45,.37,4.16),(0,0,0),sp='hem')
 remake(th+' back skirt slit',(X+s*.08,10.07,2.32),(2.94,3.36,.62),(-3,0,-s*4),sp='lining')
 p=next(q for q in B if q['n']==th+' back skirt slit');c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-p['s'][1]/2+.10,p['s'][2]/2-.07])
 remake(th+' petal hem notch',c,(2.96,.29,.34),p['r'],sp='hem')
 # Narrow shin with continuous wool gusset and turned sturdy boot collar.
 remake(sh+' kneecap underlap',(X,6.39,-.06),(2.98,2.05,3.05),sp='knee')
 remake(sh+' gaiter shaft',(X,4.06,.08),(3.07,4.51,3.35),sp='boot')
 remake(sh+' folded edges',(X,5.56,.05),(3.25,.84,3.58),sp='boot_cuff')
 for j in (0,1):
  suff='' if j==0 else ' 2'; yy=4.51-j*1.82
  remake(sh+' sturdy straps'+suff,(X,yy,.04),(3.18,.44,3.51),sp='boot_strap')
  remake(sh+' lateral gaiter loop'+suff,(X+s*1.52,yy,-.34),(.24,.54,.75),sp='buckle')
 add(sh,'gaiter worn heel repair '+sd,(X,3.57,1.64),(2.21,2.34,.39),'boot',(2,0,s*3),'boot_repair')
 add(fo,'mud toe welt repair '+sd,(X,.87,-2.39),(2.92,.56,.58),'mud',(0,0,s*3),'boot_repair')
# Single hanging mourning ribbon (R1 short cloth) preserved as real overlapping fabric
# folds on one thigh. Not full symmetrical priest robe.
remake('folded ash cloth',(-2.18,11.31,2.72),(2.07,4.46,.56),(-4,-2,-6),sp='ribbon')
remake('narrow selvage',(-3.04,11.33,2.96),(.25,4.28,.27),(-4,-2,-6),sp='ribbon_edge')
remake('cloth overlap',(-1.72,11.89,3.02),(.98,3.35,.38),(-4,-2,-6),sp='ribbon')
remake('mourning stitch',(-2.10,10.09,3.22),(1.34,.19,.16),(-4,-2,-6),sp='ribbon_edge')
# Distinct mature face and asymmetric slouched cap with visible burgundy felt edge.
remake('weathered cheeks',(0,25.13,-.05),(6.35,6.70,6.02),sp='face')
remake('nose bridge',(0,24.78,-3.15),(1.12,1.63,.69),sp='nose')
remake('nose tip',(0,24.21,-3.48),(1.33,.59,.65),sp='nose')
for i,s in enumerate((-1,1)):
 suff='' if i==0 else ' 2'
 remake('head ear'+suff,(s*3.28,24.91,.1),(.67,1.86,1.23))
 remake('head silver temple'+suff,(s*3.19,26.45,-1.72),(.39,2.01,1.50),(0,0,s*3),sp='hair')
remake('braided nape',(0,24.93,2.76),(6.18,4.21,1.20),sp='hair')
for i,(x,y,w) in enumerate([(-2.01,23.20,1.74),(-.39,23.01,1.54),(2.06,23.20,1.50)]):
 remake('head turned-under silver lock'+('' if i==0 else ' '+str(i+1)),(x,y,3.03),(w,1.21,.99),(3,0,-6 if x<0 else 6),sp='hair')
for i in range(4):remake('bound silver braid '+str(i),(1.36+(i%2)*.38,24.84-i*.73,3.45),(1.45-i*.12,1.02,1.20),(0,0,(-1)**i*12),sp='braid')
add('head','braid bound leather thread',(1.72,22.58,3.54),(1.12,.36,1.13),'plum',(0,0,-10),'braid_band')
add('head','braid outer lock twist',(2.01,23.87,3.56),(.78,1.34,1.02),'hair_short',(0,6,16),'braid')
remake('cap lining',(0,28.00,.05),(6.91,.95,6.27),(0,0,2),sp='cap_rim')
remake('slouched felt crown',(-.58,28.79,.58),(6.32,1.03,5.80),(0,0,5),sp='cap_crown')
remake('cap rear fold',(-1.43,28.50,1.32),(4.36,1.03,4.38),(5,0,13),sp='cap_fold')
add('head','cap turned side peak',(-2.92,28.46,-.41),(1.39,.58,4.53),'cap',(0,2,7),'cap_fold')
add('head','cap rear felt seam',(-.50,28.18,3.08),(5.79,.39,.45),'plum',(0,0,4),'cap_rim')
remake('copper mourning pin',(2.82,28.21,-2.69),(.89,.43,.36),(0,0,22),sp='pin')
# Small rose at left clavicle stays an attached real piece, not an ornamental focus everywhere.
for i,s in enumerate((-1,1)):
 remake('torso leaf of remembrance'+('' if i==0 else ' 2'),(2.12+s*.43,20.17,-2.47),(.39,1.11,.36),(0,0,-s*30),sp='leaf')
for i,(dx,dy) in enumerate([(0,.41),(-.36,.09),(.35,.07),(0,-.25)]):
 remake('torso rose petal'+('' if i==0 else ' '+str(i+1)),(2.12+dx,20.65+dy,-2.78),(.51,.46,.31),(0,0,dx*35),sp='rose')
remake('rose centre',(2.12,20.68,-2.96),(.38,.39,.24),sp='rose')
# Long-handled floor brush. R1 short hand tool became real 19.05u shaft/fan, rigid brush
# in hand. Two grip sleeves are actual shaft surface marks, not floating targets. Bristle
# ends stepped, flared and irregular; bottom witness points come from actual cube corners.
x=-4.38;z=-1.82
remake('ebon brush grip',(x,11.68,z),(.68,16.29,.68),(0,0,0),sp='brush_shaft')
add('reed_brush','brush shaft butt',(x,19.63,z),(.74,.50,.74),'bronze',(0,0,0),'shaft_cap')
add('reed_brush','brush worn lower hand wrap',(x,12.22,z),(.77,1.34,.77),'leather',(0,0,0),'hand_wrap')
add('reed_brush','brush worn upper hand wrap',(x,17.20,z),(.75,1.59,.75),'wood',(0,0,0),'hand_wrap')
remake('brush crimp',(x,3.50,z),(2.22,1.08,1.45),sp='ferrule')
add('reed_brush','brush ferrule turned edge',(x,3.01,z),(2.64,.40,1.59),'bronze',(0,0,0),'ferrule')
add('reed_brush','brush central tied reed base',(x,2.96,z),(2.85,.57,1.42),'straw',(0,0,0),'bristle_root')
# Seven individually splayed bundles along X. Ends tested from rotated vertices, usually
# above .8u in rest. Stagger parent Y to avoid a sawtooth floating silhouette.
for i,k in enumerate(range(-3,4)):
 name='reed_brush flared split reeds'+('' if i==0 else ' '+str(i+1))
 # Fan opens downwards, tilt sign positive sends lower end outward in X.
 ang=k*8.0;height=2.16-abs(k)*.07;cx=x+k*.56 + k*.10; cy=1.98+abs(k)*.08
 remake(name,(cx,cy,z+.035*(abs(k)%2)),(.69,height,1.26),(0,0,ang),sp='bristle')
 # thinner curved tip tuft continues fibers downward; tilt same direction but ends mildly curved.
 p=next(q for q in B if q['n']==name);c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-height*.45,-.04])
 add('reed_brush','reed bristle end '+str(i),c,(.58,.34,1.15),"straw",(0,0,ang*1.10),"bristle_end")
# fix API argument order for bristle add above (explicit material string is required).
# Art director return: gravity drapes the two lower cloth folds outwards at bottom.
# Retain fixed upper attachment and exact hem placement; no added cubes/metallic tiers.
for side,pitch in (('r',-7),('l',-10)):
 p=next(x for x in B if x['n']=='cape lower rear fold '+side);p['r'][0]=pitch;p['c'][2]+=.10
 q=next(x for x in B if x['n']=='cape lower lining return '+side);q['r'][0]=pitch;q['c'][2]+=.08
 w,h,d=p['s'];edge_size=.43;depth=.70;c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-h/2+.16,d/2-depth*.25])
 remake('cape lower turned hem '+side,c,(w+.05,edge_size,depth),p['r'])
remake('cape central gathered ridge',(-.25,17.40,3.04),(1.29,4.90,.61),(-8,1,-7))
assert len(set(e['n'] for e in B))==len(B);assert all(e['b'] in N and min(e['s'])>0 for e in B)
(D/'shape.json').write_text(json.dumps({'N':N,'B':B},indent=1)+'\n');print(len(B),'cuboids;',len(N),'nodes')
