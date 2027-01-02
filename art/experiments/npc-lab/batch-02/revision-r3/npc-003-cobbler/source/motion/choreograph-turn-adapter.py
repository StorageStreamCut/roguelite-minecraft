"""LastCitadel NPC 003 R2. Model-space choreography for the approved shape contract.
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
T=1.25; ST=.585; D=11.2
CLIPS=dict(idle=3.0,start=1.0,walk=T,stop=1.0,turn=2.25,inspect_welt=4.5,buff_heel=4.25)
PLAY=[{'clip':'idle','duration':1.5},{'clip':'start'},{'clip':'walk','repeat':3},{'clip':'stop'},{'clip':'turn'},{'clip':'inspect_welt'},{'clip':'buff_heel'},{'clip':'idle','duration':1.5}]
class Cobbler:
 def __init__(self,j):
  self.N=j.get('nodes',j.get('N'));self.B=j.get('boxes',j.get('B'));assert self.N and self.B
  self.P={n:vec(v['p']) for n,v in self.N.items()}
  self.D=D=min(11.9,1.02*(self.P['thigh_r'][1]-self.P['shoe_r'][1]))
  self.hips=self.P['pelvis'];self.torso=self.P['torso'];self.shoulder=self.P['upper_l'][1]
  self.steps={};self.soles={}
  for sd in ('r','l'):
   shoe=self.P['shoe_'+sd];boxes=[b for b in self.B if b['b']=='shoe_'+sd and ('sole' in b['n'].lower() or 'heel' in b['n'].lower()) and 'loop' not in b['n'].lower()]
   box0=min(vec(b['c'])[1]-vec(b['s'])[1]*.5 for b in boxes)
   boxes=[b for b in boxes if vec(b['c'])[1]-vec(b['s'])[1]*.5<box0+.13]
   low=min(b['c'][2]-b['s'][2]*.5 for b in boxes);high=max(b['c'][2]+b['s'][2]*.5 for b in boxes)
   self.soles[sd]=(box0,low-shoe[2],high-shoe[2])
  def attached(node,terms):
   matches=[b for b in self.B if b['b']==node]
   for term in terms:
    hits=[b for b in matches if term in b['n'].lower()]
    if hits:return hits[0]
   raise RuntimeError(f'missing {node},{terms}')
  h=attached('shoe_last',['low heel','heel','workpiece / welt','welt']);b=attached('wax_dauber',['bristle','brush ferrule'])
  self.heel=vec(h['c'])-self.P['grip_l']+vec([0,-.12*h['s'][1],.5*h['s'][2]])
  from itertools import product
  bc=vec(b['c'])-self.P['grip_r']+rot(b.get('r',[0,0,0])).apply(vec(list(product([-1,1],repeat=3)))*vec(b['s'])/2); endface=rot([-16,-68,12]).apply(vec([0,0,1])); self.brush=bc[np.argmax(rot([25,-80,-12]).apply(bc)@(-endface))]
  self.heelspan=.65
  self.errors=[];self.last={}
 def travel(self,n,t):
  d=CLIPS[n];u=clamp(t/d);D=self.D
  if n=='walk':return vec([0,0,-D*u]),0.
  if n=='start':
   dist=D*(.5-ST/2);return vec([0,0,-dist*u**(d*D/(T*dist))]),0.
  if n=='stop':
   dist=D*ST/2;return vec([0,0,-dist*(1-(1-u)**(d*D/(T*dist)))]),0.
  if n=='turn':return vec([0,0,0]),-64*ease(u,.07,.94)
  return vec([0,0,0]),0.
 def feet(self,n,t,sd,world):
  d=CLIPS[n];u=clamp(t/d);s=1 if sd=='l' else -1;D=self.D;shoe=self.P['shoe_'+sd];floor,ztoe,zheel=self.soles[sd];Tlocal,rootyaw=world
  q=(t/T+(.5 if sd=='l' else 0))%1
  base=vec([shoe[0],floor,shoe[2]]);swing=0.;pitch=0.;fyaw=0.; z=0.;dx=0.
  if n=='walk':
   if q<ST:
    z=D*(q-ST*.5);pitch=9*(1-ease(q,0,.12))-14*ease(q,.43,ST)
   else:
    a=(q-ST)/(1-ST);z=D*(q-ST*.5-ss(a));swing=1.65*math.sin(math.pi*a)**1.45; pitch=-14+23*ss(a)+5*math.sin(2*math.pi*a)*math.sin(math.pi*a);dx=s*.10*math.sin(math.pi*a)**2
   base+=vec([dx,swing,z])+Tlocal
  elif n in ('start','stop'):
   if n=='start':
    mov=sd=='r';z=-D*.5*ease(u,.22,.93) if mov else 0.;swing=1.55*math.sin(math.pi*ease(u,.22,.93))**1.25 if mov else 0.
    pitch=(-9*hump(u,.12,.25,.33,.54)+9*ease(u,.60,.92)) if mov else -14*ease(.50,.43,ST)*ease(u,.55,1.)
   else:
    mov=sd=='l';z=(D*(.5-ST/2)-D*.5*ease(u,.10,.80)) if mov else -D*ST/2;swing=1.45*math.sin(math.pi*ease(u,.10,.80))**1.25 if mov else 0.
    pitch=(-14*ease(.50,.43,ST)*(1-ease(u,0,.55))+8*hump(u,.45,.72,.81,.97)) if mov else 9*(1-ease(u,0,.24))
   base+=vec([0,swing,z])
  elif n=='turn':
   if sd=='r':
    s1=ease(u,.12,.37);s2=ease(u,.68,.91);fyaw=-34*s1-30*s2; swing=1.25*math.sin(math.pi*s1)**1.4+1.1*math.sin(math.pi*s2)**1.4;pitch=-6*math.sin(2*math.pi*s1)-5*math.sin(2*math.pi*s2)
   else:
    s1=ease(u,.39,.66);fyaw=-64*s1;swing=1.5*math.sin(math.pi*s1)**1.3;pitch=-7*math.sin(2*math.pi*s1)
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
  elif n=='start':p=(.5+.5*ease(u,.03,1))%1;w=ease(u,.12,1)
  elif n=='stop':p=.5*ease(u,0,.91);w=1-ease(u,0,.93)
  a=p*2*math.pi;idle=math.sin(2*math.pi*t/CLIPS['idle']) if n=='idle' else 0.; look=math.sin(2*math.pi*t/CLIPS['idle'])**3 if n=='idle' else 0
  ia=hump(t,.35,1.25,3.0,4.35) if n=='inspect_welt' else 0.;ib=hump(t,.07,.64,3.22,4.25) if n=='inspect_welt' else 0.; reveal=hump(t,.98,1.76,2.52,3.28) if n=='inspect_welt' else 0.
  wa=hump(t,.12,.97,2.97,4.05) if n=='buff_heel' else 0.; wb=hump(t,.05,.65,3.13,4.2) if n=='buff_heel' else 0.
  # Three deliberate shoe-polishing passes of dissimilar length and velocity, then a soft lift.
  stroke=(self.curve(n,t,[(0,0),(.95,-.74),(1.24,.82),(1.51,-.89),(1.88,.96),(2.19,-.80),(2.60,.55),(2.83,-.35),(3.00,0),(4.25,0)]) if n=='buff_heel' else 0.)
  tr=n=='turn';swayturn=(.56*hump(u,0,.12,.25,.39)-.55*hump(u,.26,.39,.56,.71)+.5*hump(u,.57,.70,.81,.97)) if tr else 0
  armlead=(-12*math.sin(2*math.pi*u)*math.sin(math.pi*u)) if tr else 0.
  if tr and getattr(self,'mirror_turn',False): swayturn=-swayturn;armlead=-armlead
  # The hip first seats over the foot; shoulder counter-rotates independently. No common global scale.
  hips=vec([w*6.4*math.cos(a-.14)+.35*idle, w*6.7*math.cos(a)+2.5*ia-2*wa+armlead*.3,w*3.0*math.sin(a-.40)+swayturn*3.1-1.6*ia])
  chest=vec([-3.0-2.0*w-7*ia-8*wa-1.5*stroke+1.3*idle, -w*14.2*math.cos(a-.17)-12.5*ia-8.5*wa+3.4*stroke+armlead*.86, .5-w*5.2*math.sin(a-.5)-3.4*ia+2.5*wa-swayturn*3.1])
  head=vec([-3.2+1.1*idle-1.4*w*math.cos(2*a-.22)-17.5*ib-14*wb-2*reveal, -1.7+4.0*look+w*5.5*math.cos(a-.32)-8.5*ib-5*wb+armlead*.90, 1.6+w*2.7*math.sin(a-.15)+2.4*ib-1.7*wb])
  dy=-.47+w*(-.36-.19*math.cos(2*a-.15))-.18*ia-.24*wa-.12*abs(stroke)
  pp=vec([-w*.54*math.sin(a-.26)+swayturn+.28*ia-.21*wa,dy,-.17*ia-.34*wa-.14*w*math.sin(2*a-.1)])
  hp=rot(hips);tor=hp*rot(chest); # actual top and bottom transform in root-relative D-space
  for sd in ('r','l'):
   hip=self.hips+pp+hp.apply(P['thigh_'+sd]-self.hips);ank,_=feet[sd];L=norm(P['thigh_'+sd]-P['shin_'+sd])+norm(P['shin_'+sd]-P['shoe_'+sd])-.065;v=hip-ank;dycap=math.sqrt(max(.01,L*L-v[0]**2-v[2]**2));pp[1]-=max(0.,v[1]-dycap)
  torigin=self.hips+pp+hp.apply(self.torso-self.hips);r={'pelvis':hips,'torso':chest,'head':head};errs=[]
  for sd,s in [('r',-1),('l',1)]:
   k='thigh_'+sd;j='shin_'+sd;e='shoe_'+sd;hi=self.hips+pp+hp.apply(P[k]-self.hips);at,rfoot=feet[sd];rr,err=self.solve(k,j,e,hi,hp,at,vec([.028*s,.04,-1.]),rfoot);r.update(rr);errs.append(('leg',err))
  # Targets below are in chest rest coordinates. Carrier keeps the workpiece clear of the smock;
  # wrist flexion leads slightly, then the head reads the exposed welt. The brush stays attached.
  left=P['grip_l'].copy();right=P['grip_r'].copy();g=P['grip_l'];h=self.shoulder; left+=vec([1.08,1.08,-1.95]);right+=vec([-1.38,1.29,-1.65]);
  left+=vec([.09*w*math.sin(a),w*.27*math.sin(a-.5),-.40*w*math.sin(a-.4)]);right+=vec([-.10*w*math.sin(a),w*.34*math.sin(a+.1),1.25*w*math.sin(a+.23)])
  left+=vec([.05*idle,.12*idle,-.10*idle]);right+=vec([-.06*idle,.09*idle,.04*idle])
  left=mix(left,[2.55,h-1.10,-5.91],ia);left=mix(left,[2.25,h-2.24,-5.85],wa);left[2]-=1.85*(math.sin(math.pi*ia)+math.sin(math.pi*wa))
  lrot=rot([-9+10*ia-17*reveal-7*wa,9+24*ia+15*reveal-77*wa, -6-22*ia-9*reveal+18*wa]);rrot=rot([-12-6*ia+37*wa, 5+13*ia-85*wa,5+7*ia-17*wa])
  heel=left+lrot.apply(self.heel);rt_ins=vec([-6.15,h-4.1,-3.15]);touch=lrot.apply(self.heel+vec([self.heelspan*stroke,0,.03])); rt_buff=left+touch-rrot.apply(self.brush)
  right=mix(right,rt_ins,ia);right=mix(right,rt_buff,wa);right[2]-=3.15*math.sin(math.pi*wa);right[0]-=.93*math.sin(math.pi*wa)
  for sd,s,pt,des in [('r',-1,right,rrot),('l',1,left,lrot)]:
   sh=torigin+tor.apply(P['upper_'+sd]-self.torso);ta=torigin+tor.apply(pt-self.torso);pol=tor.apply(vec([s*.89,-.21,.88]));rr,err=self.solve('upper_'+sd,'lower_'+sd,'grip_'+sd,sh,tor,ta,pol,tor*des);r.update(rr);errs.append(('arm',err))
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
 app=Cobbler(json.loads(Path(sys.argv[1]).read_text()));out=app.export();Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print('stride',app.D,'clips',len(out['clips']),'frames',sum(len(c['frames']) for c in out['clips'].values()),'errors',len(app.errors),sorted(app.errors,key=lambda x:-x[2])[:6])
