"""Four Oaths. Authoring dimensions in bind space. Export local nodes, BB and PNG."""
import json,base64,uuid,random,math
from pathlib import Path
from PIL import Image,ImageDraw
A=Path('src/main/resources/assets/lastcitadel'); art=Path('art/classes'); geo=A/'figures/classes'; tex=A/'textures/entity/classes'; ui=A/'textures/gui/classes'
for d in (art,geo,tex,ui):d.mkdir(parents=True,exist_ok=True)
heroes={'warrior':('sword_shield','9f2734 531e30 e9513e 54637a a5b7c7'), 'ranger':('short_bow dagger','236155 173638 78e4bd 584035 99704a'), 'mage':('staff','483872 241e46 75dbff 423955 8c85b1'), 'priest':('wand','ebd3a6 883134 ffc652 404962 b0a794')}
base='171722 302733 b77a39 f2c373 d5e5e3 70422b 392124 fff6d3 633337'.split()
# ink, leather, brass, highlight, silver, wood, dark wood, light, red; mantle, shade, jewel, steel, bevel
I,L,G,H,S,W,D,F,R,C,K,J,M,B=range(14)
def sub(a,b):return [round(x-y,4) for x,y in zip(a,b)]
def build(name):
 kit,colors=heroes[name];pal=base+colors.split();rng=random.Random(name);atlas=Image.new('RGB',(256,256));paint=ImageDraw.Draw(atlas)
 for i,col in enumerate(pal):
  c=bytes.fromhex(col)
  for y in range(32):
   for x in range(32):
    t=rng.choice([-9,-4,0,0,1,4,8])+rng.choice([0,0,0,0,11])+(3 if (x+y)%7==0 else 0)
    if i in (G,H,S,M,B): t+=round(9*math.cos((x+y*.42)*.62))
    if i in (W,D,L): t+=round(7*math.sin(x*1.2+y*.1))
    if i in (C,K): t+=4*((x+y)%2)
    if i in (J,F): t+=12
    paint.point((i%8*32+x,i//8*32+y),tuple(min(255,max(0,v+t)) for v in c))
 atlas=atlas.crop((0,0,256,64));atlas.save(tex/f'{name}.png')
 n=None;nodes={};piv={};pose={};neutral={};groups={};elements=[]
 def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel/oaths/'+name+'/'+s))
 def node(key,parent,pos,rot=(0,0,0),show=None):
  nonlocal n
  n=key;piv[n]=pos;nodes[n]=dict(parent=parent,offset=sub(pos,piv.get(parent,(0,0,0))),boxes=[]);neutral[n]=rot;pose[n]=show or rot
  groups[n]=dict(name=n,uuid=uid(n),origin=pos,rotation=rot,children=[],isOpen=False)
  if parent:groups[parent]['children'].append(groups[n])
 def q(x,y,z,a,b,c,m,r=0,rx=0,ry=0):
  size=[a,b,c];ctr=[x,y,z];rot=[rx,ry,r];u=m%8*32;v=m//8*32
  uv={}
  for side,w,h in zip('north south east west up down'.split(),[a,a,c,c,a,a],[b,b,b,b,c,c]):
   w,h=[max(1,min(32,round(t*2))) for t in (w,h)];xx=u+rng.randint(0,32-w);yy=v+rng.randint(0,32-h);uv[side]=[xx,yy,xx+w,yy+h]
  ref=uid(str(len(elements)));groups[n]['children'].append(ref)
  nodes[n]['boxes'].append(dict(center=sub(ctr,piv[n]),size=size,rotation=rot,uv=uv))
  elements.append({'type':'cube','uuid':ref,'name':n+'_%03d'%len(elements),'origin':ctr,'rotation':rot,'from':sub(ctr,[i/2 for i in size]),'to':sub(ctr,[-i/2 for i in size]),'faces':{k:dict(uv=b,texture=0) for k,b in uv.items()}})
 def gem(x,y,z,d,m=J):
  q(x,y,z,d,d,.42,G,45);q(x,y,z-.24,d*.68,d*.68,.3,m,45);q(x-.09*d,y+.13*d,z-.42,d*.26,d*.26,.1,F,45)
 def stud(x,y,z):q(x,y,z,.42,.42,.3,H,45)
 war,ran,mag,pri=[name==k for k in heroes];heavy=war or pri
 node('root',None,(0,0,0),show=(0,-5 if ran else 4,0));node('torso','root',(0,12,0),show=(0,7 if war else -3,0))
 q(0,17,0,8,10,4.6,K);q(0,19.7,0,9,5.7,5,M);q(0,22,0,8.4,2,5.6,L)
 for i in range(3):
  y=15.5+i*1.42;q(0,y,0,8+i*.32,1.75,5.3+i*.2,M if heavy else K);q(0,y-.61,0,8.1+i*.32,.24,5.45+i*.2,B if heavy else L)
 for s in [-1,1]:
  q(s*2.25,20,-2.63,4.36,3.85,.94,M if heavy or ran else K,s*7);q(s*2.32,18.4,-3.16,4.3,.36,.22,B,s*10)
  q(s*2,20.4,-3.25,4.6,.48,.4,G if not ran else W,s*32);q(s*2,20.73,-3.42,4.55,.12,.18,H,s*32)
  for y in (16,17.5):stud(s*3.45,y,-3)
  q(s*3,12,0,3.35,4,5.7,M if heavy else K,s*10);q(s*3.26,10.38,0,3.45,.46,5.94,G if heavy else W,s*10)
  # overlapping cloak folds
  for j in range(3):
   length=(15 if ran else 19)-j*1.25+(s if ran else 0)
   q(s*(1+j*2),22-length/2,4.6,2.6,length,.9,K if j==1 else C,s*(j*3),-12)
   q(s*(1+j*2+length*.5*math.sin(math.radians(j*3))),22.4-length,4.6+length*.098,2.65,.48,1.02,G if j!=1 else L,s*j*3,-12)
 q(0,13.82,0,9.3,1.68,6.2,D);q(0,13.93,-3.15,8.9,.85,.22,W);gem(0,13.87,-3.46,1.8)
 length=5 if ran else 8 if war else 11
 q(0,13-length/2,-3.03,3.83,length,.55,C,0,5);q(0,13.5-length,-3.1-length*.043,3.95,.48,.65,G);gem(0,15-length,-3.62-length*.043,1.02,K)
 for s in [-1,1]:q(s*1.67,13-length/2,-3.37,.19,length,.2,G,0,5)
 if ran:
  q(.2,18,-3.68,1.22,12,.38,W,-43);q(-.3,18.5,-3.88,.2,11,.2,G,-43)
 q(0,22.1,0,10,2.1,6.5,C);q(0,22.96,0,9.6,.55,6.8,K);gem(0,20.8,-3.84,2.15)
 node('back','torso',(0,20,3));
 if ran:
  q(3,20,5,4,13,3.6,D,-23);q(5.33,25.5,5,4.4,1.25,4,W,-23)
  for i in range(4):
   x=4.3+i*1.12;y=28+(i%3)*.74;q(x,y,5,.31,7,.34,W,-23);q(x+1,y+2,5,.87,2.6,.66,C if i%2 else B,-23)
 node('belt','torso',(0,14,-3));q(-3.45,13,-3.36,2.35,2.6,1.25,W);q(-3.45,13.6,-4,2.5,.9,.42,D);stud(-3.45,13.3,-4.33)
 node('head','torso',(0,23,0),show=(3,-12 if war else -7,-3 if mag else 0));q(0,27.1,0,7.8,8.25,7.4,I)
 for s in [-1,1]:
  q(s*1.82,27.4,-4.06,2.27,.78,.33,J,s*8);q(s*1.33,27.42,-4.29,.77,.59,.2,F)
  q(s*2,28.34,-3.98,3.75,.64,.67,M if war else K,s*9)
 if war:
  q(0,26.5,3.8,8,6,1,M)
  q(0,29.99,0,8.8,4.18,8.5,M);q(0,32,0,7.3,1.24,7.5,B);q(0,28.36,0,9.2,.51,8.99,G)
  for s in [-1,1]:
   q(s*3.96,26,0,1.33,5.7,8.2,M);q(s*2.16,25.14,-4,3.62,3.08,.89,B,s*12)
   for i in range(3):q(s*(1+i*.86),25+i*.18,-4.49,.35,1.94,.2,I,s*9)
   q(s*3.14,29.94,-4.35,.45,3.13,.4,G,-s*17);stud(s*3,29,-4.7)
  q(0,28.42,-4.38,1.05,7.74,.89,G);q(0,28,-4.88,.32,6.75,.21,H);gem(0,30,-4.85,1.69,C)
  q(0,32.4,0,2,1.6,7,G);q(0,34.25,.35,1.85,3,6,C,0,17);q(0,34.55,4,1.72,2.37,5,C,0,33);q(0,31.4,6.55,1.56,6.75,1.9,K,0,-18)
 else:
  hood=K if pri else C
  q(0,27.3,3.94,8.8,7.35,1.4,hood)
  q(0,29.8,.4,9.5,5.1,9.25,hood);q(0,32.26,.45,7.7,1.56,8,hood)
  for s in [-1,1]:
   q(s*4.35,27,.27,1.69,8.29,8.97,hood,s*7);q(s*4.05,26.4,-4.15,.56,6.9,.62,G if not ran else M,s*7)
   q(s*2.3,29.63,-4.33,5.6,2.95,1.92,hood,-s*19);q(s*2.33,28.56,-5.29,5.1,.42,.36,G if not ran else B,-s*19)
  if ran:
   for i in range(3):q(0,23.86+i*.71,-3.83,7-i*.19,1.18,.99,K if i%2 else C,(-1)**i*6)
   q(0,32.4,2,5,2.64,6,C,0,15);gem(-3.42,29.26,-5.5,1.18)
  if mag:
   q(0,33,1,7,3,7,K,0,16);q(.8,35,2,4.9,3,5,C,-23,24);q(2.55,36,3,3.5,2.3,3,C,-24);gem(0,30.5,-5.21,1.88)
   for s in (-1,1):
    for i in range(3):q(s*(2+i*.73),25.8-i*.58,-4,.21,1.1+i,.22,G)
  if pri:
   q(0,31,0,9.8,1.7,9.6,G);q(0,32,0,8.75,3.8,8.5,C);q(0,33.34,-4.66,4.86,4.86,1,C,45);q(0,32.25,-5.26,.76,7,.33,G);gem(0,31.22,-5.63,2.28,R)
   for s in [-1,1]:
    q(s*3.4,32.55,-4.62,1,5,1,H,-s*20);q(s*2.25,25,-3.99,2.7,2.66,.84,B,-s*15)
   q(0,24.43,-4.21,3,3.82,1,C);q(0,23,-4.21,1.71,3,1.19,C)
 for s,side in [(-1,'r'),(1,'l')]:
  x=s*2.38;node('thigh_'+side,'root',(x,12,0),show=(s*9,0,s*4));q(x,9,0,4.1,6,4.45,L)
  node('shin_'+side,'thigh_'+side,(x,6,0),show=(9,0,0));q(x,3.4,0,4.15,5.5,4.6,M);q(x,1,-.59,4.36,2,6,D);q(x,.37,-.59,4.54,.71,6.2,I);q(x,1.48,-2.18,4.48,1.33,3,B if heavy else W)
  for y in [2.15,4.94]:q(x,y,0,4.44,.56,4.99,G if heavy else W)
  q(x,6,-2.35,3.29,3.29,1,M,45);stud(x,6,-3)
  x=s*6.5;node('upper_'+side,'torso',(x,21,0),show=(9 if s<0 else 5,0,s*12));q(x,18.3,0,3.73,6.5,4.2,K)
  for i in range(3):
   w=(6.8 if war else 5.45)-i*.59;y=19+i*1.43
   q(x,y,0,w,2.42,w+.6,M if heavy else C,s*-10);q(x+s*.13,y-.9,0,w+.22,.46,w+.88,G if heavy else B,-s*10)
  gem(x,20.4,-3.77 if war else -3.15,1.45)
  node('lower_'+side,'upper_'+side,(x,15.6,0),show=(37 if s<0 else 24,0,0));q(x,13.42,0,3.74,4.75,4.19,M);q(x,10.39,0,3.45,3.17,3.93,L)
  for y in [11.8,14.91]:q(x,y,0,4.15,.72,4.56,G if heavy else W)
  for i in range(3):q(x,9.51+i*.76,-1.93,3,.57,.44,M)
  node('grip_'+side,'lower_'+side,(x,10.45,0));
  if s>0 and not (war or ran):continue
  item=kit.split()[0] if s<0 else ('shield' if war else 'dagger')
  node(item,'grip_'+side,(x,10.45,0),rot=(0,0,-s*21),show=(-53 if s<0 else -32,0,-s*(18 if ran and s<0 else 37 if war and s<0 else 32 if s<0 else 23)))
  if war and s>0:
   q(x,11,-2,2,2,5,D)
   for i in range(-4,5):
    h=14-abs(i)*1.47;q(x+i*1.29,17-h/2,-4+abs(i)*.28,1.32,h,1.24,M);q(x+i*1.29,17-h,-4+abs(i)*.28,1.39,.94,1.59,G)
   q(x,17,-3.53,12.4,.99,2,G);q(x,11,-4.72,1,13,.5,G);gem(x,11,-5.2,4.25,C)
   for t in [-1,1]:
    q(x+t*3.11,12.68,-4.83,5.1,.66,.66,H,t*29);q(x+t*5.46,13,-3.23,.65,8,1.68,G);stud(x+t*4.42,15.51,-4)
  elif ran and s<0:
   node("bow_limb",item,(x,10.45,0),show=(0,-115,0))
   q(x,10,0,.94,6,1,W);q(x,10,3.12,.19,19,.2,H)
   for t in [-1,1]:
    q(x,10+t*5,-.76,1.23,6,1.19,W,0,-t*18);q(x,10+t*8.7,.72,1.08,5.25,1.08,B,0,t*57);q(x,10+t*9.65,2.97,.91,1.32,1,G);q(x,10+t*2.68,-.38,1.24,.77,1.44,G);q(x,10+t*7.47,-1.18,1.36,1.34,1.44,H,0,38)
  elif war or ran:
   h=14 if war else 7;q(x,10,0,1,6,1,D);q(x,7,0,1.55,1.55,1.45,G,45);q(x,13,0,6 if war else 4,.94,1.42,G);gem(x,13,-.84,1.5)
   q(x,13.6+h/2,0,2.2,h,.64,S);q(x,13.6+h/2,-.36,1.26,h,.18,B);q(x,13.6+h/2,-.5,.34,h,.13,M);q(x,13.56+h,0,1.55,1.55,.65,S,45)
  else:
   h=26 if mag else 19;q(x,h/2+2,0,1.05,h,1.08,D);q(x,2,0,1.38,1.85,1.36,G);q(x,h,0,1.55,3,1.6,G);gem(x,h+4,0,3.86)
   for t in [-1,1]:
    q(x+t*1.82,h+2,0,.82,5,1.16,G,-t*42);q(x+t*3,h+4.76,0,.77,3.76,1,G,t*15);stud(x+t*2.67,h+6.6,0)
   if pri:
    for ang in (0,45,90,135):q(x,h+4,.52,.56,10 if ang%90==0 else 8,.68,H,ang)
    gem(x,h+4,-.57,2.46,R)
 data=dict(id='lastcitadel:'+name,units=16,atlas=[256,64],texture='lastcitadel:textures/entity/classes/'+name+'.png',nodes=nodes,poses=dict(neutral=neutral,presentation=pose))
 bb=dict(meta=dict(format_version='4.10',model_format='free',box_uv=False),name=name,resolution=dict(width=256,height=64),elements=elements,outliner=[groups['root']],textures=[dict(name=name+'.png',id='0',uuid=uid('tex'),mode='bitmap',source='data:image/png;base64,'+base64.b64encode((tex/f'{name}.png').read_bytes()).decode())])
 for d,f in [(data,geo/f'{name}.json'),(bb,art/f'{name}.bbmodel')]:f.write_text(json.dumps(d,separators=(',',':'))+'\n',encoding='utf8')
 print(name,len(elements))
if __name__=='__main__':
 for key in ("ranger","priest"):build(key)
