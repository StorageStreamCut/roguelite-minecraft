"""Ada of Wax Stair, NPC-LAB-006. Original geometry, pixel painting and six clips."""
from pathlib import Path
import math as m, json,base64,random,uuid,hashlib,copy
from PIL import Image,ImageDraw
import numpy as np
W=Path(__file__).resolve().parent
OUT=W.parent
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel/npc-lab-006/'+key))
N={}; B=[]
def node(n,p,o):N[n]={'parent':p,'origin':o}
def cube(n,l,x,y,z,w,h,d,mat,rz=0,rx=0,ry=0):
 assert n in N and min(w,h,d)>0;B.append(dict(n=n,label=l,c=(x,y,z),size=(w,h,d),material=mat,r=(rx,ry,rz)))
def spec(n,lines):
 for line in lines.strip().splitlines():
  a=line.split();cube(n,a[0],*map(float,a[1:7]),a[7],*map(float,a[8:]))
node('root',None,(0,0,0));node('torso','root',(0,12.35,0));node('head','torso',(0,21.5,0));node('belt','torso',(0,13.55,0));node('back','torso',(0,18.3,2.1));node('headwear','head',(0,27.7,0))
for s,x in [('r',-1),('l',1)]:
 node('thigh_'+s,'root',(1.96*x,12.35,0));node('shin_'+s,'thigh_'+s,(1.96*x,6.65,0));node('shoe_'+s,'shin_'+s,(1.96*x,1.35,0))
 node('upper_'+s,'torso',(5.15*x,20,0));node('lower_'+s,'upper_'+s,(5.23*x,15.65,0));node('grip_'+s,'lower_'+s,(5.23*x,11.50,-.22))
node('comb_frame','grip_l',(5.23,11.5,-.22));node('smoker','grip_r',(-5.23,11.5,-.22));node('bellows','smoker',(-6.48,10.05,-.28))
spec('torso',"""
quilted_aubergine_jack 0 17.05 0 7.36 8.35 4 quilt
waxed_shoulder_yoke 0 20 .07 8.47 2.42 4.37 wax
linen_collar_under_veil 0 21.21 0 5.75 1.58 4.06 linen
storm_collar_left 1.65 20.75 -1.7 2.72 1.03 1.33 wax -12
storm_collar_right -1.65 20.75 -1.7 2.72 1.03 1.33 wax 12
placket_waxed_tape -.58 17 -2.14 .77 5.37 .32 edge
wax_stair_badge 2.1 18.22 -2.16 1.56 1.63 .32 crest
badge_tab 2.1 17.29 -2.13 .77 .45 .27 gold
coat_facing_left 3.31 16.42 -1.89 .51 4.22 .47 edge -4
coat_facing_right -3.31 16.42 -1.89 .51 4.22 .47 edge 4""")
for i in range(3):
 cube('torso','horn_toggle_'+str(i),-.36,15.2+i*1.65,-2.42,1.15,.42,.31,'horn',-5)
 cube('torso','loop_'+str(i),.20,15.15+i*1.65,-2.42,.45,.25,.35,'gold')
spec('belt',"""
split_belt 0 13.59 0 7.56 1.15 4.34 leather
buckle_aged_brass .77 13.58 -2.29 1.15 .85 .25 brass
buckle_eye .77 13.6 -2.45 .63 .40 .1 leather
linen_hive_tool_pocket 2.52 13.55 -2.27 1.8 2.63 .65 wool
hive_scraper_handle 2.59 15.12 -2.36 .40 1.34 .40 walnut -8
wax_rag -2.67 12.56 -2.24 1.63 2.75 .53 linen 8""")
for s,k in [('r',-1),('l',1)]:
 t='thigh_'+s;sh='shin_'+s;ft='shoe_'+s;arm='upper_'+s;low='lower_'+s
 def b(n,l,cx,y,z,w,h,d,mat,rz=0):cube(n,l+'_'+s,cx*k,y,z,w,h,d,mat,k*rz)
 b(t,'breeches',1.96,9.52,0,3.55,5.88,3.64,'wool');b(t,'coat_skirt',1.96,10.95,.31,3.65,2.85,4.24,'quilt');b(t,'side_gore',3.47,10.88,-.05,.93,2.67,4.25,'wax');b(t,'front_skirt_panel',1.98,10.95,-1.98,3.23,2.64,.52,'wax',3);b(t,'skirt_binding',1.98,9.78,-2,3.28,.35,.58,'edge',3)
 b(sh,'legging',1.96,4.49,0,2.94,4.70,2.75,'wool')
 for j in range(3):b(sh,'wrapped_gaiter_'+str(j),1.96,3+j*.82,-.03,3.10,1.06,2.99,'wrap',(-1 if j%2 else 1)*7)
 b(ft,'weathered_boot',1.96,1.34,-.32,3.05,2.1,3.67,'boot');b(ft,'broad_toecap',1.96,.96,-1.76,3.22,1.32,1.7,'boot');b(ft,'welt',1.96,.42,-.49,3.37,.61,4.44,'edge');b(ft,'sole',1.96,.16,-.49,3.42,.32,4.48,'sole');b(ft,'ankle_pull',1.96,2.12,1.2,.65,.78,.38,'leather')
 b(arm,'sleeve',5.15,18.03,.06,2.63,4.14,3,'quilt');b(arm,'wax_shoulder_cap',5.19,19.94,.11,3.17,1.77,3.57,'wax',7);b(arm,'shoulder_cap_binding',5.21,19.18,.12,3.18,.38,3.6,'edge',7)
 b(low,'waxed_sleeve',5.23,14.45,.02,2.45,3.24,2.53,'wax');b(low,'sleeve_binding',5.23,14.95,.02,2.55,.46,2.64,'edge');b(low,'buff_gauntlet',5.23,12.81,-.15,2.44,2.1,2.65,'glove');b(low,'glove_hand',5.23,11.53,-.19,1.89,1.22,2.38,'glove');b(low,'thumb',4.34,11.78,-.62,.66,.85,1.07,'glove')
spec('thigh_l',"""
combers_apron 1.97 10.36 -2.22 3 3.48 .42 apron 2
apron_wax_pocket 1.97 10.75 -2.45 2.1 1.36 .32 wax
apron_pocket_lip 1.97 11.38 -2.52 2.20 .31 .37 edge""")
spec('head',"""
portrait 0 24.45 -.08 6.13 6.21 5.86 face
cheek_l 2.88 23.36 -1.8 .65 1.94 1.6 skin
cheek_r -2.88 23.36 -1.8 .65 1.94 1.6 skin
nose_bridge .10 24.3 -3.09 .85 1.20 .77 skin
nose_tip .08 23.87 -3.42 1.17 .54 .56 skin
hair_under_cap 0 26.9 .34 6.47 1.86 5.62 hair
silver_lock_l 2.55 25.72 -2.65 .83 1.86 1 hair -9
silver_lock_r -2.54 26.13 -2.74 .94 1.46 1.01 hair 11""")
spec('headwear',"""
straw_crown_low 0 28.1 .14 7.65 2.21 7.40 straw
straw_crown_mid 0 29.53 .14 6.47 1.45 6.40 straw
straw_crown_tip -.35 30.5 .24 4.67 .88 4.81 straw
brim_shelf 0 27.34 .08 9.40 .74 8.01 straw
brim_front_step 0 27.12 -4.06 7.53 .62 1.02 straw
brim_back_step 0 27.12 4 7.81 .61 .90 straw
black_willow_band 0 27.95 .17 7.82 .64 7.58 edge
backshade 0 24.85 3.34 7.27 4.82 .68 veil
hood_nape_tie 0 22.42 2.38 4.77 1.39 1.64 wax
veil_chin_roll 0 21.98 -2.47 5.98 .65 .85 linen
left_rosette 3.80 22.51 1.56 1.02 1.12 1.03 gold
rosette_knot 4.30 22.52 1.54 .35 .61 .71 edge
hive_band_seal -1.37 27.92 -3.69 1.27 .85 .31 crest
rolled_veil_left -3.34 25.89 -3.06 1.17 2.17 .74 veil -5""")
for s,k in [('r',-1),('l',1)]:
 cube('headwear','cheek_veil_'+s,k*3.48,24.65,.01,.77,4.85,6.0,'veil',k*3)
 cube('headwear','veil_front_fold_'+s,k*3.19,24.3,-2.83,.82,4.36,.81,'edge',k*5)
 cube('headwear','veil_guard_'+s,k*3.66,22.48,.21,.56,.58,5.76,'gold')
 cube('back','cloth_thong_'+s,k*1.79,18.42,2.72,.54,2.39,1.95,'leather')
 cube('back','harness_'+s,k*2.52,16.58,2.11,.69,6.16,.54,'leather',k*15)
spec('back',"""
rolled_hive_cloth 0 18.42 2.70 5.96 2.27 1.77 linen
hive_mark_tab .15 15.58 2.28 1.63 1.84 .39 crest""")
spec('comb_frame',"""
frame_grip 5.49 11.46 -.26 .73 .60 1.86 walnut
top_bar 6.18 10.63 -1.24 4.88 .55 .57 walnut
bottom_bar 6.18 6.52 -1.24 4.67 .43 .54 walnut
side_bar_l 8.20 8.54 -1.24 .47 3.78 .53 walnut
side_bar_r 4.16 8.54 -1.24 .47 3.78 .53 walnut
broodcomb_relief 6.18 8.57 -1.24 3.64 3.72 .43 comb
cut_wax_edge 6.70 6.96 -1.30 1.78 .29 .49 honey""")
spec('smoker',"""
iron_hanger -5.62 11.44 -.24 1.46 .42 .50 iron
hanger_neck -6.61 10.94 -.62 .43 1.32 .42 iron
tin_cylinder_centre -6.61 8.96 -.62 2.06 2.74 2.57 metal
staved_plate_r -7.75 8.96 -.62 .57 2.72 1.79 metal
staved_plate_l -5.47 8.96 -.62 .57 2.72 1.79 metal
copper_hoop_base -6.61 7.60 -.62 2.68 .37 2.57 brass
copper_hoop_top -6.61 9.83 -.62 2.68 .37 2.57 brass
smoker_lid -6.61 10.33 -.62 2.16 .68 2.19 metal
smoker_spout -6.61 10.95 -1.14 .81 .97 .90 metal 0 -27
black_spout_lip -6.61 11.42 -1.40 .89 .24 .89 sole 0 -27
bellows_mount -7.98 8.79 -.62 .47 2.17 1.47 walnut""")
spec('bellows',"""
folded_bellows -8.36 8.87 -.62 .81 1.62 1.18 leather
bellows_cheek -8.86 8.94 -.62 .34 2.24 1.6 walnut -9""")
pal={'quilt':('362e41','584457','86616a'),'wax':('35352e','5c6049','989263'),'edge':('392e27','6e5233','c19b5c'),'linen':('827d6c','b4ac8d','ded1a6'),'wool':('3c3b42','57545a','766f71'),'leather':('413222','705139','976c42'),'brass':('634521','ad7c3d','dac080'),'gold':('966d30','cba14d','f3d37e'),'wrap':('525748','77795c','a8a482'),'boot':('372e30','5d4840','98765a'),'sole':('26292a','373737','54504b'),'horn':('3d312c','685442','c1a477'),'glove':('8c6841','b18f58','d3ac69'),'skin':('a26850','c18b68','e2ad84'),'face':('aa6f55','c68f6d','e2af84'),'hair':('504745','766962','b7aaa0'),'straw':('6b542f','a68344','d0b160'),'veil':('3c4540','59604c','a0956d'),'walnut':('554030','826344','bf956a'),'comb':('775028','ba8541','e6bd63'),'honey':('b47e28','e1b251','f2d783'),'iron':('393e3d','626866','9b9b8b'),'metal':('4b5151','727a72','a5aa95'),'crest':('5c3c1b','a67b3a','f7d780'),'apron':('3a3933','777753','b2a068')}
def mix(a,b,t):return tuple(max(0,min(255,round(i+(j-i)*t))) for i,j in zip(a,b))
atlas=Image.new('RGB',(512,512),(40,32,36));x=y=row=1
for b in B:
 w,h,d=b['size'];b['uv']={};mat=b['material'];lab=b['label'];pxunit=5 if mat in ['face','straw','comb','crest','apron','veil','quilt'] else 2.7
 for si,f in enumerate(['north','south','east','west','up','down']):
  fw,fh=(w,h) if si<2 else ((d,h) if si<4 else (w,d));u=max(2,round(fw*pxunit));v=max(2,round(fh*pxunit))
  if x+u+2>511:x=1;y+=row+2;row=0
  assert y+v<512
  tile=Image.new('RGB',(u,v));px=tile.load();dr=ImageDraw.Draw(tile);lo,mi,hi=map(bytes.fromhex,pal[mat]);rr=random.Random(9217+len(b['n'])*164+sum(map(ord,lab))+si*888)
  for j in range(v):
   for i in range(u):
    r=rr.random();t=.48+.20*(1-j/max(1,v-1))+.08*m.sin((i+len(lab))*.63)+[0,-.08,-.03,-.07,.15,-.21][si]+rr.choice([-.045,0,0,.03,.065]);c=mix(lo,mi,min(1,t+.22));c=mix(c,hi,max(0,t-.65)*1.3)
    if mat=='straw':
     if j%4==3:c=mix(lo,mi,.24+(i%5)*.045)
     elif (i+2*(j//4))%7 in (0,1,2) and j%4 in (0,1):c=mix(mi,hi,.72)
    elif mat=='quilt':
     if (i+j*2)%12<2 or (i-j*2)%12<2:c=mix(lo,mi,.31)
     elif (i+j*2)%12==2:c=mix(mi,hi,.30)
    elif mat=='comb':
     a=(i+(j//3%2)*2)%5;jj=j%3;c=mix(mi,hi,.55+.25*r) if (jj==0 and a in (0,1,2)) or (jj!=0 and a in (3,4)) else mix(lo,mi,.18+.57*r)
    elif mat=='veil':c=mix(lo,hi,.46 if ((i+j)%4==0 or (i-j)%4==0) else .14)
    elif mat in ('wax','linen','wool','wrap','glove','apron'):
     if (i+2*j)%9==2 and r>.38:c=mix(c,hi,.22)
     if j==v-1 or (i==0 and u>4):c=mix(c,lo,.37)
     if j==1 and u>7 and v>5 and i%3==0:c=mix(c,hi,.53)
    elif mat in ('boot','walnut','leather','edge','horn'):
     if (j*2+int(2*m.sin(i*.27)))%11==1:c=mix(c,hi,.24)
    elif mat in ('metal','iron','brass','gold'):
     if i in (1,u-2) or j in (1,v-2):c=mix(c,hi,.57 if i==1 or j==1 else .27)
     elif r<.13:c=mix(c,lo,.45)
    px[i,j]=c
  if lab=='portrait' and f=='north':
   def q(x,y):return round(x*(u-1)),round(y*(v-1))
   def r(a,b,col):dr.rectangle([q(*a),q(*b)],fill='#'+col)
   for aa,bb,col in [((.06,.02),(.94,.15),'655650'),((.07,.16),(.25,.23),'9d8c79'),((.72,.13),(.91,.18),'a1917e'),((.11,.38),(.39,.42),'735648'),((.60,.35),(.87,.39),'665246'),((.13,.46),(.37,.51),'947e6a'),((.62,.44),(.87,.49),'927967'),((.15,.46),(.36,.49),'d0bea1'),((.64,.44),(.85,.47),'d7c6a9'),((.22,.45),(.29,.50),'485b51'),((.68,.43),(.75,.49),'44564b'),((.22,.46),(.245,.49),'353e36'),((.68,.44),(.70,.47),'384038'),((.07,.57),(.14,.60),'b57b64'),((.79,.54),(.87,.57),'bb806a'),((.37,.77),(.61,.79),'825345'),((.39,.8),(.55,.82),'da9d78'),((.75,.69),(.78,.70),'835e49')]:r(aa,bb,col)
   dr.line([q(.77,.65),q(.82,.71)],fill='#aa755c')
  if mat in ('crest','apron') and f in ('north','south'):
   dr.line([(u//2,1),(u-2,v//3),(u-2,v*2//3),(u//2,v-2),(1,v*2//3),(1,v//3),(u//2,1)],fill='#e0b766')
  atlas.paste(tile,(x,y));b['uv'][f]=[x,y,x+u,y+v];x+=u+2;row=max(row,v)
atlas.save(OUT/'wax-stair.png',optimize=True)
FPS=24;PER=30/FPS;speed=11.2
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def gate(x,a,b,c,d):return smooth((x-a)/(b-a))*(1-smooth((x-c)/(d-c)))
clips={'idle':96,'walk':30,'start_walk':30,'stop_walk':30,'inspect_comb':102,'work_bellows':86}
def pose(name,i):
 t=i/FPS;p=i/clips[name];phase=p;walk=name in ['walk','start_walk','stop_walk'];a=1. if walk else 0.
 if name=='start_walk':phase=p*p;a=smooth(p/.6)
 if name=='stop_walk':phase=1-(1-p)*(1-p);a=smooth((1-p)/.6)
 base={n:[0.,0.,0.] for n in N};move=[0.,0.,0.];wave=m.sin(2*m.pi*phase);wv=m.cos(2*m.pi*phase);breath=m.sin(2*m.pi*p) if not walk else 0.
 base['torso']=[3.5+1.6*breath+1.4*a*wv,-1.3-3.2*a*wave,-.9+1.2*a*wave];base['head']=[-2.2-1.6*breath,-2.5+2.6*breath+2.4*a*wave,.9-.65*a*wave]
 base['upper_l']=[7.+4*a*wv,0,12.];base['lower_l']=[12.+3*breath,0,0];base['upper_r']=[4.-9*a*wv,0,-12.];base['lower_r']=[9.-1.8*breath,0,0];base['smoker']=[-10+4*a*m.sin(2*m.pi*phase-.6),5,7.];base['comb_frame']=[-14+3*a*m.sin(2*m.pi*phase+.3),-4,-6.]
 if name=='inspect_comb':
  v=gate(t,.3,1.35,2.95,4.14);incl=gate(t,1.26,1.76,2.04,2.86);base.update(upper_l=[7+40*v,-4*v,12-5*v],lower_l=[12+69*v,0,-14*v],grip_l=[-5*v,13*v,0],comb_frame=[-14-73*v,-4+10*v,-6+7*v],head=[-2.2-15*v,-2.5-18*v,1.+5*incl],torso=[3.5+4*v,-1.3-8*v,-.9+1.3*v],upper_r=[4+3*v,0,-12-2*v])
 if name=='work_bellows':
  v=gate(t,.2,.89,2.72,3.55);pump=gate(t,1.03,1.27,1.36,1.61)+gate(t,1.78,2.12,2.25,2.56)
  base.update(upper_r=[4+34*v,6*v,-12+4*v],lower_r=[9+30*v-6*pump,0,0],smoker=[-10-47*v+5*pump,5+7*v,7-3*v],bellows=[0,0,23*pump],head=[-2-12*v-2*pump,-2.5+21*v,.9-3*v],torso=[3.5+6*v-1.2*pump,-1.3+6*v,-.9-2.7*v])
 if walk:
  P=speed*PER;stance=.54;half=P*stance/2;move[1]=-a*(.88+.20*m.cos(phase*4*m.pi))
  ds={}
  for side,q in [('r',phase%1),('l',(phase+.5)%1)]:
   if q<=stance+1e-8: rel=-half+P*q;lift=0.
   else:
    u=(q-stance)/(1-stance);rel=half*(1-2*smooth(u))+P*(1-stance)*u*(1-u)*(1-2*u);lift=1.55*m.sin(m.pi*u)**2
   z=rel*a;lift=lift*a;ankle=0 if q<=stance else -6.5*m.sin(2*m.pi*(q-stance)/(1-stance))**3*a
   if name in ['start_walk','stop_walk']:
    s0=-half if side=='r' else -half+P*.5
    if name=='start_walk':
     pa,pb=(.43,.93) if side=='r' else (.04,.43);u=max(0,min(1,(p-pa)/(pb-pa)));world=(s0-P*.5)*smooth(u);z=world+P*.5*p*p;lift=1.45*m.sin(m.pi*u)**2
    else:
     pa,pb=(.51,.94) if side=='r' else (.025,.49);u=max(0,min(1,(p-pa)/(pb-pa)));world=s0+(-P*.5-s0)*smooth(u);z=world+P*(p-.5*p*p);lift=1.30*m.sin(m.pi*u)**2
    ankle=-4.5*m.sin(2*m.pi*u)**3
   ds[side]=(z,lift,ankle)
  for z,lift,_ in ds.values():move[1]=min(move[1],lift+m.sqrt(max(.1,121-z*z))-11)
  for side,(z,lift,ankle) in ds.items():
   dy=11+move[1]-lift;L1,L2=5.70,5.30;d=max(abs(L1-L2)+.0001,min(L1+L2,m.hypot(z,dy)));ang=m.degrees(m.atan2(-z,dy)+m.acos(max(-1,min(1,(L1*L1+d*d-L2*L2)/(2*L1*d)))));knee=-(180-m.degrees(m.acos(max(-1,min(1,(L1*L1+L2*L2-d*d)/(2*L1*L2))))))
   base['thigh_'+side]=[ang,0,0];base['shin_'+side]=[knee,0,0];base['shoe_'+side]=[ankle-ang-knee,0,0]
 return {k:[round(float(q),6) for q in v] for k,v in base.items()},[round(q,6) for q in move]
rig={k:dict(parent=v['parent'],origin=v['origin'],offset=(np.array(v['origin'])-np.array(N[v['parent']]['origin'] if v['parent'] else [0]*3)).round(5).tolist()) for k,v in N.items()};Poses={}
for n,fr in clips.items():
 vals=[pose(n,i) for i in range(fr+1)];Poses[n]={'frames':fr,'rot':{k:[b[0][k] for b in vals] for k in N},'move':[v[1] for v in vals]}
data=dict(id='lastcitadel:npc/lab/wax_stair_beekeeper',rig='lastcitadel:npc/humanoid_v1',units=16,atlas=[512,512],texture='wax-stair.png',rate=FPS,walkSpeedBlocksPerSecond=speed/16,nodes=rig,boxes=B,clips=Poses);(W/'figure.json').write_text(json.dumps(data,separators=(',',':')))
groups={n:dict(name=n,uuid=uid('node.'+n),origin=g['origin'],rotation=[0,0,0],children=[],export=True,isOpen=False,visibility=True) for n,g in N.items()}
for n,g in N.items():
 if g['parent']:groups[g['parent']]['children'].append(groups[n])
els=[]
for j,b in enumerate(B):
 c,sz=np.array(b['c']),np.array(b['size']);key=uid('part.'+str(j)+b['label']);groups[b['n']]['children'].append(key);fs={f:{'uv':[r,t,l,d],'texture':0} for f,(l,t,r,d) in b['uv'].items()};els.append({'name':b['label'],'uuid':key,'type':'cube','box_uv':False,'origin':c.tolist(),'rotation':b['r'],'visibility':True,'from':(c-sz/2).round(5).tolist(),'to':(c+sz/2).round(5).tolist(),'faces':fs})
acts=[]
for cn,cd in Poses.items():
 tracks={}
 for n,vals in cd['rot'].items():
  keyf=[]
  for ch,values in [('rotation',vals)]+([('position',cd['move'])] if n=='root' else []):
   if not any(any(v) for v in values):continue
   for i,val in enumerate(values):
    if i not in (0,len(values)-1) and val==values[i+1]==values[i-1]:continue
    v=[-val[0],-val[1],val[2]] if ch=='rotation' else [-val[0],val[1],val[2]]
    keyf.append(dict(channel=ch,data_points=[{k:str(round(z,5)) for k,z in zip('xyz',v)}],uuid=uid(cn+n+ch+str(i)),time=round(i/FPS,7),color=-1,interpolation='linear'))
  if keyf:tracks[groups[n]['uuid']]=dict(name=n,type='bone',keyframes=keyf)
 acts.append(dict(name=cn,uuid=uid('clip.'+cn),loop='loop' if cn in ('walk','idle') else 'once',override=False,length=round(cd['frames']/FPS,7),snapping=24,selected=cn=='idle',animators=tracks))
tn='wax-stair.png';enc=base64.b64encode((OUT/tn).read_bytes()).decode();doc=dict(meta=dict(format_version='4.10',model_format='free',box_uv=False),name='Ada — Keeper of the Wax Stair',resolution=dict(width=512,height=512),outliner=[groups['root']],elements=els,textures=[dict(name=tn,id='0',uuid=uid('atlas'),mode='bitmap',source='data:image/png;base64,'+enc)],animations=acts);(OUT/'wax-stair-beekeeper.bbmodel').write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n')
print(len(N),len(B),clips,'atlas used height',y+row)
