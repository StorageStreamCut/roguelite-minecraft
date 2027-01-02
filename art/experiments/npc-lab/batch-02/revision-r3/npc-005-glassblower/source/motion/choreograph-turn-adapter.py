"""LastCitadel NPC 005 R2. Model-space choreography for the approved shape contract.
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
T=1.20; ST=.562
CLIPS=dict(idle=2.90,start=.95,walk=T,stop=1.05,turn=2.20,inspect_glass=4.75,blow_test=4.05)
PLAY=[{'clip':'idle','duration':1.45},{'clip':'start'},{'clip':'walk','repeat':3},{'clip':'stop'},{'clip':'turn'},{'clip':'inspect_glass'},{'clip':'blow_test'},{'clip':'idle','duration':1.45}]
class Glassblower:
 def __init__(self,j):
  self.N=j.get('nodes',j.get('N'));self.B=j.get('boxes',j.get('B'));self.P={n:vec(v['p']) for n,v in self.N.items()}
  self.D=min(12.6,.96*(self.P['thigh_r'][1]-self.P['shoe_r'][1]));self.hips=self.P['pelvis'];self.torso=self.P['torso'];self.shoulder=self.P['upper_l'][1]
  self.steps={};self.soles={}
  for sd in ('r','l'):
   shoe=self.P['shoe_'+sd];boxes=[b for b in self.B if b['b']=='shoe_'+sd];box0=min(vec(b['c'])[1]-vec(b['s'])[1]*.5 for b in boxes)
   boxes=[b for b in boxes if vec(b['c'])[1]-vec(b['s'])[1]*.5<box0+.10];low=min(b['c'][2]-b['s'][2]*.5 for b in boxes);high=max(b['c'][2]+b['s'][2]*.5 for b in boxes);self.soles[sd]=(box0,low-shoe[2],high-shoe[2])
  def find(pred,desc):
   hits=[b for b in self.B if pred(b)];assert hits,desc;return hits
  props=find(lambda b:b['b']=='vessel','glass')
  self.pod=max(props,key=lambda b:np.prod(b['s']));self.foot=min(props,key=lambda b:b['c'][1]);self.neck=max(props,key=lambda b:b['c'][1]);self.prop_center=vec(self.pod['c'])-self.P['grip_l']
  self.foot_contact=vec(self.foot['c'])-self.P['grip_l']-vec([0,self.foot['s'][1]/2,0])
  self.hand=find(lambda b:b['b'] in ('grip_r','lower_r') and ('hand' in b['n'].lower() or 'palm' in b['n'].lower()),'right hand')[0]
  self.thumb=find(lambda b:b['b'] in ('grip_r','lower_r') and 'thumb' in b['n'].lower(),'right thumb')[0]
  # Mouthpiece top center/north face portrait anchor. Contract from geometry/materials 005.
  self.pipe_mouth=self.P['work_pipe']+vec([0,3.02,0])-self.P['grip_r']
  self.mouth_face=vec([0,25.27625,-3.24])
  self.errors=[];self.last={}
 def travel(self,n,t):
  d=CLIPS[n];u=clamp(t/d);D=self.D
  if n=='walk':return vec([0,0,-D*u]),0.
  if n=='start':
   dist=D*(.5-ST/2);return vec([0,0,-dist*u**(d*D/(T*dist))]),0.
  if n=='stop':
   dist=D*ST/2;return vec([0,0,-dist*(1-(1-u)**(d*D/(T*dist)))]),0.
  if n=='turn':return vec([0,0,0]),-82*ease(u,.06,.96)
  return vec([0,0,0]),0.
 def feet(self,n,t,sd,world):
  d=CLIPS[n];u=clamp(t/d);s=1 if sd=='l' else -1;D=self.D;shoe=self.P['shoe_'+sd];floor,ztoe,zheel=self.soles[sd];Tlocal,rootyaw=world
  q=(t/T+(.5 if sd=='l' else 0))%1
  base=vec([shoe[0],floor,shoe[2]]);swing=0.;pitch=0.;fyaw=0.; z=0.;dx=0.
  if n=='walk':
   if q<ST:
    z=D*(q-ST*.5);pitch=10*(1-ease(q,0,.10))-12.5*ease(q,.41,ST)
   else:
    a=(q-ST)/(1-ST);z=D*(q-ST*.5-ss(a));swing=1.40*math.sin(math.pi*a)**1.45; pitch=-12.5+22.5*ss(a)+3*math.sin(2*math.pi*a)*math.sin(math.pi*a);dx=s*.10*math.sin(math.pi*a)**2
   base+=vec([dx,swing,z])+Tlocal
  elif n in ('start','stop'):
   if n=='start':
    mov=sd=='r';z=-D*.5*ease(u,.22,.93) if mov else 0.;swing=1.35*math.sin(math.pi*ease(u,.22,.93))**1.25 if mov else 0.
    pitch=(-9*hump(u,.12,.25,.33,.54)+10*ease(u,.60,.92)) if mov else -12.5*ease(.50,.41,ST)*ease(u,.55,1.)
   else:
    mov=sd=='l';z=(D*(.5-ST/2)-D*.5*ease(u,.10,.80)) if mov else -D*ST/2;swing=1.18*math.sin(math.pi*ease(u,.10,.80))**1.25 if mov else 0.
    pitch=(-12.5*ease(.50,.41,ST)*(1-ease(u,0,.55))+8*hump(u,.45,.72,.81,.97)) if mov else 10*(1-ease(u,0,.24))
   base+=vec([0,swing,z])
  elif n=='turn':
   if sd=='r':
    s1=ease(u,.10,.34);s2=ease(u,.68,.93);fyaw=-40*s1-42*s2; swing=1.08*math.sin(math.pi*s1)**1.4+.98*math.sin(math.pi*s2)**1.4;pitch=-5*math.sin(2*math.pi*s1)-4*math.sin(2*math.pi*s2)
   else:
    s1=ease(u,.39,.66);fyaw=-82*s1;swing=1.35*math.sin(math.pi*s1)**1.3;pitch=-7*math.sin(2*math.pi*s1)
   base=ry(fyaw).apply(base)+vec([0,swing,0])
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
  elif n=='start':p=(.5+.5*ease(u,.07,1))%1;w=ease(u,.12,1)
  elif n=='stop':p=.5*ease(u,0,.94);w=1-ease(u,0,.96)
  a=p*2*math.pi;idle=math.sin(2*math.pi*t/CLIPS['idle']) if n=='idle' else 0.;gaze=(math.sin(2*math.pi*t/CLIPS['idle']+.2)**3-math.sin(.2)**3 if n=='idle' else 0.)
  ia=hump(t,.42,1.56,3.55,4.62) if n=='inspect_glass' else 0.
  ib=hump(t,.06,.65,3.82,4.72) if n=='inspect_glass' else 0.
  f1=hump(t,1.60,1.97,2.50,3.10) if n=='inspect_glass' else 0.
  f2=hump(t,2.48,2.91,3.23,3.58) if n=='inspect_glass' else 0.
  ba=hump(t,.62,1.38,2.85,3.90) if n=='blow_test' else 0.
  bb=hump(t,.08,.53,3.04,4.03) if n=='blow_test' else 0.
  inhale=hump(t,.10,.55,.72,1.34) if n=='blow_test' else 0.
  breath=hump(t,1.39,1.72,2.02,2.50) if n=='blow_test' else 0.
  twirl=hump(t,1.85,2.20,2.47,2.79) if n=='blow_test' else 0.
  tr=n=='turn';swayturn=(.58*hump(u,.01,.14,.23,.37)-.53*hump(u,.25,.42,.58,.72)+.48*hump(u,.60,.71,.83,.98)) if tr else 0.
  lead=(-16*hump(u,.02,.22,.71,.99)) if tr else 0.
  # Confidence in a narrow workbench lane; hips advance smoothly, shoulders counter gently.
  if tr and getattr(self,'mirror_turn',False): swayturn=-swayturn;lead=-lead
  hips=vec([1.0+w*3.7*math.cos(a-.10)+.20*idle,w*5.2*math.cos(a)-3.4*ia+3.1*ba+.18*lead,w*2.35*math.sin(a-.6)+2.4*swayturn+1.6*ia-.9*ba])
  chest=vec([-2.8-1.6*w+5.0*ib-8.8*bb+2.9*inhale-1.3*breath+.8*idle,-w*9.1*math.cos(a-.27)-11*ia+7.8*ba+.46*lead,.5-w*3.5*math.sin(a-.39)+3.6*ia-2.2*ba-3*swayturn])
  head=vec([.1+.75*idle+1.2*w*math.sin(2*a+.19)+5.6*ib-11.0*bb+2.4*f1-2.5*f2-1.2*breath,-2+5.3*gaze+w*4.6*math.cos(a-.31)-22.0*ib+10.2*bb+lead*.9,1.2+w*2.1*math.sin(a-.22)+3.2*ib-1.7*bb])
  dy=-.25+w*(-.47-.16*math.cos(2*a+.12))+.03*ib-.26*bb+.10*inhale-.08*breath
  pp=vec([-w*.42*math.sin(a-.18)+swayturn+.37*ia-.27*bb,dy,-.12*ia-.17*bb-.11*w*math.sin(2*a-.06)])
  hp=rot(hips);tor=hp*rot(chest)
  for sd in ('r','l'):
   hip=self.hips+pp+hp.apply(P['thigh_'+sd]-self.hips);ank,_=feet[sd];L=norm(P['thigh_'+sd]-P['shin_'+sd])+norm(P['shin_'+sd]-P['shoe_'+sd])-.075;v=hip-ank;dycap=math.sqrt(max(.01,L*L-v[0]**2-v[2]**2));pp[1]-=max(0.,v[1]-dycap)
  torigin=self.hips+pp+hp.apply(self.torso-self.hips);r={'pelvis':hips,'torso':chest,'head':head};errs=[]
  for sd,s in [('r',-1),('l',1)]:
   k='thigh_'+sd;j='shin_'+sd;e='shoe_'+sd;hi=self.hips+pp+hp.apply(P[k]-self.hips);at,rfoot=feet[sd];rr,err=self.solve(k,j,e,hi,hp,at,vec([.025*s,.015,-1.]),rfoot);r.update(rr);errs.append(('leg',err))
  # Both tools are occupied. On a walk the long pipe hangs diagonally outside the right leg;
  # the left arm has less fore/aft swing than the unencumbered elbow.
  left=P['grip_l']+vec([1.08,1.42,-1.55]);right=P['grip_r']+vec([-1.93,1.03,-1.23])
  left+=vec([.06*w*math.cos(a),.18*w*math.sin(a-.55),-.48*w*math.sin(a-.2)])
  right+=vec([-.11*w*math.sin(a+.13),.24*w*math.cos(a+.27),.87*w*math.sin(a+.20)])
  left+=vec([.04*idle,.10*idle,-.08*idle]);right+=vec([-.04*idle,.06*idle,.07*idle])
  left+=vec([.30*bb,-.14*bb,-.28*bb]);right+=vec([-.35*ib,.12*ib,-.24*ib])
  H=rot(head)
  # Solve real lower-arm orientation before the wrist, avoiding a disconnected wrist bend
  # and bottle-through-forearm poses. Prop remains distal from wrist.
  def forearm(sd,pt):
   sign=1 if sd=='l' else -1
   sh=torigin+tor.apply(P['upper_'+sd]-self.torso);ta=torigin+tor.apply(pt-self.torso);pol=tor.apply(vec([sign*.72,-.30,.95]))
   q,_=self.solve('upper_'+sd,'lower_'+sd,'grip_'+sd,sh,tor,ta,pol,tor)
   return rot(q['upper_'+sd])*rot(q['lower_'+sd])
  wristL=rot([-9+4*ia+3*w*math.cos(a-.35), -10-15*ia-22*f1+40*f2,-4+8*ia-4*f2])
  glight=P['head']+H.apply(vec([2.95,2.12,-8.15]))
  leftbase=left.copy()
  for ii in range(10 if ia>.00001 else 0):
   lrot=forearm('l',left)*wristL
   aimpt=glight-lrot.apply(self.prop_center); target=mix(leftbase,aimpt,ia)
   target[2]-=1.62*math.sin(math.pi*ia)
   left=mix(left,target,.57)
  lrot=forearm('l',left)*wristL
  # The straight shaft has +Y toward the open end. Aim its real hollow end toward the lip point,
  # and keep the heated bead forward/outside the figure. Roll around the shaft during the light blow.
  inward=H.apply(unit(vec([.12,.14,.982])));z0=H.apply(vec([-1.,-.08,.03]));z=unit(z0-inward*(z0@inward));x=unit(np.cross(inward,z));z=np.cross(x,inward)
  targetR=SO.from_matrix(np.stack([x,inward,z],axis=1))*ry(11*twirl-5*breath)
  baseR=forearm('r',right)*rot([-22+3*w*math.sin(a+.31)-3*ib, 3-2*w*math.cos(a-.11), 9+2*ib])
  # Quaternion shortest path ensures a smooth change of shaft axis.
  from scipy.spatial.transform import Slerp
  rrot=Slerp([0.,1.],SO.concatenate([baseR,targetR]))([ba])[0]
  lip=P['head']+H.apply(self.mouth_face-P['head'])
  endgap=(.055+.045*(1-breath))
  contact=lip-inward*endgap
  dest=contact-rrot.apply(self.pipe_mouth)
  right=mix(right,dest,ba);right[2]-=2.15*math.sin(math.pi*ba);right[0]-=.75*math.sin(math.pi*ba)
  for sd,s,pt,des in [('r',-1,right,rrot),('l',1,left,lrot)]:
   sh=torigin+tor.apply(P['upper_'+sd]-self.torso);ta=torigin+tor.apply(pt-self.torso);pol=tor.apply(vec([s*.72,-.30,.95]));rr,err=self.solve('upper_'+sd,'lower_'+sd,'grip_'+sd,sh,tor,ta,pol,tor*des);r.update(rr);errs.append(('arm',err))
  self.errors.extend((n,k,e) for k,e in errs if e>.012)
  return {'t':round(t,7),'r':{k:np.round(v,5).tolist() for k,v in r.items()},'p':{'pelvis':np.round(pp,5).tolist()}},{'t':round(t,7),'p':np.round(roots,6).tolist(),'yaw':round(rootyaw,6)}
 def export(self):
  out={'schema':'lastcitadel.lab.motion.r2/1','unit':'1/16 block','notes':'Frames in place. Apply per-clip trajectory exactly once. Forward is -Z in D; positive local X shoe pitch lifts toe. Animate the world path from clip origin.','playlist':PLAY,'clips':{}}
  for name,d in CLIPS.items():
   count=round(40*d); frames=[];traj=[]
   for i in range(count+1):
    f,w=self.pose(name,d*i/count);frames.append(f);traj.append(w)
   out['clips'][name]={'duration':d,'loop':name in ('idle','walk'),'frames':frames,'trajectory':traj}
  return out
if __name__=='__main__':
 app=Glassblower(json.loads(Path(sys.argv[1]).read_text()));out=app.export();Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print('stride',app.D,'clips',len(out['clips']),'frames',sum(len(c['frames']) for c in out['clips'].values()),'errors',len(app.errors),sorted(app.errors,key=lambda x:-x[2])[:6])
