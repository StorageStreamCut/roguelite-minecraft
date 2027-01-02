from pathlib import Path
from PIL import Image,ImageDraw
from scipy.spatial.transform import Rotation as RR
from math import *
import numpy as np, random, json,base64,uuid,hashlib
D=Path(__file__).resolve().parent
O=D.parent
O.mkdir(exist_ok=True,parents=True)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel/npc-lab/005/'+s))
pal={
'skin':'815649 a9674d bf8062 d49b76 e7b08a','face':'815649 aa6e52 c98c68 dca580 f1be98','beard':'494247 737073 8d8a85 b5afa0 d8cfb3','coal':'272730 39373d 4b4749 625a55 81746a','linen':'8b8170 ada38a c9bda2 d9ceb4 eee4c6','blue':'223a41 344e54 46666a 5c7c78 71918b','red':'612f35 7b3d3c 995347 b96b4d d89561','hide':'4d332c 614337 80523b 986747 b9865c','apron':'342d34 4a3938 62463b 77513d 936644','iron':'2c3037 42494c 60666a 8a9290 b3bab0','brass':'5e4536 8e6542 b08552 cb9f60 ebc782','glass':'23484a 326367 498b86 79b8a4 cfe5bf','amber':'704128 936034 bb8443 dca95e ffdc83','sole':'211f25 312d2f 413c3a 574a40 726454','strap':'372a29 503931 685041 87654c a67f58','smoke':'302a32 463940 694c41 a27857 dba77d','plum':'362b38 4e3945 694756 80546a a06e7f'}
def rgb(col):return tuple(bytes.fromhex(col))
tiles={}; atlas=Image.new('RGB',(256,128),(40,35,34))
for ind,(k,cs) in enumerate(pal.items()):
 p=list(map(rgb,cs.split()));rng=random.Random(ind+551);im=Image.new('RGB',(32,32),p[2]);dr=ImageDraw.Draw(im)
 for n in range(5 if k in ['skin','face','blue','plum','linen','red','apron','hide','strap','sole'] else 20):
  x=rng.randrange(32);y=rng.randrange(32);w=rng.choice([1,2,2,3,4]);h=rng.choice([1,2,3,4]);dr.rectangle((x,y,x+w,y+h),fill=p[rng.choices([1,2,3],[2,5,2])[0]])
 if k in ['blue','plum','linen','red']:
  dr.polygon([(0,0),(3,0),(2,23),(0,31)],fill=p[1]);dr.line((12,4,10,26),fill=p[1]);dr.line((13,4,12,19),fill=p[3]);dr.line((24,11,26,30),fill=p[1])
 if k in ['blue','plum','linen','red']:
  for y in range(1,32,4):
   for x in range((y//4)%2*2,32,5):dr.line((x,y,x+1,y),fill=p[3 if (x+y)%3 else 1])
 if k in ['strap','apron','hide','sole']:
  for a in range(7):
   x=rng.randint(1,29);y=rng.randint(1,28);dr.line((x,y,x+2,y+2),fill=p[3])
  for x in [1,30]:dr.line((x,1,x,31),fill=p[1])
  for y in range(2,31,5):dr.line((2,y,2,y+1),fill=p[4]);dr.line((29,y,29,y+1),fill=p[3])
 if k in ['glass','amber','smoke']:
  dr.polygon([(0,3),(7,0),(13,0),(0,14)],fill=p[3]);dr.line((3,26,27,2),fill=p[3],width=2);dr.line((5,26,11,20),fill=p[4],width=2);dr.rectangle((2,6,3,16),fill=p[4]);dr.rectangle((23,17,25,24),fill=p[3]);dr.line((0,30,31,30),fill=p[1])
 if k in ['brass','iron']:
  for y,ix in [(2,4),(4,3),(30,0)]:dr.line((0,y,32,y),fill=p[ix])
 if k=='beard':
  for n in range(60):
   x=rng.randrange(31);y=rng.randrange(32);dr.line((x,y,x-1,y+4),fill=p[rng.choice([1,2,3,4])])
 if k=='face':
  for rect,col in [((0,0,31,5),'847466'),((3,10,12,11),'554542'),((5,9,10,10),'71635c'),((19,10,28,12),'76675e'),((21,9,26,10),'b4a38e'),((7,20,11,21),'c37c59'),((23,20,26,21),'c98262')]:dr.rectangle(rect,fill=rgb(col))
  dr.polygon([(0,4),(8,4),(4,9),(0,11)],fill=rgb('847466'))
  for x in [5,20]:
   dr.rectangle((x,13,x+6,15),fill=rgb('ebd5b3'));dr.rectangle((x+3,13,x+5,16),fill=rgb('474d47'));dr.point((x+3,13),fill=rgb('fcdfac'))
  for line,col in [((3,17,8,18),'a46d58'),((20,18,27,17),'9e6852'),((11,24,21,24),'7d5144'),((13,25,19,25),'ad735e'),((21,6,24,9),'ebac86')]:dr.line(line,fill=rgb(col))
  for xy in [(8,19),(10,22),(25,19),(23,22),(18,27),(22,18),(9,20)]:dr.point(xy,fill=rgb('915d4d'))
 sx=(ind%8)*32;sy=(ind//8)*32;atlas.paste(im,(sx,sy));tiles[k]=(sx,sy)
# Unique garment panels. Painted creases follow the tailoring, not a speckled fill.
for role,base in [('bibF','apron'),('tassetF','hide'),('sleeveF','blue'),('beltF','strap'),('scarfF','red'),('bracerF','hide'),('cuffF','linen'),('pantsF','plum'),('hairF','beard')]:
 ix=len(tiles);sx=ix%8*32;sy=ix//8*32; im=Image.new('RGB',(32,32),rgb(pal[base].split()[2]));dr=ImageDraw.Draw(im);q=[rgb(c) for c in pal[base].split()]
 if role in ['bibF','tassetF','bracerF']:
  dr.polygon([(0,0),(7,0),(5,11),(3,15),(4,31),(0,31)],fill=q[1]);dr.polygon([(25,2),(27,1),(24,17),(25,22),(23,29),(22,18)],fill=q[3]);dr.polygon([(5,21),(11,20),(16,25),(11,23)],fill=q[1])
  dr.line((2,0,2,31),fill=q[0]);dr.line((29,0,29,31),fill=q[0]);dr.line((2,30,29,30),fill=q[0])
  for yy in range(2,30,4):
   dr.line((3,yy,4,yy+1),fill=rgb('bb956d'));dr.line((27,yy,28,yy+1),fill=rgb('a47b58'))
  for xx in range(4,28,4):dr.line((xx,28,xx+1,28),fill=q[4])
  if role=='bibF':
   # Debossed furnace-guild mark: a split flame over a furnace arch.
   dr.line([(10,11),(10,9),(12,8),(13,6),(15,8),(16,10),(17,8),(18,10),(18,12)], fill=rgb('bf945e'));dr.line([(10,13),(10,16),(18,16),(18,13)],fill=rgb('9e7754'));dr.line((13,15,15,15), fill=rgb('503b32'))
  if role=='tassetF':
   dr.line([(7,25),(10,23),(14,24),(16,22)],fill=q[1]);dr.line((9,24,12,24),fill=q[3])
 elif role=='beltF':
  for y in [0,1,29,30,31]:dr.line((0,y,31,y),fill=rgb('a58362') if y in [1,29] else q[0])
  for x in range(2,31,5):dr.line((x,4,x+2,4),fill=q[3]);dr.line((x,26,x+1,26), fill=q[1])
 elif role in ['sleeveF','pantsF','scarfF','cuffF']:
  dr.polygon([(0,0),(7,0),(4,15),(0,26)],fill=q[1]);dr.polygon([(20,0),(22,0),(18,14),(17,23),(16,18)],fill=q[3]);dr.line((28,2,25,24),fill=q[1])
  for y in [3,5,26,29]:dr.line((0,y,31,y), fill=q[1 if y in [3,26] else 3])
  if role in ['sleeveF','cuffF','scarfF']:
   for x in range(-2,33,6):
    dr.line([(x,25),(x+2,23),(x+4,25)],fill=(rgb('b49d75') if role=='sleeveF' else q[3]))
  else:dr.line((5,21,10,24),fill=q[1]);dr.line((10,25,15,25),fill=q[3])
 else:
  for i in range(-8,34,4):
   dr.line([(i+6,0),(i+5,9),(i+2,14),(i,28)],fill=q[1],width=2);dr.line([(i+8,1),(i+7,7),(i+4,14)],fill=q[3])
 tiles[role]=(sx,sy);atlas.paste(im,(sx,sy))
atlas.save(O/'vesna-atlas.png')
G={};E=[]
def group(n,o,p=None):
 g=dict(name=n,origin=list(o),uuid=uid('bone/'+n),rotation=[0,0,0],children=[],export=True,isOpen=False,visibility=True);G[n]=g
 if p:G[p]['children'].append(g)
for n,o,p in [('root',(0,0,0),None),('pelvis',(0,12.55,0),'root'),('torso',(0,13,0),'pelvis'),('head',(0,22.7,0),'torso'),('belt',(0,13.8,0),'torso'),('back',(0,19,2.4),'torso')]:group(n,o,p)
for s,j in [(-1,'r'),(1,'l')]:
 for n,o,p in [('upper_'+j,(s*5.25,21.5,0),'torso'),('lower_'+j,(s*5.25,17.45,0),'upper_'+j),('grip_'+j,(s*5.25,13.6,-.1),'lower_'+j),('thigh_'+j,(s*1.9,12.55,0),'pelvis'),('shin_'+j,(s*1.9,6.65,0),'thigh_'+j),('shoe_'+j,(s*1.9,1.35,0),'shin_'+j)]:group(n,o,p)
group('vessel',(5.25,13.3,-1.72),'grip_l')
def box(b,n,c,s,m,rot=(0,0,0),face=None):
 i=len(E);c=np.array(c);s=np.array(s);id=uid('element/'+n+str(i));uv={}
 for side in ['north','south','west','east','up','down']:
  k=face.get(side,m) if face else m
  if side in ['north','south','east','west']:
   role={'flameproof_bib':'bibF','fire_apron_tasset':'tassetF','rolled_work_sleeve':'sleeveF','wide_belt':'beltF','swept_scarf':'scarfF','kiln_gauntlet':'bracerF','rolled_linen_cuff':'cuffF','breeches':'pantsF','temple_lock':'hairF','grey_nape':'hairF'}.get(n)
   if role:k=role
  tx,ty=tiles[k];dims=(s[0],s[1]) if side in ['north','south'] else (s[2],s[1]) if side in ['east','west'] else (s[0],s[2])
  cw,ch=(32,32) if (k in ['face','glass','smoke'] or k.endswith('F')) else [max(2,min(32,round(float(z)*3.1))) for z in dims];seed=int(hashlib.md5((n+side+str(i)).encode()).hexdigest()[:8],16);xu=(seed%137)%(33-cw);yv=(seed%229)%(33-ch);u,v=tx+xu+.01,ty+yv+.01
  uv[side]={'uv':[u,v,u+cw-.02,v+ch-.02],'texture':0}
 E.append(dict(name=n,uuid=id,type='cube',box_uv=False,origin=c.tolist(),rotation=list(rot),visibility=True,faces=uv,**{'from':np.round(c-s/2,4).tolist(),'to':np.round(c+s/2,4).tolist()}));G[b]['children'].append(id)
def lines(b,txt):
 for row in txt.strip().splitlines():
  a=row.split();box(b,a[0],list(map(float,a[1:4])),list(map(float,a[4:7])),a[7],list(map(float,a[8:11])) if len(a)>8 else (0,0,0))
lines('torso',"""
corded_workshirt 0 18.3 .1 8.2 9.3 4.8 blue
padded_chest 0 20.05 -.16 8.65 4.35 4.8 blue
undershirt_neck 0 22.47 0 4.55 1.1 3.8 linen
scarf_knot -2.6 21.55 -2.36 1.2 1.5 1.3 red 0 0 -12
tuft_of_scarf -3 20.6 -2.63 .9 1.4 .8 red 0 0 -13
flameproof_bib -.4 17.72 -2.49 6.1 6.9 .45 apron
hide_side_crease -3.55 17.3 -1 1.1 7.1 3.65 apron
cross_body_lanyard 1 19.82 -2.65 1.05 6.45 .42 strap 0 0 -31
""")
for i in [-1,1]:box('torso','swept_scarf',(i*1.35,21.9,-1.98),(3.3,1.35,1.5),'red',(0,0,i*17))
box('torso','standing_linen_collar',(0,22.37,-2.14),(4.18,.57,.53),'linen');box('torso','copper_scarf_pin',(-2.87,21.6,-2.98),(.57,.63,.24),'brass',(0,0,-13))
for j in range(3):box('torso','heavy_bib_rivet',(-2.8+j*2.15,20.85,-2.78),(.32,.33,.2),'brass')
box('pelvis','tailored_waist_gusset',(0,12.85,0),(7.7,2.4,4.52),'plum');
lines('belt',"""
wide_belt 0 14.4 0 8.58 1.53 5.25 strap
spare_chalk_pouch -3.39 13.53 .74 2.15 2.65 2.3 hide 0 0 -6
pouch_flap -3.46 14.68 .74 2.36 .73 2.55 apron 0 0 -6
""")
for x in [-.6,.6]:box('belt','square_clasp_side',(x,14.35,-2.78),(.27,1.23,.38),'brass')
for y in [13.77,14.92]:box('belt','square_clasp_bar',(0,y,-2.78),(1.45,.25,.38),'brass')
for j,(x,z) in enumerate([(-4.23,3.92),(-3.52,4.24)]):
 box('back','blowpipe' if not j else 'punty_rod',(x,19.9,z),(.46,19-j*3,.46),'iron',(0,0,14));box('back','mouthpiece',(x-2.18+.36*j,28.75-j*1.5,z),(.62,1.12,.62),'brass',(0,0,14))
lines('back',"""
pipe_quiver -2.83 15.78 4.07 2.3 8.35 1.73 hide 0 0 14
quiver_lip -3.82 19.78 4.07 2.45 .6 1.85 brass 0 0 14
quiver_cap -1.84 11.87 4.07 2.42 .65 1.85 iron 0 0 14
crossing_cinch 1.1 18.31 2.51 1.19 8.6 .42 strap 0 0 35
""")
for s,j in [(-1,'r'),(1,'l')]:
 U='upper_'+j;K='lower_'+j;T='thigh_'+j;S='shin_'+j;F='shoe_'+j;x=s*5.25
 box(U,'rolled_work_sleeve',(x,19.8,0),(3.2,4.02,3.86),'blue');box(U,'rolled_linen_cuff',(x,18.02,0),(3.4,1.36,4),'linen');box(U,'seam_on_cuff',(x,17.72,-2.04),(2.85,.29,.12),'plum');box(K,'forearm',(x,15.85,0),(2.5,3.9,2.79),'skin')
 if j=='r':
  box(K,'kiln_gauntlet',(x,15.72,0),(2.85,3.32,3.21),'hide')
  for y in [14.55,16.98]:box(K,'gauntlet_binding',(x,y,0),(2.99,.43,3.36),'strap')
 else:box(K,'cloth_wrap',(x,14.87,0),(2.7,.98,2.94),'linen')
 box(K,'hand',(x,13.28,-.16),(2.47,1.76,2.6),'hide' if j=='r' else 'skin');box(K,'thumb',(x-.99*s,13.42,-.8),(.68,1.02,1.21),'hide' if j=='r' else 'skin')
 x=s*1.9;box(T,'breeches',(x,9.81,.06),(3.46,5.83,3.79),'plum');box(T,'fire_apron_tasset',(x,10.45,-1.96),(3.34,4.69,.55),'apron',(0,0,s*2))
 for k in range(2):box(T,'tasset_trim',(x+k*.48-.7,8.58,-2.31),(.28,.65,.13),'hide',(0,0,20))
 box(S,'knitted_knee_gusset',(x,6.6,.02),(3.10,1.58,3.08),'plum');box(S,'boot_shaft',(x,3.86,.14),(3.11,5.43,3.24),'hide');box(S,'boot_mouth',(x,6.05,.14),(3.31,1.01,3.54),'strap');box(S,'boot_strap',(x,3.17,.12),(3.18,.53,3.35),'strap')
 box(F,'toe_box',(x,.91,-.61),(3.33,1.53,4.81),'hide');box(F,'seamed_toe_cap',(x,.74,-2.21),(3.42,1.09,1.8),'strap');box(F,'welt',(x,.24,-.56),(3.49,.48,5.03),'sole');box(F,'heel_scallop',(x,.57,.99),(3.24,.82,1.69),'sole')
box('head','face',(0,26.29,-.03),(7.13,7.22,6.61),'skin',face={'north':'face'})
lines('head',"""
bridge_of_nose -.16 25.58 -3.56 1.49 1.6 .97 skin
grey_nape 0 26.48 2.64 7.08 4.55 1.94 beard
combed_crown 0 29.3 .15 7.45 1.67 6.92 beard
side_part -1.22 30.04 -.23 5.16 .85 5.91 beard 0 0 4
tied_silver_bun 0 27.5 3.88 3.45 3.0 2.27 beard
clay_hairpin 0 27.98 4.98 4.01 .31 .34 brass 0 0 -16
goggle_strap 0 28.89 .1 7.68 .91 6.93 strap
nose_bridge 0 28.79 -3.59 1.31 .45 .58 iron
""")
for s in [-1,1]:
 box('head','ear',(s*3.67,25.72,.05),(.83,1.69,1.17),'skin');box('head','temple_lock',(s*3.46,27.61,.71),(.8,2.89,4.69),'beard')
 box('head','antique_goggle_rim',(s*1.75,28.8,-3.56),(2.71,1.7,.59),'brass',(0,0,-s*5));box('head','smoked_lens',(s*1.75,28.8,-3.91),(2.18,1.12,.21),'smoke',(0,0,-s*5))
lines('vessel',"""
bottle_foot 5.25 10.45 -2.14 1.66 .31 1.5 glass
seed_pod 5.25 11.38 -2.14 2.24 1.65 2 glass
shoulder 5.25 12.33 -2.14 1.76 .46 1.56 glass
neck 5.25 12.98 -2.12 .84 1 .82 glass
rolled_lip 5.25 13.55 -2.12 1.12 .31 1.06 amber
""")
P=1.25;speed=.76;L=P*speed*16
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def keyed(t,keys):
 for (a,va),(b,vb) in zip(keys,keys[1:]):
  if a<=t<=b:return va+(vb-va)*smooth((t-a)/(b-a))
 return keys[0][1] if t<keys[0][0] else keys[-1][1]
def data(phase=0,intensity=0,breath=0,inspect=0,theta=0,gaze=0,tr=0,spread=1,raise_right=0,raise_left=0):
 a=2*pi*phase;q=intensity;hh=-.89+.52*(1-spread)-.18*cos(2*a)*q+.055*breath;hx=.34*sin(a)*q+.07*inspect
 pos={'root':(0,0,tr),'pelvis':(hx,hh,0)}
 ro={'root':(0,0,0),'pelvis':(0,0,0),'torso':(2.4+1.55*sin(2*a-.22)*q+2.7*inspect+.42*breath,2.4*cos(a)*q-3.1*inspect,-.9*sin(a)*q-.7*inspect),
 'head':(-1.9-.81*sin(2*a-.5)*q-.51*breath-4*inspect+6*gaze,-2.35*cos(a-.2)*q-11*gaze,-2-3*gaze),
 'upper_r':(7-13*cos(a)*q-1.6*inspect,0,-1.7),'lower_r':(7+3*sin(a)*q+8*inspect,0,0),'grip_r':(-2,0,0),
 'upper_l':(9+7*cos(a)*q+65*inspect,2-4*inspect,2.8+6*inspect),'lower_l':(17+3.1*sin(a)*q+60*inspect,0,0),'grip_l':(-15-72*inspect,1+theta*.6,1+5*inspect),'vessel':(-11-44*inspect,theta,4*inspect)}
 for off,j in [(0,'r'),(.5,'l')]:
  u=(phase+off)%1
  if u<.5:z=L*(u-.25);lift=0;pitch=8*(1-smooth(u/.15))-8*smooth((u-.39)/.11)
  else:
   v=2*(u-.5);z=(1-2*smooth(v))*L/4+(2*v**3-3*v*v+v)*L/2;lift=1.58*sin(pi*v)**2;pitch=-8*(1-v)+8*v+8*sin(2*pi*v)
  z*=spread;pitch*=q;lift=lift*q+(raise_right if j=="r" else raise_left);ca,sa=cos(radians(pitch)),sin(radians(pitch));ankle=1.35*ca+max(1.955*sa,-3.075*sa)+lift+.012
  z+=1.35*sa+(1.955 if sa>0 else -3.075)*(1-ca);dx=-hx;dy=12.55+hh-ankle;d=hypot(dx,dy);ln=hypot(d,z);l1,l2=5.9,5.3
  fil=atan2(-z,d);beta=acos(max(-1,min(1,(l1*l1+ln*ln-l2*l2)/(2*l1*ln))));knee=acos(max(-1,min(1,(ln*ln-l1*l1-l2*l2)/(2*l1*l2))))
  hip=[degrees(fil+beta),0,degrees(atan2(dx,dy))];kn=[-degrees(knee),0,0]
  ro['thigh_'+j]=hip;ro['shin_'+j]=kn;ro['shoe_'+j]=((RR.from_euler('xyz',hip,degrees=True)*RR.from_euler('xyz',kn,degrees=True)).inv()*RR.from_euler('x',pitch,degrees=True)).as_euler('xyz',degrees=True).tolist()
 return pos,ro
def act(t):
 return keyed(t,[(0,0),(.32,0),(.62,.085),(1.34,.92),(1.66,1),(2.55,1),(3.45,.14),(3.76,0),(4,0)]),keyed(t,[(0,0),(.13,0),(.54,1),(2.8,1),(3.58,0),(4,0)]),keyed(t,[(0,0),(1.23,0),(1.82,-18),(2.44,25),(2.87,8),(3.48,0),(4,0)])
def clip(n,t):
 if n=='idle':return data(breath=sin(t*pi),spread=.2)
 if n=='walk':return data(t/P,1,breath=.2*sin(t/P*2*pi))
 if n=='inspect_glass':
  w,g,th=act(t);return data(breath=sin(t*pi),inspect=w,theta=th,gaze=g,spread=.2)
 delta=.20*L
 if n=='start':
  if t<=.5:
   u=smooth(t/.5);return data(tr=-delta*u,spread=.2+.8*u,raise_right=1.18*sin(pi*u)**2)
  u=t-.5;return data(u*u/(P*P),u/(P/2),tr=-delta-L*u*u/(P*P))
 if n=='stop':
  if t<=P/2:
   u=t/(P/2);p=.75+.5*u-.25*u*u;return data(p,1-u,tr=-L*(p-.75))
  u=smooth((t-P/2)/.5);return data(tr=-.25*L-delta*u,spread=1-.8*u,raise_left=1.12*sin(pi*u)**2)
 a=.75;b=a+.5+P/2;c=b+2.5*P;d=c+P/2+.5;i=d+.38
 if t<a:return data(breath=.7*sin(t*2*pi/a),spread=.2)
 if t<b:return clip('start',t-a)
 if t<c:
  p=.25+(t-b)/P;return data(p,1,tr=-delta-p*L)
 if t<d:
  pos,ro=clip('stop',t-c);pos['root']=(0,0,pos['root'][2]-delta-2.75*L);return pos,ro
 w,g,th=act(t-i);return data(breath=.55*sin((t-d)*pi),inspect=w,theta=th,gaze=g,tr=-3*L-2*delta,spread=.2)
def buildAnim(n,dur,loop):
 aa={'uuid':uid('clip/'+n),'name':n,'snapping':48,'length':dur,'loop':'loop' if loop else 'once','override':False,'animators':{}}
 ts=sorted(set([round(i/24,8) for i in range(floor(dur*24)+1)]+[round(dur,8)]));ss=[clip(n,t) for t in ts]
 for b in G:
  kv=[]
  for ch,ci in [('rotation',1),('position',0)]:
   values=[np.round(np.array(s[ci].get(b,[0,0,0]),dtype=float),5).tolist() for s in ss]
   if all(abs(x)<1e-6 for v in values for x in v):continue
   ids=range(len(ts)) if any(v!=values[0] for v in values[1:]) else [0]
   for j in ids:kv.append({'uuid':uid(f'{n}/{b}/{ch}/{j}'),'channel':ch,'data_points':[dict(zip('xyz',values[j]))],'time':ts[j],'interpolation':'linear','color':-1})
  if kv:aa['animators'][G[b]['uuid']]={'name':b,'type':'bone','keyframes':kv}
 return aa
anims=[buildAnim(*a) for a in [('idle',2,True),('walk',P,True),('start',P/2+.5,False),('stop',P/2+.5,False),('inspect_glass',4,False)]]
bb={'meta':{'format_version':'4.10','model_format':'free','box_uv':False},'name':'Vesna Emberglass | NPC-LAB-005','resolution':{'width':256,'height':128},'elements':E,'outliner':[G['root']],'textures':[{'path':'vesna-atlas.png','name':'vesna-atlas.png','folder':'','namespace':'','id':'0','uuid':uid('atlas'),'width':256,'height':128,'visible':True,'mode':'bitmap','saved':True,'internal':True,'source':'data:image/png;base64,'+base64.b64encode((O/'vesna-atlas.png').read_bytes()).decode()}],'animations':anims}
(O/'vesna-emberglass.bbmodel').write_text(json.dumps(bb,separators=(',',':'),ensure_ascii=False));(D/'take.json').write_text(json.dumps(buildAnim('showcase',10.7,False),separators=(',',':')))
print(len(E),'cuboids',len(G),'nodes')
