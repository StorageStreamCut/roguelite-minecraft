"""Rebuild Mara's authored cubes, sewn pixel atlas, Blockbench source and motion channels.
Python 3.11+, Pillow, NumPy, SciPy. Usage: python author_mara.py <private-work-folder>.
Original LastCitadel NPC laboratory character; does not touch the main mod.
"""
from pathlib import Path
import math as m, json,base64,uuid,random,io,sys
from PIL import Image,ImageDraw
from scipy.spatial.transform import Rotation as RR
O=Path(__file__).resolve().parent.parent;W=Path(sys.argv[1]).resolve();W.mkdir(parents=True,exist_ok=True)
uid=lambda s:str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel:npc/lab/mara/'+s))
P={k:v.split() for k,v in {
'skin':'844e45 a36450 ba7960 ce8e70 d8a180','face':'844e45 a36450 ba7960 ce8e70 d8a180','hair':'2c2d35 3b3e40 555951 77796a 969b82',
'cap':'342f3b 45404c 544f58 69636a 818078','plum':'3d2c3b 533247 6c4057 85546b 9b6477','coat':'253539 304548 3c5555 4b6661 668075','lining':'4a3339 62454a 77545b 926971 ab8082','collar':'3f4f4a 53665b 6a7e6a 7e9178 98a68c','linen':'726354 938574 aaa18b bdb8a2 d1c9b0','trouser':'33323a 44434b 514f54 636060 746f6b','boot':'332d32 443733 59453c 70594a 8a7057','mud':'46433f 56544a 666352 7e765e 93886f','leather':'452f2c 5d3d34 774c3d 94634a b78058','wood':'4e372d 624836 7a583b 9b744e b59566','straw':'716342 8d7950 a48e62 c2a779 dbbf8e','bronze':'463e38 685343 89745a ae9269 cfb481','iron':'343a3d 495558 637174 85918d a5afa4','flower':'663d40 92554d b46857 ca8c6b dfac84','leaf':'34453e 4d5c46 657558 81916b a1a77b','ash':'515550 686b60 7f8273 98998b abad99','slate':'383b40 494d53 5a6064 747b77 8d9387','emb':'334a48 456057 657b65 829473 a5ae8a'}.items()}
tex=Image.new('RGB',(256,256),'#302e31');uv={}
for ix,(n,colors) in enumerate(P.items()):
 x=ix%8*32;y=ix//8*32;c=[tuple(bytes.fromhex(v)) for v in colors];tile=Image.new('RGB',(32,32),c[2]);dr=ImageDraw.Draw(tile);rng=random.Random(301+ix)
 def tone(k,amt):return tuple(round(a*(1-amt)+b*amt) for a,b in zip(c[2],c[k]))
 for j in range(32):
  for i in range(32):
   h=rng.random();k=2
   if n in ('coat','plum','cap','linen','trouser','collar','emb','lining'):
    if (i%6,j%4) in ((0,0),(1,0),(3,2)) or h<.09:k=1
    if (i%8,j%5) in ((0,3),(1,3)) or h>.94:k=3
   elif n in ('wood','straw','hair'):
    k=1 if (i+j//8)%7 in (2,3) else (3 if i%7==6 else 2)
    if h>.92:k=min(4,k+1)
   else:k=1 if h<.13 else (3 if h>.83 else 2)
   tile.putpixel((i,j),tone(k,.36 if n in ('skin','face','coat','plum','cap','collar','linen','trouser','emb') else .57))
 if n in ['leather','boot','bronze','iron','slate','ash','mud','wood']:
  for k in range(9):
   i,j=rng.randrange(2,27),rng.randrange(2,29);dr.line((i,j,i+rng.randrange(1,5),j),fill=c[rng.choice([1,3,3,4])])
 if n=='emb':
  for i in range(-4,34,8):dr.line((i,14,i+3,11,i+6,14,i+3,17,i,14),fill=c[4])
  dr.line((0,8,31,8),fill=c[1]);dr.line((0,20,31,20),fill=c[3])
 if n in ('coat','plum','cap','collar','boot','lining'):
  for i,j,sw,sh in [(2,9,2,10),(19,14,2,7),(27,24,1,6)]:
   dr.line((i,j+sh,i+sw,j+sh-2,i+sw+1,j),fill=tone(0,.35));dr.line((i+1,j+sh,i+sw+2,j+sh-2),fill=tone(4,.25))
 if n=='hair':
  # Organized, silver-edged locks bend inward into the braid. Little loose pixel noise.
  dr.rectangle((0,0,31,31),fill=c[2])
  for xx,drift,hi in [(1,3,1),(8,2,2),(15,-2,2),(23,-3,1),(31,-5,2)]:
   dr.line((xx,0,xx,7,xx+drift,17,xx+drift-1,26,xx+drift-1,31),fill=tone(0,.64),width=2)
   dr.line((xx+2,1,xx+2,7,xx+drift+2,14),fill=tone(4,.48),width=hi)
   dr.line((xx+drift+1,19,xx+drift,26),fill=tone(3,.58),width=1)
 if n=='face':
  dr.rectangle((0,0,31,4),fill=c[1]);dr.polygon([(0,3),(5,5),(3,12),(0,14)],fill=c[0]);dr.polygon([(24,3),(31,3),(31,12),(28,10)],fill=c[1])
  for l,r,yy in ((4,12,10),(19,27,9)):
   dr.line((l,yy+1,l+3,yy,r,yy+1),fill=(83,75,68),width=2);dr.rectangle((l+1,yy+4,r-1,yy+5),fill=(226,196,160));dr.rectangle((l+4,yy+3,l+5,yy+6),fill=(54,64,59));dr.point((l+4,yy+3),fill=(219,222,193));dr.line((l+1,yy+7,l+4,yy+8,r-2,yy+7),fill=c[1])
  for yy,xs in [(18,[3,5,8,23,26]),(20,[5,8,24]),(23,[3,27]),(26,[7,25]),(28,[12,21])]:
   for i in xs:dr.point((i,yy),fill=c[1])
  dr.line((10,24,15,25,19,25,23,23),fill=(117,66,61));dr.line((13,26,19,26),fill=c[4]);dr.line((14,17,14,20,17,20),fill=c[1]);dr.line((11,3,16,2,22,3),fill=c[3])
 tex.paste(tile,(x,y));uv[n]=[x,y,x+32,y+32]
# Give short geometry a small piece of the lock tile, not a full head of hair on every cube.
hx,hy,_,_=uv['hair'];uv['hair_short']=[hx+5,hy+12,hx+13,hy+29]
tex.save(O/'Mara-atlas.png')
B={};E=[];geom=[];bones={}
def bone(k,p,x,y,z):
 B[k]=dict(name=k,uuid=uid('b:'+k),origin=[x,y,z],rotation=[0,0,0],children=[],export=True,isOpen=False,visibility=True);bones[k]=[p,[x,y,z]]
 if p:B[p]['children'].append(B[k])
def cube(k,n,pos,size,mat,rot=(0,0,0),front=None,top=None):
 idx=len(E);u=uid('cube:'+str(idx)+n);lo=[round(v-s/2,4) for v,s in zip(pos,size)];hi=[round(v+s/2,4) for v,s in zip(pos,size)]
 faces={f:dict(uv=uv[(front if f=='north' and front else top if f=='up' and top else mat)],texture=0) for f in ('north','south','east','west','up','down')}
 for face in faces.values():
  a,b,c,d=face['uv'];face['uv']=[c,b,a,d]
 E.append({'name':n,'uuid':u,'type':'cube','box_uv':False,'from':lo,'to':hi,'origin':list(pos),'rotation':list(rot),'visibility':True,'faces':faces});B[k]['children'].append(u);geom.append([k,n,pos,size,mat,rot,front,top])
bone('root',None,0,0,0);bone('pelvis','root',0,12.4,0);bone('torso','pelvis',0,12.6,0);bone('head','torso',0,22.2,0);bone('belt','torso',0,14.7,0);bone('back','torso',0,19,2.1)
for s,g in ((-1,'r'),(1,'l')):
 for k,p,y in [('upper','torso',21.1),('lower','upper_'+g,16.9),('grip','lower_'+g,12.8)]:bone(k+'_'+g,p,s*4.77,y,0)
 for k,p,y in [('thigh','pelvis',12.4),('shin','thigh_'+g,6.65),('shoe','shin_'+g,1.2)]:bone(k+'_'+g,p,s*2.00,y,0)
cube('head','weathered cheeks',(0,25.9,-.05),(6.7,7.3,6.2),'skin',front='face');cube('head','nose bridge',(0,25.32,-3.29),(1.2,1.65,.85),'skin');cube('head','nose tip',(0,24.75,-3.69),(1.45,.65,.82),'skin')
for s in (-1,1):
 cube('head','ear',(s*3.47,25.5,.1),(.72,2,1.3),'skin');cube('head','silver temple',(s*3.36,27.25,-1.7),(.35,2.3,1.65),'hair_short')
cube('head','braided nape',(0,25.38,2.73),(6.48,4.36,1.35),'hair')
for xx,yy,wide in [(-2.01,23.40,1.79),(-.39,23.14,1.61),(2.09,23.37,1.54)]:
 cube('head','turned-under silver lock',(xx,yy,3.04),(wide,1.25,1.03),'hair_short',(3,0,-6 if xx<0 else 6))

for i in range(4):cube('head','bound silver braid '+str(i),(1.4+(i%2)*.45,25.2-i*.78,3.55),(1.5-i*.14,1.05,1.28),'hair_short',(0,0,(-1)**i*12))
cube('head','cap lining',(0,28.8,.05),(7.2,1.45,6.55),'plum');cube('head','slouched felt crown',(-.53,29.52,.62),(6.55,1.65,5.88),'cap',(0,0,4));cube('head','cap rear fold',(-1.5,29.23,1.35),(4.5,1.25,4.5),'cap',(5,0,11));cube('head','copper mourning pin',(2.86,28.9,-2.87),(.98,.46,.39),'bronze',(0,0,22))
cube('torso','long charcoal working coat',(0,17.4,.15),(7.65,8.5,4.95),'coat');cube('torso','wine waistcoat',(0,17.5,-2.37),(3.2,7.2,.37),'plum')
for s in (-1,1):
 cube('torso','lapel facing',(s*1.72,19.5,-2.56),(.98,4.25,.44),'collar',(0,0,-s*16));cube('torso','under collar',(s*1.15,21.27,-1.19),(2.65,1.15,3.2),'linen',(0,0,s*7));cube('torso','side seam',(s*3.89,17.02,.16),(.23,6.2,.34),'collar');cube('torso','welt pocket',(s*2.57,15.46,-2.51),(1.6,.45,.28),'collar',(0,0,s*9))
for i in range(4):cube('torso','aged buttons',(.55,19.45-i*1.3,-2.74),(.41,.45,.27),'bronze')
cube('torso','shoulder cape back',(0,20,2.50),(8.64,3.68,.78),'collar');cube('torso','scalloped back yoke',(0,18.42,2.88),(6.95,.68,.26),'emb')
for s in (-1,1):cube('back','cypress sprig',(s*.64,20,3.0),(.38,1.85,.3),'bronze',(0,0,-s*26))
cube('back','cypress stem',(0,19.6,3),(.22,2.05,.26),'bronze');cube('belt','work belt',(0,14.33,.08),(7.98,1.15,5.22),'leather');cube('belt','brass clasp',(.8,14.33,-2.65),(1.15,.85,.31),'bronze');cube('belt','clasp inset',(.8,14.33,-2.85),(.57,.4,.16),'boot')
cube('belt','tablet pouch',(3.39,13.07,-1.94),(2.3,2.48,1.64),'leather',(0,0,-5));cube('belt','gabled flap',(3.39,13.65,-2.83),(2.18,.78,.26),'boot');cube('belt','pouch bead',(3.32,13.27,-3.01),(.40,.42,.18),'bronze');cube('belt','rag fold',(-2.66,12.87,-2.75),(1.57,2.65,.4),'linen',(0,0,8))
for s,g in [(-1,'r'),(1,'l')]:
 b='upper_'+g;t='lower_'+g;th='thigh_'+g;sh='shin_'+g;fo='shoe_'+g
 cube(b,'sleeve',(s*4.67,19.14,0),(2.53,4.14,3.55),'coat');cube(b,'half cape shoulder',(s*4.42,20.83,.08),(3.06,1.39,4.16),'collar',(0,0,s*-6));cube(b,'cape binding',(s*4.66,20.11,.03),(2.76,.36,3.90),'emb',(0,0,s*-6))
 cube(t,'cuffed forearm',(s*4.77,15.46,0),(2.43,3.21,3.14),'coat');cube(t,'mended cuff',(s*4.77,14.52,0),(2.64,.85,3.28),'linen');cube(t,'glove',(s*4.77,13.31,-.13),(2.18,1.63,2.74),'leather');cube(t,'thumb',(s*3.79,13.49,-.43),(.63,.98,1.23),'boot')
 cube(th,'trouser',(s*2,9.52,0),(3.13,5.58,3.7),'trouser');cube(th,'split coat tail',(s*2.07,10.96,.28),(3.59,3.86,4.37),'coat');cube(th,'worn outer tail',(s*2.08,9.10,.28),(3.44,.40,4.23),'emb');cube(th,'back skirt slit',(s*2.11,9.93,2.48),(3.09,3.61,.38),'lining');cube(th,'petal hem notch',(s*2.35,8.06,2.46),(2.55,.31,.32),'lining')
 cube(sh,'kneecap underlap',(s*2,6.52,-.1),(2.92,1.34,2.77),'trouser');cube(sh,'gaiter shaft',(s*2,4.19,.07),(3.08,4.87,3.43),'boot');cube(sh,'folded edges',(s*2,5.65,.05),(3.29,.87,3.65),'mud')
 for i in (0,1):cube(sh,'sturdy straps',(s*2,4.64-i*1.85,.04),(3.2,.42,3.56),'leather');cube(sh,'lateral gaiter loop',(s*3.59,4.64-i*1.85,-.33),(.2,.52,.73),'bronze')
 cube(fo,'shoe upper',(s*2,1.06,-.34),(3.24,1.55,4.42),'boot');cube(fo,'toe cap',(s*2,.74,-2.12),(3.20,.91,1.68),'mud');cube(fo,'stitched full sole',(s*2,.19,-.64),(3.40,.38,4.96),'boot');cube(fo,'heel welt',(s*2,.38,1.10),(3.29,.40,1.39),'leather')
# A single folded mourning cloth tucked under the back waistband; the lower end follows its thigh.
cube('thigh_r','folded ash cloth',(-2.25,11.56,2.77),(2.16,4.64,.42),'lining',(0,0,-5))
cube('thigh_r','narrow selvage',(-3.02,11.58,2.99),(.20,4.52,.13),'linen',(0,0,-5))
cube('thigh_r','cloth overlap',(-1.75,12.07,3.05),(1.01,3.67,.24),'plum',(0,0,-5))
cube('thigh_r','mourning stitch',(-2.05,10.22,3.16),(1.36,.19,.12),'bronze',(0,0,-5))
bone('reed_brush','grip_r',-4.77,12.85,-.1)
cube('reed_brush','ebon brush grip',(-4.77,12.12,-.78),(.84,3.25,.84),'wood',(-13,0,0));cube('reed_brush','brush crimp',(-4.77,10.61,-.41),(1.65,.95,1.24),'bronze')
for i in range(-3,4):cube('reed_brush','flared split reeds',(-4.77+i*.42,9.22+abs(i)*.08,-.13),(.48,2.70-abs(i)*.17,1.08),'straw',(-8,0,i*3))
for s in (-1,1):cube('torso','leaf of remembrance',(2.21+s*.44,20.75,-2.55),(.39,1.23,.38),'leaf',(0,0,-s*30))
for dx,dy in [(0,.45),(-.38,.1),(.37,.08),(0,-.27)]:cube('torso','rose petal',(2.21+dx,21.22+dy,-2.88),(.53,.50,.31),'flower',(0,0,dx*35))
cube('torso','rose centre',(2.21,21.24,-3.05),(.39,.4,.25),'bronze')
pi=m.pi;sin=m.sin;cos=m.cos;deg=m.degrees;period=1.30;d=13.1;stance=.60; speed=d/16/period
smooth=lambda t:t*t*(3-2*t)
s5=lambda t:t**3*(t*(t*6-15)+10)
def env(t,seq):
 for (a,ya),(b,yb) in zip(seq,seq[1:]):
  if a<=t<=b:return ya+(yb-ya)*s5((t-a)/(b-a))
 return seq[-1][1]
def pose(phase,activity=None,t=0):
 phase%=1;a=2*pi*phase;dy=-.64-.15*cos(2*a+.13);shift=.20*sin(a+.28)
 if activity:dy+=.02*sin(2*pi*t);shift+=.014*sin(2*pi*t)
 p={};po={'pelvis':[shift,dy,0.]};p['torso']=[-2.8+1.0*cos(2*a),-3.5*sin(a),-.8*sin(a)];p['head']=[1.6-.6*cos(2*a),2+2.65*sin(a),.7*sin(a+.1)]
 for sign,g,phaseoff in [(-1,'r',0),(1,'l',.5)]:
  q=(phase+phaseoff)%1; v=max(0,(q-stance)/(1-stance)); z=-d*stance/2+d*q-d*smooth(v)
  footup=1.62*sin(pi*v)**2
  ytar=1.20+footup;vx=-shift;vy=12.4+dy-ytar;sv=m.hypot(vy,vx);rr=m.hypot(sv,z);L1=5.75;L2=5.45
  k=-m.acos(max(-1,min(1,(rr*rr-L1*L1-L2*L2)/(2*L1*L2))))
  h=m.atan2(-z,sv)-m.atan2(L2*sin(k),L1+L2*cos(k));rzz=m.atan2(vx,vy)
  p['thigh_'+g]=[deg(h),0,deg(rzz)];p['shin_'+g]=[deg(k),0,0]
  chain=RR.from_euler('xyz',p['thigh_'+g],degrees=True)*RR.from_euler('xyz',p['shin_'+g],degrees=True)
  ankle=RR.from_euler('x',7*sin(2*pi*v)*sin(pi*v)**2,degrees=True);p['shoe_'+g]=list((chain.inv()*ankle).as_euler('xyz',degrees=True))
  p['upper_'+g]=[8-(6 if g=='r' else 13)*cos(2*pi*q),0,sign*(8.2 if g=='r' else 3.8)];p['lower_'+g]=[13+(4 if g=='l' else 2)*sin(2*pi*q),0,-sign*3];p['grip_'+g]=[-4,sign*4,sign*(6.5 if g=='r' else 1.1)]
 if activity:
  b=sin(2*pi*t);p['torso'][0]+=.78*b;p['head'][1]+=2*b;p['upper_l'][0]+=1.45*b;p['lower_l'][0]-=.8*b;p['grip_r'][1]+=1.4*b
 if activity=='inspect_reeds':
  f=env(t,[(0,0),(.16,.29),(.34,1),(.67,1),(.82,.43),(1,0)]);tw=env(t,[(0,0),(.34,0),(.47,1),(.62,-.48),(.82,0),(1,0)])
  p['head'][0]-=13*f;p['head'][1]-=14*f;p['torso'][1]-=5.8*f;p['upper_r'][0]+=51*f;p['upper_r'][2]+=1.2*f;p['lower_r'][0]+=49*f;p['grip_r'][0]+=18*f;p['grip_r'][1]+=42*tw;p['upper_l'][0]-=4*f
 if activity=='silent_salute':
  f=env(t,[(0,0),(.20,.72),(.32,1),(.65,1),(.86,.23),(1,0)]);bow=env(t,[(0,0),(.23,.18),(.43,1),(.64,.94),(.90,.02),(1,0)])
  p['torso'][0]-=7.7*bow;p['head'][0]-=11.5*bow;p['head'][1]-=4.5*bow;import numpy as np
  a0=np.array([0.,-1.,0.]);goal=np.array([-2.2,-1.23,-4.28]);ln=np.linalg.norm(goal);axis=goal/ln;pref=np.array([1.,-.9,.24]);out=pref-axis*np.dot(axis,pref);out/=np.linalg.norm(out);l1,l2=4.2,3.59;z=(ln*ln+l1*l1-l2*l2)/(2*ln);elbow=axis*z+out*m.sqrt(l1*l1-z*z)
  def aim(vec):
   vec=vec/np.linalg.norm(vec);normal=np.cross(a0,vec);return RR.from_rotvec(normal/np.linalg.norm(normal)*m.acos(np.dot(a0,vec)))
  shoulder=aim(elbow);fore=shoulder.inv()*aim(goal-elbow)
  for bone,dest in [('upper_l',shoulder),('lower_l',fore)]:
   base=RR.from_euler('xyz',p[bone],degrees=True);p[bone]=list((base*RR.from_rotvec((base.inv()*dest).as_rotvec()*f)).as_euler('xyz',degrees=True))
  p['upper_l'][0]+=13*sin(pi*f);p['upper_l'][2]+=10*sin(pi*f);p['grip_l'][0]+=4*f;p['upper_r'][0]-=2.3*bow
 return p,po
lengths={'idle':3.2,'start_walk':2*period,'walk':period,'stop_walk':2*period,'inspect_reeds':3.8,'silent_salute':4.3}
def sample(name,sec):
 r=max(0,min(1,sec/lengths[name]))
 if name=='walk':return pose(r)
 if name=='start_walk':return pose(r*r)
 if name=='stop_walk':return pose(2*r-r*r)
 return pose(0,name,r)
def displacement(name,sec):
 r=max(0,min(1,sec/lengths[name])); return d*({'walk':r,'start_walk':r*r,'stop_walk':2*r-r*r}.get(name,0))
actions=[];raw={}
for name,length in lengths.items():
 n=round(length*48); series=[]; anim={}
 for i in range(n+1):
  sec=i*length/n;p,po=sample(name,sec);series.append({'t':round(sec,6),'r':{k:[round(float(q),6) for q in v] for k,v in p.items()},'p':{k:[round(float(q),6) for q in v] for k,v in po.items()},'travel':round(displacement(name,sec),6)})
 for k in sorted(set(series[0]['r'])|set(series[0]['p'])):
  kfs=[]
  for j,f in enumerate(series):
   for chan,key in [('rotation','r'),('position','p')]:
    if k not in f[key]:continue
    kfs.append(dict(channel=chan,uuid=uid(f'{name}:{j}:{k}:{chan}'),time=f['t'],color=-1,interpolation='linear',data_points=[dict(zip('xyz',f[key][k]))]))
  anim[B[k]['uuid']]={'name':k,'type':'bone','rotation_global':False,'keyframes':kfs}
 actions.append(dict(uuid=uid('action:'+name),name=name,loop='loop' if name in ('walk','idle') else 'once',length=length,snapping=48,override=False,animators=anim));raw[name]=series
buf=io.BytesIO();tex.save(buf,format='PNG');bb=dict(meta=dict(format_version='4.10',model_format='free',box_uv=False),name='NPC-007 · Mara of the Yew Steps',resolution={'width':256,'height':256},elements=E,outliner=[B['root']],animations=actions,textures=[dict(name='Mara-atlas.png',id='0',uuid=uid('texture'),mode='bitmap',source='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode())]);(O/'Mara.bbmodel').write_text(json.dumps(bb,ensure_ascii=False,separators=(',',':')))
(W/'rig.json').write_text(json.dumps({'bones':bones,'geom':geom,'actions':raw,'UV':uv,'lengths':lengths,'speed':speed}))
print(len(E),'cubes',len(B),'nodes',len(actions),'motions',O)
