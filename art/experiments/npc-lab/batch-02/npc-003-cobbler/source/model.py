from pathlib import Path
import math,json,base64,uuid,random,hashlib
import numpy as np
from scipy.spatial.transform import Rotation as RR
from PIL import Image,ImageDraw
W=Path(__file__).resolve().parent
OUT=(W/'../../repo/art/experiments/npc-lab/batch-02/npc-003-cobbler').resolve(); OUT.mkdir(parents=True,exist_ok=True)
N={}; B=[]
def joint(k,p,pos):N[k]={'parent':p,'p':list(pos)}
def box(b,n,c,s,m,r=(0,0,0),sp=None):B.append({'n':n,'b':b,'c':list(c),'s':list(s),'m':m,'r':list(r),'sp':sp})
joint('root',None,(0,0,0));joint('pelvis','root',(0,12.8,0));joint('torso','pelvis',(0,13.4,0));joint('head','torso',(0,21.8,-.1))
for k,p,pv in [('face','head',(0,25,-2.8)),('hair','head',(0,26,1)),('headwear','head',(0,27,0)),('belt','torso',(0,14.4,0)),('back','torso',(0,18,1.8))]:joint(k,p,pv)
for side,s in [('r',-1),('l',1)]:
 for k,p,pv in [('upper_'+side,'torso',(s*4.43,20.7,-.02)),('lower_'+side,'upper_'+side,(s*4.43,17,-.02)),('grip_'+side,'lower_'+side,(s*4.43,13.32,-.02)),('thigh_'+side,'pelvis',(s*1.86,12.8,0)),('shin_'+side,'thigh_'+side,(s*1.86,7,0)),('shoe_'+side,'shin_'+side,(s*1.86,1.45,0))]:joint(k,p,pv)
for k,p,pv in [('shoe_last','grip_l',(4.43,12.9,-.15)),('wax_dauber','grip_r',(-4.43,12.9,-.15)),('belt_pocket','belt',(-3.1,14.4,-1.7)),('awl_sheath','belt',(3,14.4,1.2))]:joint(k,p,pv)
# Fully independent workwear cut, a long split apron, warm ochre kerchief and mismatched heavy boots.
def parts(b,rows):
 for a in rows:box(b,*a)
parts('head',[('portrait',(0,25.25,-.11),(6.75,6.65,5.75),'skin',(0,0,0),'face'),('jaw',(0,22.26,-.04),(5.15,.85,4.7),'skin'),('ear r',(-3.48,25.14,.11),(.65,1.75,1.12),'skin'),('ear l',(3.48,25.14,.11),(.65,1.75,1.12),'skin')])
parts('face',[('nose',(-.10,25.08,-3.18),(1.2,1.34,.83),'skinlight'),('nostril shadow',(-.1,24.73,-3.45),(1.44,.36,.70),'skin')])
parts('hair',[('cropped crown',(0,28.17,.09),(6.98,1.14,5.92),'hair'),('nape',(0,25.55,2.50),(6.38,4.45,1.0),'hair'),('chignon',(.36,25.18,3.54),(3.8,2.5,2.24),'hair'),('coil band',(.63,26.38,3.43),(2.56,.69,1.82),'harness')])
for s in [-1,1]:
 box('hair','side crop '+str(s),(s*3.20,26.38,.34),(.68,2.47,4.15),'hair');box('hair','silver temple '+str(s),(s*3.33,26.22,-1.87),(.58,1.43,.57),'silver',(0,0,-s*5))
parts('headwear',[('kerchief crown',(0,28.60,.14),(7.13,1.09,5.90),'scarf',(-3,0,-2)),('woven band',(0,27.88,-.10),(7.28,1.04,6.00),'scarfband',(1,0,-3)),('knot',(3.17,27.65,2.80),(1.4,1.25,1.16),'scarf'),('short tail',(3.4,26.67,2.87),(1.23,1.72,.47),'scarfband',(10,0,-22)),('tucked tail',(2.70,26.15,3.05),(1.19,2.25,.45),'scarf',(-5,0,16))])
parts('torso',[('neck',(0,21.98,-.02),(2.8,1.85,2.7),'skin'),('madder bodice',(0,17.90,.01),(7.02,6.80,3.80),'madder'),('yoke',(0,20.49,0),(7.62,1.65,4.0),'madder'),('doublet hem',(0,14.95,.07),(7.53,1.20,4.11),'wine'),('linen front',(0,20.92,-1.89),(3.36,1.6,.35),'linen'),('apron bib',(0,17.7,-2.04),(4.97,3.88,.5),'apron',(0,0,0),'bib'),('lower apron seam',(0,15.62,-2.03),(6.36,1.07,.59),'apron')])
for s in [-1,1]:
 box('torso','turned collar '+str(s),(s*1.21,21.2,-1.78),(2.38,.67,.67),'flax',(2,0,s*13));box('torso','front harness '+str(s),(s*2.50,19.5,-2.03),(.74,3.25,.31),'harness',(0,0,-s*13));box('back','cross harness '+str(s),(s*.30,18.16,2.05),(.69,6.23,.29),'harness',(0,0,s*35));box('torso','harness buckle '+str(s),(s*2.22,19.68,-2.28),(.9,.53,.27),'brass')
parts('belt',[('sweat darkened belt',(0,14.43,0),(7.65,1.05,4.4),'harness'),('brass buckle',(.65,14.47,-2.36),(1.48,.94,.33),'brass'),('buckle pin',(.64,14.48,-2.55),(.78,.42,.13),'sole'),('hanging belt tongue',(-.72,13.60,-2.35),(.68,1.65,.29),'harness',(0,0,-13)),('guild weave',(-1.60,14.48,-2.36),(2.34,.66,.20),'guild'),('chalk stick',(1.58,15.1,-2.14),(.52,1.58,.40),'wood',(0,0,-13))]);box('pelvis','indigo waistband',(0,13.48,.10),(6.77,2.18,3.69),'smock');box('back','neck strap',(0,20.85,2.12),(5.3,.57,.27),'harness');box('back','rear binding',(0,15.56,2.03),(6.65,.57,.33),'piping')
for s in [-1,1]:
 side='r' if s<0 else 'l'; T='thigh_'+side;S='shin_'+side;F='shoe_'+side;A='upper_'+side;L='lower_'+side;x=1.86*s; ax=4.43*s
 parts(T,[('breeches '+side,(x,10.38,.08),(3.35,5.06,3.55),'smock'),('short coat tail '+side,(x,12.53,.1),(3.51,2.10,3.86),'madder'),('split apron '+side,(x+s*.06,10.9 if s<0 else 11.28,-2.05),(3.39,4.85 if s<0 else 4.12,.57),'apron',(-3,0,0),'patch' if s<0 else None),('welted edge '+side,(x,8.52 if s<0 else 9.17,-2.20),(3.36,.36,.48),'flax'),('rear split panel '+side,(x,11.50,1.94),(3.30,3.55,.38),'wine',(4,0,0)),('knee '+side,(x,7.44,.1),(3.23,1.53,3.15),'smock')])
 parts(S,[('wool hose '+side,(x,5.19,.12),(2.78,3.71,2.86),'hose'),('boot quarter '+side,(x,3.41,.03),(3.13,3.78,3.23),'boot'),('turned cuff '+side,(x,4.99,.09),(3.29,.89,3.39),'boottrim')])
 parts(F,[('welt '+side,(x,.48,-.57),(3.51,.44,5.04),'welt'),('fore sole '+side,(x,.16,-1.25),(3.43,.32,3.6),'sole'),('separate heel '+side,(x,.22,1.03),(3.36,.44,1.67),'sole'),('vamp '+side,(x,.95,-.66),(3.31,.84,4.43),'boot'),('toe cap '+side,(x,.76,-2.59),(3.28,.63,1.28),'boottrim'),('instep '+side,(x,1.45,-.05),(3.17,1.24,3.15),'boot'),('heel loop '+side,(x,2.16,1.35),(.76,1.02,.27),'harness'),('instep strap '+side,(x,1.63,-.88),(3.23,.38,1.24),'harness',(2,0,0)),('instep buckle '+side,(s*3.35,1.76,-.88),(.28,.51,.79),'brass')])
 parts(A,[('madder sleeve '+side,(ax,18.91,0),(2.90,3.42,3.4),'madder'),('shoulder cap '+side,(ax,20.19,.04),(3.10,1.49,3.55),'wine'),('elbow underlayer '+side,(ax,17.14,.02),(2.69,1.17,3.04),'linen')]);parts(L,[('rolled linen '+side,(ax,16.56,-.01),(2.91,1.30,3.35),'linen',(0,0,0),'cuff'),('forearm '+side,(ax,15.18,-.014),(2.07,2.68,2.43),'skin'),('wrist wrap '+side,(ax,14.49,.02),(2.16,.65,2.48),'harness' if s<0 else 'linen'),('palm '+side,(ax,13.55,-.07),(1.94,1.55,2.04),'skin'),('thumb '+side,(ax-s*.81,13.68,-.81),(.69,1.01,.70),'skinlight')]);box('back','apron back badge '+side,(s*2.52,15.23,2.10),(1.55,.65,.36),'guild')
box('upper_r','cordwainers sleeve stitch',(-4.52,18.75,-1.74),(1.4,1.05,.20),'guild')
parts('belt_pocket',[('wax pocket',(-3.05,13.33,-2.10),(1.9,2.1,1.28),'boot'),('pouch flap',(-3.03,13.90,-2.77),(1.93,.77,.30),'boottrim'),('pouch stud',(-3.06,13.84,-2.97),(.32,.33,.16),'brass')])
parts('awl_sheath',[('awl sheath',(3.71,13.05,1.2),(.85,2.57,1.02),'harness',(0,0,-11)),('pearwood awl handle',(4.01,14.36,1.18),(.66,1.09,.72),'wood',(-5,0,-10)),('ferrule',(3.90,13.96,1.17),(.73,.29,.80),'brass')])
parts('shoe_last',[('workpiece / welt',(4.43,11.90,-1.16),(2.23,.39,4.12),'welt'),('low heel',(4.43,11.58,.16),(2.13,.46,1.11),'sole'),('workpiece / vamp',(4.43,12.41,-1.34),(2.12,.70,3.65),'oxblood'),('quarters',(4.43,12.97,-.12),(2.12,1.34,1.69),'oxblood'),('visible wooden last',(4.43,13.51,-.39),(1.59,1.0,1.21),'wood'),('stitched forepart',(4.43,12.12,-3.03),(2.05,.22,.23),'flax')]);parts('wax_dauber',[('brush handle',(-4.43,12.90,-.88),(1.19,.74,2.98),'wood',(-8,0,0)),('brush ferrule',(-4.43,12.70,-2.15),(1.65,.74,1.59),'brass'),('bristle block',(-4.43,12.30,-2.18),(1.55,.70,1.50),'hair')])
P=dict(skin='ae7862',skinlight='c39175',hair='4d342e',silver='9b8b77',scarf='b18b40',scarfband='967336',madder='693c51',wine='513443',linen='baae91',flax='c7ac76',apron='674b3a',harness='644331',brass='bc9657',smock='41525f',piping='978550',hose='68726d',boot='594033',boottrim='79553e',welt='bf935d',sole='352e2a',oxblood='6b3735',wood='b98856',guild='4f7872')
rgb=lambda k:tuple(bytes.fromhex(P[k]));tint=lambda c,x:tuple(min(255,max(0,int(v+x))) for v in c)
def tile(b,face,w,h):
 c=rgb(b['m']);m=b['m'];rng=random.Random(int.from_bytes(hashlib.sha256((b['n']+face).encode()).digest()[:8],'big'));im=Image.new('RGB',(w,h),c);d=ImageDraw.Draw(im)
 for y in range(h):
  for x in range(w):
   v=rng.choice([-3,-2,-1,0,0,0,1,2,3])+(3 if y==0 else -3 if y==h-1 else 0)
   if m in ['hair','wood','silver']:v+=(5 if (x+y//7)%4==1 else -5 if x%5==1 else 0)
   if m in ['linen','smock','hose','madder','wine','scarf','scarfband']:v+=2 if (x+y)%4==0 else -1
   d.point((x,y),tint(c,v))
 if w>=5 and h>=4 and m in ['boot','boottrim','harness','apron','oxblood','madder','wine','scarfband'] and face not in ('up','down'):
  d.line((1,h-2,w-2,h-2),tint(c,-10));d.line((0,0,w-1,0),tint(c,12))
  for x in range(1,w-1,3):d.point((x,h-2),tint(c,20))
 if m=='scarfband' and face not in ('up','down'):
  for x in range(w):d.point((x,min(h-1,1+(x%5 in [2,3]))),tint(c,32 if x%5 else -15))
 if m=='scarf' and face=='up':
  d.line((1,1,w-2,1),tint(c,17));d.line((1,2,1,h-2),tint(c,14))
  for x in range(3,w-3,5):d.point((x,h-3),tint(c,20));d.point((x+1,h-4),tint(c,16))
 if m=='guild' and face not in ['up','down']:
  d.line((0,0,w-1,0),rgb('flax'))
  for x in range(w):d.point((x,min(h-1,1+(x%5 in (2,3)))),tint(c,32))
 if m in ['apron','oxblood','boot'] and face=='north' and w>6:
  for i in range(max(4,w*h//20)):
   x=rng.randrange(1,w-2);y=rng.randrange(1,h-1);d.line((x,y,min(w-2,x+rng.choice([1,1,2])),y),tint(c,rng.choice([-13,-9,10,14])))
 if m=='apron' and face=='north' and w>6:
  # Narrow ochre saddle stitch follows the outer edge, not the skin-coloured noise of a highlight.
  d.line((1,1,1,h-2),tint(c,-16)); d.line((w-2,1,w-2,h-2),tint(c,16))
  for j in range(2,h-2,3):d.point((1,j),'#b08a59')
  if h>=9:
   for j in range(2,h-2,4):d.point((w-2,j),'#ae8250')
 if m in ('oxblood','boottrim') and face not in ('up','down') and h>3:
  d.line((0,0,w-1,0),tint(c,26))
  for j in range(1,w-1,2):d.point((j,h-2),'#a17a53')
 if face=='north' and b['sp']=='face':
  im=Image.new('RGB',(24,24),rgb('skin'));d=ImageDraw.Draw(im)
  for xy,col in [((0,0,23,2),'765141'),((0,3,2,12),'87604e'),((21,3,23,12),'87604e'),((2,18,4,20),'9d6d5e'),((19,17,21,19),'b6816e'),((4,7,9,8),'52392f'),((15,6,20,7),'52392f'),((4,9,9,11),'d3bc9c'),((15,9,20,11),'d3bc9c'),((7,9,8,11),'4c543f'),((16,9,17,11),'4c543f')]:d.rectangle(xy,'#'+col)
  for xy,col in [((3,12,6,12),'956958'),((18,13,21,12),'926754'),((10,12,10,15),'c18d72'),((10,16,13,16),'925e4d'),((8,19,15,19),'7f4e47'),((9,20,14,20),'bb8271'),((8,22,15,22),'b88169')]:d.line(xy,'#'+col)
  for xy,col in [((8,9),'eee1b6'),((17,9),'eee1b6'),((4,15),'83594a'),((6,16),'926452'),((18,15),'935e50')]:d.point(xy,'#'+col)
 if face=='north' and b['sp']=='bib':d.line((1,1,w-2,1),tint(c,28));d.rectangle((w//2,h//2,w-2,3*h//4),tint(c,-15));d.line((w//2,h//2,w-2,h//2),tint(c,28))
 if face=='north' and b['sp']=='patch':
  x1,y1,x2,y2=w//4,h//3,w-2,h-2;d.rectangle((x1,y1,x2,y2),tint(c,-18));d.line((x1,y1,x2,y1),'#aa8054')
  for x in range(x1,x2,2):d.point((x,y1),'#c3a06a');d.point((x,y2),'#b08a5b')
 if b['sp']=='cuff' and face not in ('up','down') and h>3:d.line((0,h-2,w-1,h-2),rgb('piping'))
 return im
atlas=Image.new('RGB',(512,512),'#362d30');px=py=1;row=0
for b in B:
 b['uv']={}
 for f,(i,j) in zip(('north','south','east','west','up','down'),[(0,1),(0,1),(2,1),(2,1),(0,2),(0,2)]):
  im=tile(b,f,max(3,round(b['s'][i]*2.7)),max(3,round(b['s'][j]*2.7)));w,h=im.size
  if px+w+1>512:px=1;py+=row+2;row=0
  assert py+h+1<512;atlas.paste(im,(px,py));b['uv'][f]=[px,py,px+w,py+h];px+=w+2;row=max(row,h)
atlas.save(OUT/'cobbler-atlas.png',optimize=True)
