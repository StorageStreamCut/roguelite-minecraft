from pathlib import Path
import math,json,base64,uuid,random,hashlib
import numpy as np
from PIL import Image,ImageDraw
from scipy.spatial.transform import Rotation as RR
from math import sin,cos,pi,radians,degrees,sqrt,acos,atan2
W=Path(__file__).parent.resolve()
OUT=W.parents[1]/'repo/art/experiments/npc-lab/batch-02/npc-004-apothecary'
OUT.mkdir(parents=True,exist_ok=True)
pal=dict(skin='99654e',nose='ac6c51',ear='825543',lip='704739',hair='5b514a',silver='a6a397',brow='3a3434',eye='c3b997',pupil='2c2828',under='393444',tunic='414552',hem='67566a',cloth='314d45',cloak='476356',lightcloth='587667',linen='b3a68a',stain='82745e',scarf='b07846',strap='573c32',edge='87664c',shoe='554142',sole='352e32',belt='6e5043',metal='89734f',gold='b39d6d',darkmetal='595952',jade='658a78',amber='b2783f',ink='52667c',glass='b5bf9e',cork='a58b64',wood='82684d',wooddark='564635',paper='baaa88',stem='757855',leaf='849269',flower='dfba75',badge='c4ad74')
pal={k:tuple(bytes.fromhex(v)) for k,v in pal.items()}
uid=lambda key:str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel/npc-lab-004/'+key))
bones={};parts=[]
def bone(n,par,o):bones[n]=dict(parent=par,origin=list(o))
def box(b,n,c,s,m,r=(0,0,0)):parts.append(dict(b=b,n=n,c=list(c),s=list(s),m=m,r=list(r)))
def parse(b,rows):
 for row in rows.strip().splitlines():
  n,m,coords=row.strip().split('|');v=list(map(float,coords.split()));box(b,n,v[:3],v[3:6],m,v[6:9] or (0,0,0))
for n,p,o in [('root',None,(0,0,0)),('pelvis','root',(0,13,0)),('torso','pelvis',(0,14.3,0)),('head','torso',(0,22.7,-.15)),('belt','torso',(0,15,0)),('back','torso',(0,20,2.1))]:bone(n,p,o)
for side,s in [('r',-1),('l',1)]:
 for n,p,o in [('thigh','pelvis',(s*1.95,13,0)),('shin','thigh',(s*1.95,7,0)),('shoe','shin',(s*1.95,1.65,0)),('toe','shoe',(s*1.95,0,-2.62)),('heel','shoe',(s*1.95,0,1.57)),('upper','torso',(s*4.85,21.6,0)),('lower','upper',(s*4.85,17,0)),('grip','lower',(s*4.85,12.85,0))]:
  bone(n+'_'+side,p if p in ('pelvis','torso') else p+'_'+side,o)
bone('specimen','grip_l',(4.85,12.85,0))
for side,t in [('r',-1),('l',1)]:
 x=1.95*t;th='thigh_'+side;sh='shin_'+side;so='shoe_'+side
 box(th,'wool breeches',(x,10.05,0),(3.36,6.1,3.54),'under');box(th,'split indigo coat tail',(x,11.76,.18),(3.78,4,4.02),'tunic');box(th,'embroidered tail edge',(x,9.98,.14),(3.8,.4,4.08),'hem')
 box(sh,'felt gaiter',(x,4.43,.04),(2.93,5.25,2.98),'under');box(sh,'boot shaft',(x,3.21,.06),(3.03,3.16,3.19),'shoe')
 for j in range(2):box(sh,'boot shaft band '+str(j),(x,3.92+j*.67,.02),(3.16,.35,3.21),'edge')
 box(so,'welt',(x,.21,-.51),(3.45,.42,4.15),'sole');box(so,'shoe upper',(x,.94,-.29),(3.32,1.48,3.69),'shoe');box(so,'toe box',(x,.72,-1.92),(3.2,.83,1.39),'shoe');box(so,'vamp stitch',(x,1.30,-1.65),(2.95,.18,.28),'edge')
parse('torso',"""
quilted doublet|tunic|0 18.55 0 7.22 8.35 4.65
left wrap front|cloth|1.58 18.29 -2.49 3.66 6.72 .42 0 0 -3
right wrap front|cloth|-1.68 18.18 -2.46 3.42 6.87 .38 0 0 2
patched hem|hem|0 14.65 -.01 7.22 .84 4.66
rolled scarf|scarf|0 22.55 -.03 6.75 1.65 5.26
scarf overlap|scarf|-1.65 21.73 -2.69 2.95 1.07 .75 0 0 -8
draped fold|scarf|2.4 21.01 -2.6 1.6 2.6 .57 0 0 15
weather shoulder mantle|cloak|-2 21.25 .04 5.15 2.5 5.18 0 0 3
mantle tab|lightcloth|-2.39 19.65 -2.62 2.9 1.15 .42 0 0 5
cross baldric|strap|-.48 18.74 -2.81 .94 7.83 .38 0 0 -33
baldric edge|edge|-.85 18.81 -3.03 .13 7.55 .12 0 0 -33
bronze clasp|metal|-1.31 20.18 -3.09 1.5 .9 .29 0 0 -29
clasp inset|strap|-1.31 20.18 -3.27 .84 .46 .12 0 0 -29
""")
parse('belt',"""
broad girdle|belt|0 14.97 -.01 7.52 1.26 4.96
square buckle|gold|-.55 15 -2.57 1.44 .96 .29
buckle hole|strap|-.55 15 -2.77 .82 .47 .12
foldover satchel|strap|-3.42 13.43 -1.22 2.22 2.7 2.38
satchel flap|edge|-3.42 14.04 -2.43 2.31 1.25 .4
satchel latch|metal|-3.42 13.49 -2.68 .44 .55 .18
""")
for j,(x,dy,mat) in enumerate([(0,.14,'jade'),(1.48,0,'amber'),(2.87,-.16,'ink')]):
 n='flask '+str(j+1);y=17.36+dy
 for label,dx,yy,z,w,h,dd,m in [('belly',0,0,-2.86,1.11,1.6,.8,mat),('neck',0,1.02,-2.86,.63,.51,.61,mat),('cork',0,1.35,-2.86,.71,.34,.68,'cork'),('leather loop',0,-.22,-2.89,1.23,.39,.91,'strap'),('reflection',-.30,.27,-3.28,.14,.46,.08,'glass')]:box('torso',n+' '+label,(x+dx,y+yy,z),(w,h,dd),m)
parse('back',"""
press folios|paper|.17 18.74 2.75 6 5.6 1.22
press outer board|wood|.15 18.72 3.54 6.23 5.97 .65
press end rail top|wooddark|.15 21.43 3.86 6.55 .73 .53
press end rail bottom|wooddark|.15 16.04 3.86 6.55 .73 .53
pressed specimen ticket|paper|.04 19.03 4.03 1.76 2.83 .21 0 0 -5
""")
for t in [-1,1]:
 box('back','press canvas web '+str(t),(.12+t*1.88,18.71,3.96),(.69,5.04,.26),'cloth');box('back','press screw '+str(t),(.1+t*2.39,21.55,4.21),(.64,.64,.27),'metal');box('back','press wing '+str(t),(.1+t*2.39,21.55,4.39),(1.08,.24,.13),'gold',(0,0,24*t))
for k in range(3):box('back','sample imprint '+str(k),(.08+(.15 if k%2 else -.11),18.24+k*.65,4.17),(.69,.24,.09),'leaf',(0,0,28*(-1)**k))
for side,t in [('r',-1),('l',1)]:
 u='upper_'+side;l='lower_'+side;x=4.85*t
 box(u,'upper sleeve',(x,19.54,0),(3.14,4.43,3.41),'tunic');box(u,'shoulder cap',(x,20.99,.04),(3.75,1.96,3.93),'cloak' if t<0 else 'cloth',(0,0,-t*3));box(u,'edge of cap',(x+.04*t,20.25,-.01),(3.68,.37,4.03),'lightcloth',(0,0,-t*3))
 box(l,'linen shirt',(x,15.92,0),(2.78,2.8,2.93),'linen');box(l,'rolled layered cuff',(x,16.84,-.03),(3.12,.88,3.16),'stain');box(l,'forearm',(x,14.46,-.02),(2.31,2.24,2.49),'skin');box(l,'wrist binding',(x,13.62,-.09),(2.47,.73,2.53),'strap' if t<0 else 'linen')
 box(l,'palm',(x,12.95,-.12),(2.45,1.86,2.52),'skin');box(l,'thumb',(x-.98*t,13.05,-.97),(.85,1.17,1.02),'skin',(2,0,4*t))
parse('head',"""
painted face|skin|0 25.86 -.18 6.6 6.6 6.03
nose bridge|nose|.03 25.59 -3.32 1.05 1.38 .67
nose tip|nose|.04 25.13 -3.63 1.24 .57 .53
iron-grey chin tuft|silver|.05 22.93 -2.96 2.70 1.16 .86 4 0 0
lower beard point|hair|.03 22.22 -2.93 1.65 .53 .76
hair cap|hair|0 28.88 -.02 6.82 1.27 6.16
right swept forelock|silver|-1.19 28.56 -3.17 3.58 1.04 .66 0 0 8
temple forelock|hair|-2.77 27.87 -2.72 1.28 1.28 1.31 0 0 8
pinned topknot|hair|1 29.52 1.48 2.81 1.63 2.57 0 7 0
knot tie|scarf|1.01 29.43 1.92 2.87 .48 1.54
brass pin|metal|1.22 29.71 1.56 3.82 .31 .32 0 0 15
earring bead|gold|3.51 24.71 -.26 .49 .61 .43
loupe side arm|metal|2.76 26.26 -3.23 .86 .21 .23 0 0 12
loupe tassel|metal|2.92 25.21 -3.22 .16 1.77 .16 0 0 8
""")
for t in [-1,1]:box('head','ear '+str(t),(t*3.4,25.58,-.12),(.72,1.42,1.18),'ear');box('head','temple '+str(t),(t*3.12,26.87,.62),(.63,2.01,3.63),'hair')
for x,y,sx,sy in [(1.48,26.58,1.76,.18),(1.48,25.09,1.69,.2),(.63,25.86,.18,1.62),(2.31,25.86,.2,1.55)]:box('head','loupe frame',(x,y,-3.35),(sx,sy,.20),'gold')
box('specimen','bound sprig stem',(5.13,13.90,-.88),(.27,4.35,.27),'stem',(-14,0,-12))
for i in range(6):
 t=(-1)**i; box('specimen','silvery leaf '+str(i),(5.29+.48*t+.095*i,14.05+i*.46,-1.05-.1*i),(.93,.38,.54),'leaf' if i%3 else 'jade',(0,10*t,28*t))
for i in range(3):box('specimen','amber flower '+str(i),(5.76+.28*(i-1),16.01+.28*(i%2),-1.42),(.43,.48,.43),'flower')
box('specimen','wax tie',(5.11,13.19,-.82),(.53,.48,.48),'scarf')
