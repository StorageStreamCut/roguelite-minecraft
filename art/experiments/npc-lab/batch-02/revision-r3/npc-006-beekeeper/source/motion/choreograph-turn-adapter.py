"""LastCitadel NPC 006 R2. Model-space choreography for the approved shape contract.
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
T=1.45; ST=.628
CLIPS=dict(idle=3.4,start=1.2,walk=T,stop=1.20,turn=2.50,inspect_comb=5.0,work_bellows=4.8)
PLAY=[{'clip':'idle','duration':1.7},{'clip':'start'},{'clip':'walk','repeat':3},{'clip':'stop'},{'clip':'turn'},{'clip':'inspect_comb'},{'clip':'work_bellows'},{'clip':'idle','duration':1.7}]
class Beekeeper:
 def __init__(self,j):
  self.N=j.get('nodes',j.get('N'));self.B=j.get('boxes',j.get('B'));self.P={n:vec(v['p']) for n,v in self.N.items()}
  self.D=min(12.1,1.08*(self.P['thigh_r'][1]-self.P['shoe_r'][1]));self.hips=self.P['pelvis'];self.torso=self.P['torso'];self.shoulder=self.P['upper_l'][1]
  self.steps={};self.soles={}
  for sd in ('r','l'):
   shoe=self.P['shoe_'+sd];boxes=[b for b in self.B if b['b']=='shoe_'+sd];box0=min(vec(b['c'])[1]-vec(b['s'])[1]*.5 for b in boxes)
   boxes=[b for b in boxes if vec(b['c'])[1]-vec(b['s'])[1]*.5<box0+.10];low=min(b['c'][2]-b['s'][2]*.5 for b in boxes);high=max(b['c'][2]+b['s'][2]*.5 for b in boxes);self.soles[sd]=(box0,low-shoe[2],high-shoe[2])
  def find(pred,desc):
   hits=[b for b in self.B if pred(b)];assert hits,desc;return hits
  props=find(lambda b:b['b']=='comb_frame','comb frame')
  self.comb=max(props,key=lambda b:np.prod(b['s']));self.comb_center=vec(self.comb['c'])-self.P['grip_l']
  nozzle=find(lambda b:b['b']=='smoker' and 'spout' in b['n'].lower(),'smoker spout')
  self.spout=vec(nozzle[-1]['c'])-self.P['grip_r'];self.errors=[];self.last={};self.work=[-6.75,-3.43,-5.98,.78,-.84,-.85,5.2,-67.,-6.6]
  # Solve thumb surface contact against the moving paddle using actual oriented cuboids.
  # The rigid lever rotates -8 degrees; a gloved thumb follows its surface, rather than a merely synchronized channel.
  pad=find(lambda b:b['b']=='pump_thumb' and 'pad' in b['n'].lower(),'thumb pad')[0]
  proximal=find(lambda b:b['b']=='pump_thumb' and 'pad' not in b['n'].lower(),'proximal thumb')[0]
  paddle=find(lambda b:b['b']=='bellows' and 'paddle' in b['n'].lower(),'lever paddle')[0]
  def b2(b,theta):
   R=rot([theta,0,0]);piv=self.P[b['b']];c=piv+R.apply(vec(b['c'])-piv);A=(R*rot(b['r'])).as_matrix();return c,A,vec(b['s'])/2
  def sat(A,B):
   c,a,h=A;d,b,j=B;n=d-c
   return max(abs(v@n)-np.abs(v@a)@h-np.abs(v@b)@j for v in [vec([1,0,0]),a[:,1],a[:,2],b[:,1],b[:,2]])
  self.pump_s=np.linspace(0,1,65);self.pump_a=[]
  for ss0 in self.pump_s:
   lever=b2(paddle,-8*ss0);nom=-8+48*ss0; choices=np.linspace(nom-10,nom+12,177)
   def score(theta):
    g=sat(b2(pad,theta),lever);root=sat(b2(proximal,theta),lever)
    return abs(g+.012)+2.5*max(0,-root-.06)+.0009*abs(theta-nom)
   self.pump_a.append(float(min(choices,key=score)))
 def travel(self,n,t):
  d=CLIPS[n];u=clamp(t/d);D=self.D
  if n=='walk':return vec([0,0,-D*u]),0.
  if n=='start':
   dist=D*(.5-ST/2);return vec([0,0,-dist*u**(d*D/(T*dist))]),0.
  if n=='stop':
   dist=D*ST/2;return vec([0,0,-dist*(1-(1-u)**(d*D/(T*dist)))]),0.
  if n=='turn':return vec([0,0,0]),54*ease(u,.05,.97)
  return vec([0,0,0]),0.
 def feet(self,n,t,sd,world):
  d=CLIPS[n];u=clamp(t/d);s=1 if sd=='l' else -1;D=self.D;shoe=self.P['shoe_'+sd];floor,ztoe,zheel=self.soles[sd];Tlocal,rootyaw=world
  q=(t/T+(.5 if sd=='l' else 0))%1
  base=vec([shoe[0],floor,shoe[2]]);swing=0.;pitch=0.;fyaw=0.; z=0.;dx=0.
  if n=='walk':
   if q<ST:
    z=D*(q-ST*.5);pitch=6*(1-ease(q,0,.15))-12*ease(q,.48,ST)
   else:
    a=(q-ST)/(1-ST);z=D*(q-ST*.5-ss(a));swing=1.02*math.sin(math.pi*a)**1.45; pitch=-12+18*ss(a)+2*math.sin(2*math.pi*a)*math.sin(math.pi*a);dx=s*.10*math.sin(math.pi*a)**2
   base+=vec([dx,swing,z])+Tlocal
  elif n in ('start','stop'):
   if n=='start':
    mov=sd=='r';z=-D*.5*ease(u,.22,.93) if mov else 0.;swing=1.0*math.sin(math.pi*ease(u,.22,.93))**1.25 if mov else 0.
    pitch=(-9*hump(u,.12,.25,.33,.54)+6*ease(u,.60,.92)) if mov else -12*ease(.50,.48,ST)*ease(u,.55,1.)
   else:
    mov=sd=='l';z=(D*(.5-ST/2)-D*.5*ease(u,.10,.80)) if mov else -D*ST/2;swing=1.18*math.sin(math.pi*ease(u,.10,.80))**1.25 if mov else 0.
    pitch=(-12*ease(.50,.48,ST)*(1-ease(u,0,.55))+8*hump(u,.45,.72,.81,.97)) if mov else 6*(1-ease(u,0,.27))
   base+=vec([0,swing,z])
  elif n=='turn':
   if sd=='l':
    s1=ease(u,.09,.36);s2=ease(u,.70,.94);fyaw=28*s1+26*s2; swing=1.08*math.sin(math.pi*s1)**1.4+.98*math.sin(math.pi*s2)**1.4;pitch=-5*math.sin(2*math.pi*s1)-4*math.sin(2*math.pi*s2)
   else:
    s1=ease(u,.39,.66);fyaw=54*s1;swing=1.0*math.sin(math.pi*s1)**1.3;pitch=-7*math.sin(2*math.pi*s1)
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
 def mechanism(self,squeeze):
  return {'bellows':[-8.0*squeeze,0,0], 'pump_thumb':[float(np.interp(squeeze,self.pump_s,self.pump_a)),0,0]}
 def pose(self,n,t):
  u=clamp(t/CLIPS[n]);P=self.P;world=self.travel(n,t);roots,rootyaw=world; feet={sd:self.feet(n,t,sd,world) for sd in ('r','l')};w=0;p=0
  if n=='walk':p=(t/T)%1;w=1.
  elif n=='start':p=(.5+.5*ease(u,.07,1))%1;w=ease(u,.15,1)
  elif n=='stop':p=.5*ease(u,0,.92);w=1-ease(u,0,.95)
  a=p*2*math.pi;idle=math.sin(2*math.pi*t/CLIPS['idle']) if n=='idle' else 0.;scan=math.sin(2*math.pi*t/CLIPS['idle'])**3 if n=='idle' else 0.
  ia=hump(t,.66,1.73,3.8,4.90) if n=='inspect_comb' else 0.
  ib=hump(t,.04,.68,4.0,4.98) if n=='inspect_comb' else 0.
  tilt=hump(t,1.65,2.38,2.96,3.74) if n=='inspect_comb' else 0.
  s1=hump(t,1.30,1.68,1.91,2.32) if n=='work_bellows' else 0.
  s2=hump(t,2.51,2.77,3.02,3.36) if n=='work_bellows' else 0.
  squeeze=s1+.73*s2
  ba=hump(t,.58,1.27,3.52,4.63) if n=='work_bellows' else 0.
  bb=hump(t,.06,.64,3.76,4.79) if n=='work_bellows' else 0.
  tr=n=='turn';swayturn=(-.44*hump(u,.02,.14,.27,.39)+.48*hump(u,.28,.42,.61,.74)-.44*hump(u,.60,.72,.84,.97)) if tr else 0.
  lead=(10.7*hump(u,.01,.24,.68,.98)) if tr else 0.
  # A-line heavy protective layers: smoother cadence, settled pelvis; rotate head before the observed task.
  if tr and getattr(self,'mirror_turn',False): swayturn=-swayturn;lead=-lead
  hips=vec([1.+w*3.1*math.cos(a-.16)+.20*idle, w*4.8*math.cos(a)-1.9*ia+2.6*ba+.18*lead,w*2.7*math.sin(a-.49)+2.4*swayturn-1.6*ia-.9*squeeze])
  chest=vec([-2.8-1.7*w-7.5*ib-5.8*bb-2.0*squeeze+1.0*idle,-w*9.2*math.cos(a-.33)-10.1*ia+7.6*ba+.53*lead,.9-w*4.2*math.sin(a-.38)-3.4*ia+1.8*ba-3*swayturn])
  head=vec([.8+.6*idle+1.25*w*math.sin(2*a+.13)-24.0*ib-16.5*bb-2.8*squeeze-3*tilt,-2+5.4*scan+w*4.1*math.cos(a-.34)-22*ib-12.6*bb+lead*.95,1.2+w*2.25*math.sin(a-.13)+3.6*ib-2.3*bb])
  dy=-.28+w*(-.40-.12*math.cos(2*a+.21))-.28*ia-.19*bb-.11*squeeze
  pp=vec([-w*.43*math.sin(a-.34)+swayturn+.28*ia-.25*bb,dy,-.10*ia-.22*bb+.10*w*math.sin(2*a-.10)])
  hp=rot(hips);tor=hp*rot(chest)
  for sd in ('r','l'):
   hip=self.hips+pp+hp.apply(P['thigh_'+sd]-self.hips);ank,_=feet[sd];L=norm(P['thigh_'+sd]-P['shin_'+sd])+norm(P['shin_'+sd]-P['shoe_'+sd])-.075;v=hip-ank;dycap=math.sqrt(max(.01,L*L-v[0]**2-v[2]**2));pp[1]-=max(0.,v[1]-dycap)
  torigin=self.hips+pp+hp.apply(self.torso-self.hips);r={'pelvis':hips,'torso':chest,'head':head};errs=[]
  for sd,s in [('r',-1),('l',1)]:
   k='thigh_'+sd;j='shin_'+sd;e='shoe_'+sd;hi=self.hips+pp+hp.apply(P[k]-self.hips);at,rfoot=feet[sd];rr,err=self.solve(k,j,e,hi,hp,at,vec([.025*s,.015,-1.]),rfoot);r.update(rr);errs.append(('leg',err))
  # Both tools have mass; left fingers hold the broad frame, right palm never releases smoker handle.
  left=P['grip_l']+vec([2.25,1.32,-2.25]);right=P['grip_r']+vec([-2.20,1.42,-1.72])
  left+=vec([.08*w*math.cos(a-.22),.15*w*math.sin(a-.75),-.41*w*math.sin(a-.16)])
  right+=vec([-.11*w*math.sin(a+.08),.25*w*math.cos(a+.13),.71*w*math.sin(a+.39)])
  left+=vec([.035*idle,.07*idle,-.05*idle]);right+=vec([-.055*idle,.07*idle,.055*idle])
  left+=vec([.22*bb,.10*bb,-.22*bb]);right+=vec([-.31*ib,.12*ib,-.17*ib])
  # Real lower-arm orientations, preserving natural wrist motion and clearing protective cuffs.
  def forearm(sd,pt):
   sign=1 if sd=='l' else -1
   sh=torigin+tor.apply(P['upper_'+sd]-self.torso);ta=torigin+tor.apply(pt-self.torso);pol=tor.apply(mix(vec([sign*.76,-.28,.94]),vec(self.work[3:6]),ba if sd=='r' else 0))
   q,_=self.solve('upper_'+sd,'lower_'+sd,'grip_'+sd,sh,tor,ta,pol,tor)
   return rot(q['upper_'+sd])*rot(q['lower_'+sd])
  from scipy.spatial.transform import Slerp
  leftbase=left.copy();wristL=rot([-4+2*w*math.cos(a-.33)-2*ia-2*tilt-1*ba, 6-4*w*math.sin(a-.21)-13*ia+19*tilt+11*ba, -3+3*ia+4*tilt+3*ba])
  # Frame stays lateral and forward enough to avoid hat/face/coat. Rotate the actual wax surface.
  combView=vec([5.30,self.shoulder-1.95,-7.10])+vec([.15*tilt,-.35*tilt,-.18*tilt]);combSmoke=vec([7.05,self.shoulder-6.15,-7.60])
  for ii in range(10 if ia+ba>.00001 else 0):
   lrot=forearm('l',left)*wristL
   handView=combView-lrot.apply(self.comb_center);target=mix(leftbase,handView,ia);target[2]-=1.75*math.sin(math.pi*ia)
   target=mix(target,combSmoke-lrot.apply(self.comb_center),ba);target[2]-=1.30*math.sin(math.pi*ba)
   left=mix(left,target,.57)
  lrot=forearm('l',left)*wristL
  # The nozzle points into the space beside the lowered comb, outside the body.
  targetR=vec([self.work[0],self.shoulder+self.work[1],self.work[2]])+vec([-.03*squeeze,-.10*squeeze,-.19*squeeze])
  right=mix(right,targetR,ba);right[2]-=1.65*math.sin(math.pi*ba);right[0]-=.72*math.sin(math.pi*ba)
  rrot=forearm('r',right)*rot([7+2*w*math.sin(a+.27)+(self.work[6]-7)*ba+.8*squeeze, 8+3*w*math.cos(a+.22)+(self.work[7]-8)*ba+3*squeeze, 4+(self.work[8]-4)*ba])
  for sd,s,pt,des in [('r',-1,right,rrot),('l',1,left,lrot)]:
   sh=torigin+tor.apply(P['upper_'+sd]-self.torso);ta=torigin+tor.apply(pt-self.torso);pol=tor.apply(mix(vec([s*.76,-.28,.94]),vec(self.work[3:6]),ba if sd=='r' else 0));rr,err=self.solve('upper_'+sd,'lower_'+sd,'grip_'+sd,sh,tor,ta,pol,tor*des);r.update(rr);errs.append(('arm',err))
  # Additional mechanism parameter inserted after the frozen hand/hinge landmarks arrive.
  for key,angles in self.mechanism(squeeze).items():r[key]=angles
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
 app=Beekeeper(json.loads(Path(sys.argv[1]).read_text()));out=app.export();Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print('stride',app.D,'clips',len(out['clips']),'frames',sum(len(c['frames']) for c in out['clips'].values()),'errors',len(app.errors),sorted(app.errors,key=lambda x:-x[2])[:6])
