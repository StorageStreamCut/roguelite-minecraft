import os,json,math,uuid,sys
from pathlib import Path
import os
w=Path(os.environ['NPC008_WORK']).resolve()
r=Path(os.environ['NPC008_OUT']).resolve()
m=json.loads((w/'geometry.json').read_text())
nodes=m['nodes'];orig=m['origins']; BB=json.loads((r/'sweep.bbmodel').read_text())
groups={}
def walkgroups(g):
 groups[g['name']]=g['uuid']
 for h in g['children']:
  if isinstance(h,dict):walkgroups(h)
walkgroups(BB['outliner'][0])
def uid(n):return str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel/npc_lab/sweep/'+n))
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def smoother(x):x=max(0,min(1,x));return x*x*x*(x*(x*6-15)+10)
def keyed(t,pts):
 if t<=pts[0][0]:return pts[0][1]
 for (a,x),(b,y) in zip(pts,pts[1:]):
  if a<=t<=b:return x+(y-x)*smooth((t-a)/(b-a))
 return pts[-1][1]
def dens(x):return [round(float(i),5) for i in x]
L1=orig['thigh_r'][1]-orig['shin_r'][1]; L2=math.hypot(orig['shin_r'][1]-orig['shoe_r'][1],orig['shoe_r'][2]);a2=math.atan2(-orig['shoe_r'][2],orig['shin_r'][1]-orig['shoe_r'][1])
stride=12.8; st=.55; fps=24; cycle=26/fps; step_speed=stride/cycle
def feet(p):
 p=p%1
 if p<st:return (stride*(p-st/2)-.13,0,0)
 u=(p-st)/(1-st)
 return (stride*(p-st/2-smoother(u))-.13,1.48*math.sin(math.pi*u)**2,-10*math.sin(2*math.pi*u)*math.sin(math.pi*u))
def pose(label,u):
 t=u; a=2*math.pi*u
 rot={}; pos={};tr=0
 def turn(n,x=0,y=0,z=0):rot[n]=[x,y,z]
 def move(n,x=0,y=0,z=0):pos[n]=[x,y,z]
 if label=='walk':ph=t; amp=1
 elif label=='passage':
  # Fixed world footprints. Start with both shoes under the hips and end with feet together.
  sec=t*5; paths={}; stride_half=5.8; begin=.22; period=.56; nsteps=8
  for side in ['r','l']:
   world=lift=pitch=0
   for i in range(nsteps):
    if (i%2==0)!=(side=='l'):continue
    dest=min(i+1,7)*stride_half
    v=(sec-(begin+i*period))/(period*.93)
    if v>=1:world=dest
    elif v>0:
     world=world+(dest-world)*smoother(v);lift=1.48*math.sin(math.pi*v)**2
     pitch=-9*math.sin(2*math.pi*v)*math.sin(math.pi*v)
     break
    else: break
   paths[side]=(world,lift,pitch)
  tr=(paths['r'][0]+paths['l'][0])*.5
  ph=tr/(stride_half*2);amp=smooth((sec-begin)/.46)*smooth((4.75-sec)/.46)
 else:ph=0;amp=0
 q=2*math.pi*ph
 root_y=-.13+amp*(-.73+.22*math.cos(2*q-.32)); body_sway=.39*amp*math.sin(q)
 move('root',0,root_y,0)
 turn('torso',-2.0+amp*.8*math.cos(2*q),amp*2.7*math.sin(q+.3),amp*2.45*math.sin(q+.2))
 move('torso',body_sway,0,0)
 turn('head',-.8-amp*1.1*math.cos(2*q),-2-amp*1.7*math.sin(q+.4),-amp*1.9*math.sin(q+.22))
 for side,sgn in [('r',-1),('l',1)]:
  p=(ph+(0 if side=='r' else .5))%1
  zz,dy,pitch=feet(p) if amp else (-.13,0,0)
  if label=='passage':zz,dy,pitch=tr-paths[side][0]-.13,paths[side][1],paths[side][2]
  # Foot local low corner clearance is carried by ankle pitch, floor not inferred by visual inspection.
  y=orig['thigh_'+side][1]+root_y-orig['shoe_'+side][1]-dy;z=zz
  dist=(y*y+z*z)**.5
  c=max(-1,min(1,(dist*dist-L1*L1-L2*L2)/(2*L1*L2)));k=-math.acos(c)
  d=math.atan2(-z,y)-math.atan2(L2*math.sin(k),L1+L2*math.cos(k))
  ar=math.degrees(d);kr=math.degrees(k-a2)
  turn('thigh_'+side,ar);turn('shin_'+side,kr);turn('shoe_'+side,-ar-kr+pitch)
  sine=math.cos(2*math.pi*p)
  turn('upper_'+side, (2 if side=='r' else -1)-amp*(7 if side=='r' else 17)*sine,0,sgn*(6.5 if side=='r' else 4.0))
  turn('lower_'+side,(13 if side=='r' else 7)+amp*max(0,-sine)*7,0,0)
 turn('flue_brush',-2,0,0)
 if label=='idle':
  turn('torso',-2+1.0*math.sin(a),1.25*math.sin(a),.8*math.sin(a-.4));turn('head',-1.6*math.sin(a-.3),-3+4.0*math.sin(a-.6),.5*math.sin(a));move('torso',.10*math.sin(a),.05*math.sin(a),0)
  turn('lower_r',13+2*math.sin(a-.4));turn('scarf',0,0,1.6*math.sin(a+.5))
 if label=='sight_flue':
  lift=keyed(t,[(0,0),(.13,0),(.40,1),(.72,1),(.92,0),(1,0)])
  glance=keyed(t,[(0,0),(.25,0),(.55,1),(.72,-.3),(.95,0)])
  turn('torso',-2+lift*1.7,glance*4,-lift*2.1)
  turn('head',-1+lift*12,-2+glance*17,lift*3.1)
  turn('upper_l',115*lift,-8*lift,4+10*lift)
  turn('lower_l',7+42*lift,0,-1.5*lift)
  turn('lower_r',13+4*lift);turn('flue_brush',-2+6*lift)
 if label=='test_brush':
  lift=keyed(t,[(0,0),(.09,0),(.3,1),(.74,1),(.94,0),(1,0)])
  tw=keyed(t,[(0,0),(.33,0),(.44,1),(.53,-.42),(.64,.82),(.72,0),(1,0)])
  turn('torso',-2-lift*7,-lift*8,lift*1.5)
  turn('head',-1-lift*12,-2+lift*15,lift*4)
  turn('upper_r',2+21*lift,0,-6.5-6*lift)
  turn('lower_r',13+55*lift+5*tw,3*tw,0)
  turn('flue_brush',-2+2.7*tw,tw*21,tw*2.0)
  turn('upper_l',17*lift,-5*lift,4+4*lift);turn('lower_l',7+17*lift)
 return {k:[dens(rot.get(k,[0,0,0])),dens(pos.get(k,[0,0,0]))] for k in nodes},tr
clipframes={'idle':72,'walk':26,'sight_flue':80,'test_brush':82,'passage':120}
raw={};BB['animations']=[]
for label,frames in clipframes.items():
 vals=[pose(label,i/frames) for i in range(frames+1)]
 raw[label]={'duration_frames':frames,'fps':fps,'samples':[v[0] for v in vals],'travel':[round(v[1],5) for v in vals]}
 anims={}
 for bone in nodes:
  keys=[]
  for j,chan in enumerate(['rotation','position']):
   seq=[v[0][bone][j][:] for v in vals]
   if label=='passage' and bone=='root' and chan=='position':
    for i,x in enumerate(seq): x[2]-=vals[i][1]
   if all(max(abs(y) for y in x)<1.e-6 for x in seq):continue
   ids=range(frames+1) if any(x!=seq[0] for x in seq[1:]) else [0]
   for i in ids:
    k=seq[i]; keys.append({'channel':chan,'data_points':[dict(zip('xyz',[str(round(v,5)) for v in k]))],'uuid':uid(f'{label}/{bone}/{chan}/{i}'),'time':round(i/fps,7),'interpolation':'linear','color':-1})
  if keys:anims[groups[bone]]={'type':'bone','name':bone,'keyframes':keys}
 BB['animations'].append({'uuid':uid('clip/'+label),'name':label,'loop':'loop' if label in ['walk','idle'] else 'once','length':frames/fps,'snapping':fps,'override':False,'selected':label=='idle','animators':anims})
(w/'motion.json').write_text(json.dumps(raw,separators=(',',':')))
(r/'sweep.bbmodel').write_text(json.dumps(BB,separators=(',',':'),ensure_ascii=False)+'\n')
