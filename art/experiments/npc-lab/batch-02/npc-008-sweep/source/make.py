from pathlib import Path
import os
import math, json,base64,uuid,sys,hashlib
from PIL import Image,ImageDraw
W=Path(os.environ['NPC008_WORK']).resolve()
OUT=Path(os.environ['NPC008_OUT']).resolve()
sys.path.insert(0,str(W/'ref/tools/npc'))
import workshop,paint
workshop.TEX=OUT; workshop.ART=OUT
N='sweep'; F=workshop.Figure(N,5.25,2.14,22.55,11.8,16.35,12.85)
def nod(n,p,o): F.node(n,p,o)
def box(n,label,x,y,z,w,h,d,m,rx=0,ry=0,rz=0,**kw): F.at(n)(label,x,y,z,w,h,d,m,rx=rx,ry=ry,rz=rz,**kw)
def seg(n,label,a,b,width,depth,mat):
 dx,dy,dz=[b[i]-a[i] for i in range(3)]; h=(dx*dx+dy*dy+dz*dz)**.5
 rx=math.degrees(math.asin(dz/h)); rz=math.degrees(math.atan2(-dx,dy)); c=[(a[i]+b[i])*.5 for i in range(3)]
 box(n,label,*c,width,h,depth,mat,rx=rx,rz=rz)
for n,p,o in [('coat','torso',(0,16.8,0)),('scarf','torso',(0,21.5,0)),('cap','head',(0,27.7,0)),('hair','head',(0,27.4,0)),('rodcase','back',(0,17.1,2.85)),('flue_brush','grip_r',(-5.25,12.85,-.4))]:
 nod(n,p,o)
box('torso','twill waist',0,15.2,0,6.90,6.7,4.35,'ink',north='vfront')
box('torso','shoulder yoke',0,19.65,.06,7.84,3.8,4.75,'dusk',north='yoke')
box('torso','neck',0,22.17,.03,3.45,2.0,3.2,'skin_i')
box('coat','storm lapel right',-1.75,19.60,-2.39,2.8,3.05,.48,'azure',rz=-11,north='seam')
box('coat','storm lapel left',1.64,19.42,-2.42,2.7,3.70,.47,'azure',rz=14,north='seam')
box('coat','waistcoat fly',-.44,16.24,-2.26,.45,4.56,.36,'ash')
for i in range(4):box('coat','copper toggle '+str(i),.01,17.8-i*1.14,-2.61,.62,.34,.34,'brass')
box('belt','wide climbing belt',0,12.95,-.01,7.03,1.14,4.67,'hide',around='welt')
box('belt','antique brass buckle',.5,12.98,-2.43,1.38,.83,.3,'brass',north='buckle')
box('belt','tool satchel',3.24,11.48,.13,2.28,3.04,3.14,'russet',rz=-4,north='patch')
box('belt','pouch gusset',3.38,12.15,-1.47,2.38,1.04,.42,'oak')
box('belt','pouch pin',3.33,11.99,-1.75,.39,.39,.18,'brass')
box('coat','shoulder strap at chest',.15,17.05,-2.65,.92,9.3,.28,'oak',rz=-31,north='stitch')
box('coat','back retaining strap',-.17,17.1,2.64,.94,9.25,.25,'hide',rz=31,north='stitch')
box('coat','strap keeper',1.38,18.86,-2.85,1.16,.5,.36,'brass',rz=-31)
box('scarf','loose neckerchief',0,21.84,-.07,6.15,1.63,4.85,'rust',around='scarf')
box('scarf','neckerchief knot',-1.68,21.27,-2.46,1.7,1.15,1.05,'clay',rz=-13)
box('scarf','fork of scarf',-1.98,20.21,-2.68,1.17,1.93,.36,'clay',rz=-19,north='stitch')
box('head','painted face',0,25.15,-.02,6.65,5.75,5.89,'skin_i',north='face_sweep',east='temple',west='temple')
box('head','nose',-.02,24.78,-3.04,1.17,1.08,.72,'skin_i')
for j,(x,s) in enumerate([(-3.30,'R'),(3.30,'L')]):
 box('head',s+' ear',x,25.04,-.05,.64,1.53,1.27,'skin_i',north='temple')
 box('hair',s+' sideburn',x*.99,26.24,.42,.55,2.2,1.62,'curl')
box('hair','shaggy nape',0,25.96,2.69,6.53,3.81,.94,'curl')
box('hair','forelock',-1.8,27.33,-2.91,2.28,1.14,.55,'beard',rz=7)
box('cap','low crown',-.27,28.41,.5,7.38,1.77,6.33,'dusk',rz=5,around='herring')
box('cap','sloping crown',-.52,29.33,.75,5.93,.74,4.95,'azure',rz=5,around='herring')
box('cap','felt band',-.04,27.82,-.04,7.05,.73,6.40,'ink',around='welt')
box('cap','soft peak',.24,27.88,-3.29,6.74,.40,1.72,'hide',rx=-7)
box('cap','crown button',-.60,29.79,.73,.82,.22,.71,'pewter')
for t,s in [(-1,'r'),(1,'l')]:
 x=t*2.14; k=t*2.36
 nod('shoe_'+s,'shin_'+s,(k,1.62,-.13))
 box('thigh_'+s,'breeches '+s,x,9.52,.18,3.55,4.95,3.72,'moss',around='trouser')
 box('thigh_'+s,'coat tail '+s,x,10.94,1.89,3.00,2.55,.55,'dusk',rz=4*t,north='herring')
 box('thigh_'+s,'cuff gusset '+s,k,7.66,.08,3.67,1.28,3.75,'moss',around='welt')
 box('shin_'+s,'hose '+s,k,4.55,.06,2.97,5.08,2.98,'ash')
 box('shin_'+s,'leather knee '+s,k,6.07,-1.53,2.78,1.48,.48,'sable',north='patch')
 box('shin_'+s,'boot shaft '+s,k,3.53,.02,3.12,2.93,3.28,'hide')
 box('shin_'+s,'rolled boot top '+s,k,4.93,.02,3.42,.65,3.49,'russet')
 box('shin_'+s,'boot fastening '+s,k+1.55*t,3.79,-.08,.25,.58,1.08,'brass')
 box('shoe_'+s,'welted shoe '+s,k,1.32,-.37,3.25,1.86,4.29,'hide')
 box('shoe_'+s,'toe cap '+s,k,.86,-1.65,3.36,.98,2.35,'sable',north='welt')
 box('shoe_'+s,'stacked sole '+s,k,.24,-.60,3.54,.48,4.83,'tar')
 x=t*5.25
 box('upper_'+s,'coat sleeve '+s,x,19.13,0,2.94,3.83,3.87,'azure',around='herring')
 box('upper_'+s,'sleeve head '+s,x,20.51,.05,3.1,1.04,3.99,'dusk')
 box('upper_'+s,'seamed elbow '+s,x,17.43,.30,2.91,1.13,3.48,'dusk')
 box('lower_'+s,'undersleeve '+s,x,15.73,-.03,2.62,2.19,2.98,'ash',around='trouser')
 box('lower_'+s,'cuff '+s,x,14.61,-.10,2.76,.76,3.02,'ink',around='welt')
 box('lower_'+s,'fingerless gauntlet '+s,x,13.43,-.14,2.54,1.76,2.49,'sable')
 box('lower_'+s,'knuckle edge '+s,x,12.61,-.50,2.30,.58,1.92,'skin_i',north='soot')
 box('lower_'+s,'thumb patch '+s,x-t*1.17,13.06,-.69,.55,.95,1.12,'hide')
for j,(x,h) in enumerate([(-1.3,29.8),(-.28,31.15),(.73,29.25)]):
 a=(x-1.40,11.5,3.52+(j%2)*.62); b=(x+3.95,h,6.45+(j%2)*.62)
 seg('rodcase','bound ash rod '+str(j),a,b,.59,.56,'oak')
 seg('rodcase','threaded ferrule '+str(j),(b[0]-.15,b[1]-.71,b[2]-.12),b,.71,.67,'brass')
box('rodcase','rod quiver',-.65,16.43,3.84,3.52,7.68,2.2,'hide',rz=-17,around='patch')
box('rodcase','dulled top hoop',.20,19.81,3.83,3.65,.59,2.36,'pewter',rz=-12)
box('rodcase','case bottom',-1.43,12.72,3.77,3.61,.63,2.21,'sable',rz=-12)
box('rodcase','registered flue tag',-.14,17.41,5.00,1.44,1.91,.20,'brass',rz=-15,south='tag')
box('cap','cap repair stitch',3.24,28.46,.32,.20,.63,2.38,'ash',around='herring')
box('belt','habitually folded wiping rag',2.92,10.05,-1.43,1.79,1.96,.29,'ash',rz=-5,north='soot')
a=(-5.38,13.1,-.60); b=(-8.05,6.55,-3.55)
seg('flue_brush','oiled handle',a,b,.70,.70,'oak')
seg('flue_brush','ferrule',(-7.74,7.26,-3.24),b,1.06,1.04,'brass')
for ring,(y,r) in enumerate([(6.17,2.23),(5.61,2.46),(5.16,2.08)]):
 for k0 in range(13):
  q=(2*math.pi*k0/13)+ring*.29
  x=-8.10; z=-3.6
  seg('flue_brush',f'spring tine {ring}.{k0}',(x,y+.10,z),(x+1.10*r*math.cos(q),y-.62-.28*(k0%2),z+1.10*r*math.sin(q)),.30,.36,'oil' if (k0+ring)%3 else 'steel')
box('flue_brush','brush spine',-8.1,5.76,-3.6,.89,1.68,.92,'iron')
def painter(c,w,h,side,seed,motif=None):
 m=motif if motif not in ('face_sweep','herring','vfront','yoke','seam','scarf','stitch','patch','trouser','temple','welt','soot','buckle','tag') else None
 im=paint.pigment(c,w,h,side,seed,m); d=ImageDraw.Draw(im); rgb=paint.rgb
 if motif=='face_sweep':
  P=lambda pts, color:d.polygon(pts,fill=color)
  P([(0,3),(7,1),(14,2),(14,5),(10,6),(9,9),(5,9),(4,16),(2,16),(2,21),(0,21)],'#514140')
  P([(1,8),(5,7),(8,9),(12,8),(12,11),(9,12),(7,14),(3,13),(2,17),(0,17)],'#766054')
  P([(23,0),(30,0),(31,3),(31,11),(29,9),(27,7),(26,4),(22,4)],'#694d36')
  for x,y,a in [(6,11,0),(20,10,1)]:
   d.rectangle((x,y,x+6,y+1),fill='#48352f');d.point((x+1,y-1),fill='#7c5039')
   d.rectangle((x,y+3,x+5,y+5),fill='#d8bea0');d.rectangle((x+2,y+3,x+4,y+5),fill='#49514a');d.point((x+3,y+3),fill='#252e31');d.line((x,y+6,x+4,y+6),fill='#ab7052')
  d.line((15,15,14,21),fill='#b37353',width=2);d.line((15,20,18,20),fill='#dda37c')
  d.line((10,25,16,25),fill='#754c42',width=1); d.line((17,24,21,24),fill='#754c42'); d.line((13,27,17,27),fill='#d39a79')
  for x,y in [(2,21),(4,19),(5,22),(7,20),(9,19),(1,23),(24,17),(25,18),(26,18),(24,27),(22,28),(8,28),(11,29)]:d.point((x,y),fill='#92674e')
 elif motif=='herring':
  for y in range(2,h-1,4):
   for x in range(1,w-2,5):
    d.point((x,y),fill=rgb(c,13)); d.point((x+1,y+1),fill=rgb(c,7))
 elif motif in ('stitch','welt','seam','trouser'):
  d.line((0,max(0,h-2),w-1,max(0,h-2)),fill=rgb(c,-18))
  if w>3:
   for x in range(1,w-1,4): d.line((x,h-2,min(w-1,x+1),h-2),fill=rgb(c,22))
 elif motif=='scarf':
  for y in [1,h-2]:
   d.line((0,y,w-1,y),fill=rgb('ochre',-2))
   for x in range(1,w,5):d.point((x,y),fill=rgb('cream',-12))
 elif motif=='vfront':
  for y in range(3,h-2,5):d.line((w//2,y,w//2+2,min(h-1,y+1)),fill=rgb('ash',-16))
 elif motif=='tag':
  if min(w,h)>3:d.line((1,h-2,1,1,w-2,1),fill=rgb('hide',-7));d.point((w-2,h-2),fill=rgb('cream',-9))
 elif motif=='buckle' and w>2 and h>2: d.rectangle((1,1,w-2,h-2), fill=rgb('sable',-8))
 elif motif=='patch':
  for y in range(1,h-1,3):d.point((1,y),fill=rgb(c,28)); d.point((w-2,y),fill=rgb(c,22))
 elif motif=='soot' or motif=='temple':
  for j in range(max(1,w*h//20)):
   x=(j*7+2)%w;y=(j*3+1)%h;d.point((x,y),fill=rgb('ash',-16))
 return im
atlas=workshop.paint([F],'sweep-atlas.png',(512,256),painter=painter)
F.blockbench(atlas,'sweep-atlas.png',())
data={'id':'lastcitadel:npc_lab/sweep','units':16,'atlas':list(atlas.size),'texture':'sweep-atlas.png','nodes':F.nodes,'origins':F.origins,'poses':{'neutral':F.show,'presentation':F.show}}
(W/'geometry.json').write_text(json.dumps(data,separators=(',',':')))
print(len(F.parts),'cuboids',len(F.nodes),'nodes')
