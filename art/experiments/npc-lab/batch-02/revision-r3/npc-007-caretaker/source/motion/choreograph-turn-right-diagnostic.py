"""LastCitadel NPC 007 R3. Mara / four-block measured passage. R2 loaded brush and rose IK retained.
+Y up, -Z forward, degrees local XYZ (RzRyRx), 16 units/block. No third-party motion.
Usage: python choreograph.py shape-uv.json motion.json"""
from pathlib import Path
import math,json,sys
import numpy as np
from scipy.spatial.transform import Rotation as SO
from scipy.interpolate import PchipInterpolator
vec=lambda v: np.array(v,dtype=float)
def clamp(v):return float(np.clip(v,0,1))
def ss(x):
 x=clamp(x);return x*x*(3-2*x)
def ease(t,a,b):return ss((t-a)/(b-a))
def hump(t,a,b,c,d):return ease(t,a,b)*(1-ease(t,c,d))
def mix(a,b,u):return np.array(a)*(1-u)+np.array(b)*u
def norm(a):return float(np.linalg.norm(a))
def unit(v):return v/max(norm(v),1e-10)
def rot(a):return SO.from_euler('xyz',a,degrees=True)
def euler(r):return r.as_euler('xyz',degrees=True)
def aim(a,b):
 a=unit(a);b=unit(b);v=np.cross(a,b);n=norm(v);dot=float(a@b)
 if n<1e-8:return SO.identity() if dot>0 else rot([180,0,0])
 return SO.from_rotvec(v*math.atan2(n,dot)/n)
def ry(d):return rot([0,d,0])
I=SO.identity()
T=1.16; ST=.588; SL=.612; OFFSET=.485; REPEATS=5
# Physical foot plant duration is asymmetric: brush-side leg clears a little sooner.
D4=64./(REPEATS+OFFSET+(ST-SL)/2)
CLIPS=dict(idle=3.25,start=.98,walk=T,stop=1.04,turn=2.40,sweep_stone=5.8,silent_salute=4.25)
PLAY=[{'clip':'idle','duration':1.625},{'clip':'start'},{'clip':'walk','repeat':REPEATS},{'clip':'stop'},{'clip':'turn'},{'clip':'idle','duration':.30},{'clip':'sweep_stone'},{'clip':'silent_salute'},{'clip':'idle','duration':1.625}]
class Caretaker:
 def __init__(self,j):
  self.N=j.get('nodes',j.get('N'));self.B=j.get('boxes',j.get('B'));self.P={n:vec(v['p']) for n,v in self.N.items()}
  self.D=D4;self.hips=self.P['pelvis'];self.torso=self.P['torso'];self.shoulder=self.P['upper_l'][1]
  self.steps={};self.soles={}
  for sd in ('r','l'):
   shoe=self.P['shoe_'+sd];boxes=[b for b in self.B if b['b']=='shoe_'+sd];box0=min(vec(b['c'])[1]-vec(b['s'])[1]*.5 for b in boxes)
   boxes=[b for b in boxes if vec(b['c'])[1]-vec(b['s'])[1]*.5<box0+.10];low=min(b['c'][2]-b['s'][2]*.5 for b in boxes);high=max(b['c'][2]+b['s'][2]*.5 for b in boxes);self.soles[sd]=(box0,low-shoe[2],high-shoe[2])
  def find(pred,desc):
   hits=[b for b in self.B if pred(b)];assert hits,desc;return hits
  props=find(lambda b:b['b']=='reed_brush','broom')
  from itertools import product
  def corners(b):return vec(b['c'])-self.P['grip_r']+rot(b.get('r',[0,0,0])).apply(vec(list(product([-1,1],repeat=3)))*vec(b['s'])/2)
  allpts=[corners(b) for b in props];minimum=min(float(np.min(v[:,1])) for v in allpts)
  bristles=[(b,v) for b,v in zip(props,allpts) if float(np.min(v[:,1]))<minimum+.65]
  self.brush_pts=np.concatenate([v for _,v in bristles],axis=0);self.all_brush_pts=np.concatenate(allpts,axis=0)
  c=np.mean(np.concatenate([v for _,v in bristles]),axis=0);c[1]=minimum;self.brush_tip=c
  # Approximate shaft axis is +Y; exact upper wrap from the real named geometry when present.
  shaft=[b for b in props if ('upper' in b['n'].lower() and ('wrap' in b['n'].lower() or 'grip' in b['n'].lower())) or 'second grip' in b['n'].lower() or 'secondary' in b['n'].lower()]
  self.aux=vec(shaft[0]['c'])-self.P['grip_r'] if shaft else vec([0,5.0,-.85])
  rose=find(lambda b:b['b']=='torso' and ('rose centre' in b['n'].lower() or 'rose center' in b['n'].lower()),'real rose')[0]
  self.rose=vec(rose['c'])+rot(rose.get('r',[0,0,0])).apply(vec([0,0,-rose['s'][2]/2]))
  palm=find(lambda b:b['b']=='grip_l' and ('glove' in b['n'].lower() or 'palm' in b['n'].lower()),'left hand')[0]
  self.palm=palm;self.palm_c=vec(palm['c'])-self.P['grip_l'];self.palm_h=vec(palm['s'])*.5
  self.left_touch=vec([-.12,0,-1.82])
  self.errors=[];self.last={}
 def phr(self,key,p):
  if not hasattr(self,'_phrase'):
   # Right heel = 0.00; left heel = 0.515. Authored weight acceptance, passing, and push.
   k=np.array([0,.09,.23,.35,.47,.515,.605,.74,.875,.965,1.]);
   data={'lateral':[.12,-.27,-.63,-.69,-.39,-.15,.28,.66,.55,.31,.12],
    'rise':[-.28,-.48,.06,.24,.03,-.21,-.45,.09,.25,-.08,-.28],
    'tilt':[3.0,3.8,1.0,-.8,-1.7,-2.4,-3.3,-1.0,.8,2.1,3.0],
    'yaw':[3.9,3.1,.8,-1.8,-3.4,-3.8,-3.2,-.6,2.,3.8,3.9],
    'roll':[-.6,.6,1.6,1.2,.1,-.4,-1.3,-1.7,-.9,-.6,-.6],
    'freez':[-1.42,-1.52,-.96,-.24,.32,.61,.79,.64,-.10,-1.02,-1.42],
    'freey':[.23,.26,.12,-.06,-.18,-.21,-.15,.04,.16,.22,.23],
    'toolz':[.38,.22,-.13,-.36,-.40,-.31,-.07,.27,.39,.39,.38],
    'head':[.40,.63,.24,-.20,-.44,-.25,.25,.42,.00,-.12,.40]}
   kk=np.r_[k[:-1]-1,k,k[1:]+1]; self._phrase={n:PchipInterpolator(kk,np.r_[v[:-1],v,v[1:]]) for n,v in data.items()}
  return float(self._phrase[key](p%1))
 def travel(self,n,t):
  d=CLIPS[n];u=clamp(t/d);D=self.D
  if n=='walk':return vec([0,0,-D*u]),0.
  # Half-cosine velocity ramp: endpoints exactly match the cruise velocity.
  v=D/T
  if n=='start':
   dist=D*(OFFSET-SL/2);span=2*dist/v;x=clamp((t-(d-span))/span)
   return vec([0,0,-v*span*.5*(x-math.sin(math.pi*x)/math.pi)]),0.
  if n=='stop':
   dist=D*ST/2;span=2*dist/v;x=clamp(t/span)
   return vec([0,0,-v*span*.5*(x+math.sin(math.pi*x)/math.pi)]),0.
  if n=='turn':return vec([0,0,0]),28*ease(u,.04,.39)+28*ease(u,.36,.71)+11*ease(u,.71,.96)
  return vec([0,0,0]),0.
 def feet(self,n,t,sd,world):
  d=CLIPS[n];u=clamp(t/d);s=1 if sd=='l' else -1;D=self.D;shoe=self.P['shoe_'+sd];floor,ztoe,zheel=self.soles[sd];Tlocal,rootyaw=world
  left=sd=='l';st=SL if left else ST; q=(t/T+(OFFSET if left else 0))%1
  base=vec([shoe[0],floor,shoe[2]]);swing=0.;pitch=0.;fyaw=0.;z=0.;dx=0.
  toe_pitch=-14.0 if left else -16.0; heel_pitch=9.0 if left else 10.5
  def flatpitch(q):return heel_pitch*(1-ease(q,0,.115))+toe_pitch*ease(q,.435,st)
  if n=='walk':
   if q<st:
    z=D*(q-st*.5);pitch=flatpitch(q)
   else:
    a=(q-st)/(1-st); quint=a*a*a*(10-15*a+6*a*a)
    z=D*(q-st*.5-quint);swing=(1.34 if left else 1.56)*(math.sin(math.pi*a)**1.55)*(1.12-.24*a)
    # Heel folds first; ankle recovers before the toe reaches protraction.
    pitch=toe_pitch-3.0*hump(a,0,.15,.23,.47)+(heel_pitch-toe_pitch)*ease(a,.18,.85)
    dx=s*(.10 if left else .14)*math.sin(math.pi*a)**2
   base+=vec([dx,swing,z])+Tlocal
  elif n in ('start','stop'):
   R0=D*ST/2;L0=D*(OFFSET-SL/2); A=R0+L0
   if n=='start':
    if left: pitch=flatpitch(OFFSET)*ease(u,.56,1.)
    else:
     x=ease(u,.24,.89);z=-A*x;swing=1.38*math.sin(math.pi*x)**1.40;pitch=-11*hump(u,.13,.25,.35,.57)+heel_pitch*ease(u,.61,.90)
   else:
    if left:
     x=ease(u,.055,.77);z=L0-A*x;swing=1.28*math.sin(math.pi*x)**1.45;pitch=flatpitch(OFFSET)*(1-ease(u,0,.32))-9*hump(u,.005,.14,.20,.43)+heel_pitch*hump(u,.45,.69,.77,.94)
    else: z=-R0;pitch=heel_pitch*(1-ease(u,0,.22))
   base+=vec([0,swing,z])
  elif n=='turn':
   if sd=='l':
    s1=ease(u,.09,.36);s2=ease(u,.70,.94);fyaw=34*s1+33*s2; swing=1.128*math.sin(math.pi*s1)**1.4+.98*math.sin(math.pi*s2)**1.4;pitch=-5*math.sin(2*math.pi*s1)-4*math.sin(2*math.pi*s2)
   else:
    s1=ease(u,.39,.66);fyaw=67*s1;swing=1.12*math.sin(math.pi*s1)**1.3;pitch=-7*math.sin(2*math.pi*s1)
   base=ry(fyaw).apply(base)+vec([0,swing,0])
  elif n=='sweep_stone':
   if sd=='r': a1=ease(t,.06,.47);a2=ease(t,4.72,5.27);x=-.42*(a1-a2);z=.52*(a1-a2)
   else: a1=ease(t,.34,.86);a2=ease(t,5.14,5.69);x=.42*(a1-a2);z=-.76*(a1-a2)
   swing=.51*(math.sin(math.pi*a1)**1.35+math.sin(math.pi*a2)**1.35);base+=vec([x,swing,z])
  # Rotate ankle around the actual supporting extremity instead of submerging toes.
  along=zheel if pitch>=0 else ztoe; pivot=vec([0,0,along]); floor_to_ankle=vec([0,shoe[1]-floor,0]); tilt=rot([pitch,0,0])
  ank=base+ry(fyaw).apply(pivot+tilt.apply(floor_to_ankle-pivot))
  return ry(rootyaw).inv().apply(ank-Tlocal),ry(rootyaw).inv()*ry(fyaw)*tilt
 def curve(self,n,t,keys):
  # smooth stage-to-stage timing, held readings remain quiet
  ts=[p[0] for p in keys]; vs=[p[1] for p in keys]; return float(np.interp(t,ts,vs)) if len(ts)<3 else float(PchipInterpolator(ts,vs)(min(max(t,ts[0]),ts[-1])))
 def solve(self,k0,k1,k2,origin,parentR,target,pole,orient):
  a=self.P[k1]-self.P[k0];b=self.P[k2]-self.P[k1];l1,l2=norm(a),norm(b);delta=target-origin;dist=norm(delta);d=float(np.clip(dist,abs(l1-l2)+.0001,l1+l2-.0001));q=unit(delta);p=pole-q*np.dot(q,pole);p=unit(p);e=(l1*l1-l2*l2+d*d)/(2*d);j=origin+e*q+math.sqrt(max(0,l1*l1-e*e))*p; end=origin+q*d;R1=aim(a,j-origin);R2=aim(b,end-j)
  return {k0:euler(parentR.inv()*R1),k1:euler(R1.inv()*R2),k2:euler(R2.inv()*orient)}, max(0,dist-d)
 def pose(self,n,t):
  u=clamp(t/CLIPS[n]);P=self.P;world=self.travel(n,t);roots,rootyaw=world; feet={sd:self.feet(n,t,sd,world) for sd in ('r','l')};w=0;p=0
  if n=='walk':p=(t/T)%1;w=1.
  elif n=='start':p=(.5+.5*ease(u,.07,1))%1;w=ease(u,.15,1)
  elif n=='stop':p=.5*ease(u,0,.92);w=1-ease(u,0,.95)
  a=p*2*math.pi;idle=math.sin(2*math.pi*t/CLIPS['idle']) if n=='idle' else 0.;scan=math.sin(2*math.pi*t/CLIPS['idle'])**3 if n=='idle' else 0.
  if n=='idle': idle*=ease(t,.30,.56);scan*=ease(t,.30,.56)  # quiet beat before setting down the brush
  ia=hump(t,.25,1.15,4.0,5.50) if n=='sweep_stone' else 0.
  il=hump(t,.51,1.15,4.02,4.94) if n=='sweep_stone' else 0.
  ib=hump(t,.02,.68,4.34,5.74) if n=='sweep_stone' else 0.
  sx=self.curve(n,t,[(0,-6.45),(1.15,-6.45),(1.78,-2.85),(2.20,-5.72),(2.85,-2.64),(3.20,-4.96),(3.78,-2.90),(4.03,-2.88),(5.8,-2.88)]) if n=='sweep_stone' else -4.75
  sz=self.curve(n,t,[(0,-6.20),(1.15,-6.20),(1.78,-6.70),(2.20,-6.35),(2.85,-6.72),(3.20,-6.46),(3.78,-6.63),(4.03,-6.63),(5.8,-6.63)]) if n=='sweep_stone' else -6.15
  if n=='sweep_stone':sz-=.15
  reset=self.curve(n,t,[(0,1.0),(1.13,0),(1.78,0),(1.96,.79),(2.20,0),(2.85,0),(3.02,.58),(3.20,0),(3.78,0),(4.03,0),(4.65,.85),(5.8,1.05)]) if n=='sweep_stone' else 0.
  effort=(hump(t,1.16,1.45,1.61,1.84)+.89*hump(t,2.21,2.48,2.71,2.91)+.64*hump(t,3.21,3.42,3.65,3.94)) if n=='sweep_stone' else 0.
  bw=hump(t,.25,1.35,2.64,4.14) if n=='silent_salute' else 0.
  bh=hump(t,.06,.86,2.86,4.20) if n=='silent_salute' else 0.
  touch=hump(t,.38,1.18,2.82,4.05) if n=='silent_salute' else 0.
  tr=n=='turn';swayturn=(-.38*hump(u,.02,.14,.27,.39)+.40*hump(u,.28,.42,.61,.74)-.38*hump(u,.60,.72,.84,.97)) if tr else 0.
  lead=(10.8*hump(u,.01,.24,.68,.98)) if tr else 0.
  # Careful older posture, distinct narrow measured cadence. Stoop derives from spine, not a deep static squat.
  workx=ia*(sx+4.0)*.20
  hips=vec([-2.2+w*3.0*math.cos(a-.22)+.20*idle-3.8*ia-5.0*bw,-w*5.0*math.cos(a-.12)-3.5*workx+.15*lead,w*2.15*math.sin(a-.49)+2.1*swayturn-3.0*workx])
  chest=vec([-7.8-2.0*w-7.4*ia-2.5*effort-18.0*bw+1.1*idle, w*11.2*math.cos(a-.29)-7.2*workx+.50*lead+2.7*bw,.6-w*3.6*math.sin(a-.42)-3.4*workx-2.6*swayturn+.8*bw])
  head=vec([3.4+.6*idle+1.15*w*math.sin(2*a+.13)-9.8*ib-2.6*effort-12.4*bh,-2+5.1*scan+w*4.4*math.cos(a-.35)-9.8*workx+lead*.94+3.1*bh,1.5+w*2.0*math.sin(a-.17)+2.1*workx])
  pp=vec([-w*.32*math.sin(a-.27)+swayturn+workx*.95,.0,-.08*w*math.sin(2*a-.10)-.25*ia-.08*bw]);pp[1]=-.22+w*(-.36-.12*math.cos(2*a+.19))-1.10*ia-.22*effort-.13*bw
  locom=n in ('start','walk','stop','turn')
  if locom:
   lat=self.phr('lateral',p);pitch=self.phr('tilt',p);yaw=self.phr('yaw',p);roll=self.phr('roll',p)
   # Preload the stationary left foot before right heel releases; recover to both after stop.
   entry=(.46*hump(u,0,.19,.30,.72) if n=='start' else -.32*hump(u,.09,.26,.43,.83) if n=='stop' else 0)
   pp[0]=w*lat+swayturn+entry;pp[1]=-.22+w*(.34+self.phr('rise',p));pp[2]=-.13*w*self.phr('head',p)
   hips=vec([-2.2+w*pitch,-w*yaw+.17*lead,w*roll+2.2*swayturn]);chest=vec([-7.8-.52*w-.48*w*pitch,w*(yaw*1.72)+.56*lead,.6-.86*w*roll-2.8*swayturn]);head=vec([3.4+w*self.phr('head',p),-2.-w*(.74*yaw)+lead*.94,1.5-.5*w*roll]);
   if n=='turn':
    head+=vec([-.7*hump(u,.03,.20,.58,.90),3.8*hump(u,.0,.10,.39,.65),0])
  hp=rot(hips);tor=hp*rot(chest)
  # Plant both feet; lower body receives work weight.
  for sd in ('r','l'):
   hip=self.hips+pp+hp.apply(P['thigh_'+sd]-self.hips);ank,_=feet[sd];L=norm(P['thigh_'+sd]-P['shin_'+sd])+norm(P['shin_'+sd]-P['shoe_'+sd])-.075;v=hip-ank;dycap=math.sqrt(max(.01,L*L-v[0]**2-v[2]**2));pp[1]-=max(0.,v[1]-dycap)
  torigin=self.hips+pp+hp.apply(self.torso-self.hips)
  # World-space rigid broom carried and swept with actual bristles; world floor remains y=0.
  from scipy.spatial.transform import Slerp
  rb=P['grip_r']+vec([-2.65,1.70,-2.10])+vec([-.05*w*math.cos(a-.3),.12*w*math.sin(a),.38*w*math.sin(a+.16)])
  rb+=vec([-.09*idle,.07*idle,-.05*idle]);rb+=vec([-.14*bw,.1*bw,-.15*bw])
  if locom: rb=P['grip_r']+vec([-2.65,1.70,-2.10])+vec([-.05*w,.12*w*self.phr('head',p),w*self.phr('toolz',p)])
  carry=torigin+tor.apply(rb-self.torso);carryR=rot([-25+3*w*math.sin(a+.18)+2*bw,5-3*w*math.cos(a-.31),-12+2*bw])
  # Slightly more upright than body on a bow, without releasing right hand.
  if bw:carryR=Slerp([0.,1.],SO.concatenate([carryR,rot([-24,5,-12])]))([.75*bw])[0]
  bot=min(carryR.apply(self.all_brush_pts)[:,1]);carry[1]=max(carry[1],.75-bot)
  gapprox=vec([-.48+.25*(sx+4.),10.85,sz-1.58]);axis=unit(gapprox-vec([sx,0,sz]));tw=math.radians(15+5*effort)
  x0=vec([math.cos(tw),0,-math.sin(tw)]);x=unit(x0-axis*np.dot(axis,x0));z=unit(np.cross(x,axis));x=np.cross(axis,z)
  workR=SO.from_matrix(np.stack([x,axis,z],axis=1));tip=workR.apply(self.brush_tip);min_y=float(np.min(workR.apply(self.brush_pts)[:,1]))
  workG=vec([sx-tip[0],reset-min_y,sz-tip[2]])
  R=Slerp([0.,1.],SO.concatenate([carryR,workR]))([ia])[0]
  right=mix(carry,workG,ia)
  right[1]=max(right[1],-float(np.min(R.apply(self.all_brush_pts)[:,1])))
  # If the floor constraint would force an unreachable shoulder, settle the pelvis farther.
  if ia>.001:
   sh=torigin+tor.apply(P['upper_r']-self.torso);L=norm(P['lower_r']-P['upper_r'])+norm(P['grip_r']-P['lower_r'])-.07;v=sh-right
   cap=math.sqrt(max(.01,L*L-v[0]**2-v[2]**2));drop=max(0.,v[1]-cap)
   pp[1]-=drop;torigin[1]-=drop
  r={'pelvis':hips,'torso':chest,'head':head};errs=[]
  for sd,s in [('r',-1),('l',1)]:
   k='thigh_'+sd;j='shin_'+sd;e='shoe_'+sd;hi=self.hips+pp+hp.apply(P[k]-self.hips);at,rfoot=feet[sd];rr,err=self.solve(k,j,e,hi,hp,at,vec([.016*s,.015,-1.]),rfoot);r.update(rr);errs.append(('leg',err))
  # Both grips are solved against the same physical shaft; auxiliary left only engages for the stroke.
  def arm(sd,pt,des):
   sign=1 if sd=='l' else -1
   sh=torigin+tor.apply(P['upper_'+sd]-self.torso);pol=tor.apply(mix(vec([sign*.79,-.26,.94]),(vec([.88,.65,.14]) if sd=='l' else vec([-.88,-.55,.64])),ia))
   return self.solve('upper_'+sd,'lower_'+sd,'grip_'+sd,sh,tor,pt,pol,des)
  rr,e=arm('r',right,R);r.update(rr);errs.append(('arm_r',e))
  # Actual right FK may differ slightly if target clamps; recompute child grip from the resolved right hand.
  RU=tor*rot(rr['upper_r']);RL=RU*rot(rr['lower_r']);RG=RL*rot(rr['grip_r']);right_actual=torigin+tor.apply(P['upper_r']-self.torso)+RU.apply(P['lower_r']-P['upper_r'])+RL.apply(P['grip_r']-P['lower_r'])
  aux=right_actual+RG.apply(self.aux)
  lb=P['grip_l']+vec([1.37,.89,-1.96])+vec([.06*w*math.sin(a),.28*w*math.cos(a-.1),1.05*w*math.sin(a+.21)])
  if locom:
   catch=hump(u,.09,.25,.54,.79) if n=='turn' else 0.
   lb=P['grip_l']+vec([1.37,.89,-1.96])+vec([.10*w*lat+.10*catch,w*self.phr('freey',p)+.45*catch,1.22*w*self.phr('freez',p)-.74*catch])
  leftbase=torigin+tor.apply(lb-self.torso);left=leftbase.copy()
  for ii in range(9 if il>.00001 else 0):
   q,_=arm('l',left,tor);Lfore=tor*rot(q['upper_l'])*rot(q['lower_l'])
   LR=Lfore*rot([-5.,18+31*il,4.])
   q=aux-LR.apply(self.left_touch);left=mix(left,mix(leftbase,q,il)+tor.apply(vec([.62*math.sin(math.pi*il),0,-1.80*math.sin(math.pi*il)])),.60)
  q,_=arm('l',left,tor);Lfore=tor*rot(q['upper_l'])*rot(q['lower_l']);LR=Lfore*rot([-5,18+31*il,4])
  # Independent professional bow: real rose front is approached by the free left glove.
  srot=tor*rot([-47,29,-26]);rose=torigin+tor.apply(self.rose-self.torso)
  from itertools import product
  palm_corners=self.palm_c+vec(list(product([-1,1],repeat=3)))*self.palm_h
  points=srot.apply(palm_corners);frontToBody=tor.apply(vec([0,0,1.]));ix=np.argmax(points@frontToBody)
  lpoint=rose-frontToBody*.045-points[ix]
  left=mix(left,lpoint,touch);left+=tor.apply(vec([.65*math.sin(math.pi*touch),0,-1.35*math.sin(math.pi*touch)]));LR=Slerp([0.,1.],SO.concatenate([LR,srot]))([touch])[0]
  rr,e=arm('l',left,LR);r.update(rr);errs.append(('arm_l',e))
  self.errors.extend((n,k,e) for k,e in errs if e>.012)
  return {'t':round(t,7),'r':{k:np.round(v,5).tolist() for k,v in r.items()},'p':{'pelvis':np.round(pp,5).tolist()}},{'t':round(t,7),'p':np.round(roots,6).tolist(),'yaw':round(rootyaw,6)}
 def export(self):
  out={'schema':'lastcitadel.lab.motion.r3/1','unit':'1/16 block','notes':'Frames in place. Apply per-clip trajectory exactly once. Forward is -Z in D; positive local X shoe pitch lifts toe. Animate the world path from clip origin.','playlist':PLAY,'clips':{}}
  for name,d in CLIPS.items():
   count=round(60*d); frames=[];traj=[]
   for i in range(count+1):
    f,w=self.pose(name,d*i/count);frames.append(f);traj.append(w)
   out['clips'][name]={'duration':d,'loop':name in ('idle','walk'),'frames':frames,'trajectory':traj}
  return out
if __name__=='__main__':
 app=Caretaker(json.loads(Path(sys.argv[1]).read_text()));out=app.export();Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print('stride',app.D,'clips',len(out['clips']),'frames',sum(len(c['frames']) for c in out['clips'].values()),'errors',len(app.errors),sorted(app.errors,key=lambda x:-x[2])[:6])
