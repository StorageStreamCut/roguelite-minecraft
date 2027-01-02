"""LastCitadel NPC 004 R2. Model-space choreography for the approved shape contract.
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
T=1.35; ST=.602
CLIPS=dict(idle=3.4,start=1.05,walk=T,stop=1.05,turn=2.15,assess_specimen=4.8,check_vial=3.65)
PLAY=[{'clip':'idle','duration':1.7},{'clip':'start'},{'clip':'walk','repeat':3},{'clip':'stop'},{'clip':'turn'},{'clip':'assess_specimen'},{'clip':'check_vial'},{'clip':'idle','duration':1.7}]
class Apothecary:
 def __init__(self,j):
  self.N=j.get('nodes',j.get('N'));self.B=j.get('boxes',j.get('B'));self.P={n:vec(v['p']) for n,v in self.N.items()}
  self.D=min(13.45,1.04*(self.P['thigh_r'][1]-self.P['shoe_r'][1]));self.hips=self.P['pelvis'];self.torso=self.P['torso'];self.shoulder=self.P['upper_l'][1]
  self.steps={};self.soles={}
  for sd in ('r','l'):
   shoe=self.P['shoe_'+sd];boxes=[b for b in self.B if b['b']=='shoe_'+sd];box0=min(vec(b['c'])[1]-vec(b['s'])[1]*.5 for b in boxes)
   boxes=[b for b in boxes if vec(b['c'])[1]-vec(b['s'])[1]*.5<box0+.10];low=min(b['c'][2]-b['s'][2]*.5 for b in boxes);high=max(b['c'][2]+b['s'][2]*.5 for b in boxes);self.soles[sd]=(box0,low-shoe[2],high-shoe[2])
  def find(pred,desc):
   hits=[b for b in self.B if pred(b)];assert hits,desc;return hits
  lens=find(lambda b:b['b']=='head' and 'loupe' in b['n'].lower() and 'frame' in b['n'].lower(),'loupe frame')
  self.lens=np.mean([vec(b['c']) for b in lens],axis=0)-self.P['head']
  leaves=find(lambda b:b['b']=='specimen' and ('leaf' in b['n'].lower() or 'flower' in b['n'].lower()),'leaf')
  # Select a distinct upper leaf, rather than a point inside the hand.
  self.sprig=vec(max(leaves,key=lambda b:b['c'][1])['c'])-self.P['grip_l']
  caps=find(lambda b:'cork' in b['n'].lower() and ('flask' in b['n'].lower() or 'vial' in b['n'].lower()),'vial cork')
  cap=min(caps,key=lambda b:b['c'][0]);self.cap=vec(cap['c'])+vec([0,cap['s'][1]/2,0]);self.cap_box=cap
  palms=find(lambda b:b['b'] in ('grip_r','lower_r') and 'palm' in b['n'].lower(),'right palm')
  self.palm=palms[0];self.thumb=find(lambda b:b['b'] in ('grip_r','lower_r') and 'thumb' in b['n'].lower(),'right thumb')[0]
  # Pinch presses the cap at an actual surface. Palm stays beside/above the cap.
  self.palm_c=vec(self.palm['c'])-self.P['grip_r'];self.palm_h=vec(self.palm['s'])*.5
  self.errors=[];self.last={}
 def travel(self,n,t):
  d=CLIPS[n];u=clamp(t/d);D=self.D
  if n=='walk':return vec([0,0,-D*u]),0.
  if n=='start':
   dist=D*(.5-ST/2);return vec([0,0,-dist*u**(d*D/(T*dist))]),0.
  if n=='stop':
   dist=D*ST/2;return vec([0,0,-dist*(1-(1-u)**(d*D/(T*dist)))]),0.
  if n=='turn':return vec([0,0,0]),73*ease(u,.07,.94)
  return vec([0,0,0]),0.
 def feet(self,n,t,sd,world):
  d=CLIPS[n];u=clamp(t/d);s=1 if sd=='l' else -1;D=self.D;shoe=self.P['shoe_'+sd];floor,ztoe,zheel=self.soles[sd];Tlocal,rootyaw=world
  q=(t/T+(.5 if sd=='l' else 0))%1
  base=vec([shoe[0],floor,shoe[2]]);swing=0.;pitch=0.;fyaw=0.; z=0.;dx=0.
  if n=='walk':
   if q<ST:
    z=D*(q-ST*.5);pitch=7*(1-ease(q,0,.11))-11*ease(q,.42,ST)
   else:
    a=(q-ST)/(1-ST);z=D*(q-ST*.5-ss(a));swing=1.26*math.sin(math.pi*a)**1.45; pitch=-11+18*ss(a)+3*math.sin(2*math.pi*a)*math.sin(math.pi*a);dx=s*.10*math.sin(math.pi*a)**2
   base+=vec([dx,swing,z])+Tlocal
  elif n in ('start','stop'):
   if n=='start':
    mov=sd=='r';z=-D*.5*ease(u,.22,.93) if mov else 0.;swing=1.29*math.sin(math.pi*ease(u,.22,.93))**1.25 if mov else 0.
    pitch=(-9*hump(u,.12,.25,.33,.54)+7*ease(u,.60,.92)) if mov else -11*ease(.50,.42,ST)*ease(u,.55,1.)
   else:
    mov=sd=='l';z=(D*(.5-ST/2)-D*.5*ease(u,.10,.80)) if mov else -D*ST/2;swing=1.18*math.sin(math.pi*ease(u,.10,.80))**1.25 if mov else 0.
    pitch=(-11*ease(.50,.42,ST)*(1-ease(u,0,.55))+8*hump(u,.45,.72,.81,.97)) if mov else 7*(1-ease(u,0,.24))
   base+=vec([0,swing,z])
  elif n=='turn':
   if sd=='l':
    s1=ease(u,.12,.37);s2=ease(u,.68,.91);fyaw=37*s1+36*s2; swing=1.08*math.sin(math.pi*s1)**1.4+.98*math.sin(math.pi*s2)**1.4;pitch=-5*math.sin(2*math.pi*s1)-4*math.sin(2*math.pi*s2)
   else:
    s1=ease(u,.39,.66);fyaw=73*s1;swing=1.35*math.sin(math.pi*s1)**1.3;pitch=-7*math.sin(2*math.pi*s1)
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
  elif n=='start':p=(.5+.5*ease(u,.02,1))%1;w=ease(u,.15,1)
  elif n=='stop':p=.5*ease(u,0,.92);w=1-ease(u,0,.96)
  a=p*2*math.pi;idle=math.sin(2*math.pi*t/CLIPS['idle']) if n=='idle' else 0.;scan=(math.sin(2*math.pi*t/CLIPS['idle'])**3 if n=='idle' else 0.)
  ia=hump(t,.65,1.58,3.55,4.63) if n=='assess_specimen' else 0.
  ib=hump(t,.05,.79,3.8,4.78) if n=='assess_specimen' else 0.
  focus=hump(t,1.60,1.92,2.50,3.31) if n=='assess_specimen' else 0.
  second=hump(t,2.52,2.85,3.10,3.50) if n=='assess_specimen' else 0.
  va=hump(t,.46,1.22,2.50,3.44) if n=='check_vial' else 0.
  vb=hump(t,.06,.64,2.71,3.63) if n=='check_vial' else 0.
  press=hump(t,1.27,1.62,1.88,2.21) if n=='check_vial' else 0.
  twist=hump(t,1.73,2.06,2.22,2.48) if n=='check_vial' else 0.
  tr=n=='turn';swayturn=(-.46*hump(u,0,.13,.26,.38)+.42*hump(u,.27,.39,.59,.73)-.42*hump(u,.57,.70,.81,.97)) if tr else 0.
  lead=(13*hump(u,0,.25,.68,.99)) if tr else 0.
  if tr and getattr(self,'mirror_turn',False): swayturn=-swayturn;lead=-lead
  hips=vec([1.2+w*3.1*math.cos(a-.10)+.14*idle,w*4.9*math.cos(a)+2.4*ia-2.4*va+lead*.17,w*1.7*math.sin(a-.44)+1.85*swayturn-.75*ia+.85*vb])
  chest=vec([-4.9-2.8*w-5.8*ib-8.5*vb+1.15*idle,-w*9.5*math.cos(a-.20)-9.8*ia+7.5*va+lead*.32,1.1-w*3.0*math.sin(a-.62)-2.5*ia+1.8*va-swayturn*2.7])
  head=vec([1.3+.7*idle+1.25*w*math.sin(2*a+.41)-20.5*ib-26.5*vb+3*focus-3.5*second, -3+6*scan+3.3*w*math.cos(a-.62)-4.5*ib+5.0*vb+lead*1.1, 1.6+w*1.85*math.sin(a-.25)+2.5*ib-2.5*vb])
  dy=-.20+w*(-.68-.14*math.cos(2*a+.29))-.22*ib-.26*vb-.08*press
  pp=vec([-w*.32*math.sin(a-.18)+swayturn+.20*ia-.24*vb,dy,-.19*ia-.26*vb+.08*w*math.sin(2*a-.06)])
  hp=rot(hips);tor=hp*rot(chest)
  for sd in ('r','l'):
   hip=self.hips+pp+hp.apply(P['thigh_'+sd]-self.hips);ank,_=feet[sd];L=norm(P['thigh_'+sd]-P['shin_'+sd])+norm(P['shin_'+sd]-P['shoe_'+sd])-.075;v=hip-ank;dycap=math.sqrt(max(.01,L*L-v[0]**2-v[2]**2));pp[1]-=max(0.,v[1]-dycap)
  torigin=self.hips+pp+hp.apply(self.torso-self.hips);r={'pelvis':hips,'torso':chest,'head':head};errs=[]
  for sd,s in [('r',-1),('l',1)]:
   k='thigh_'+sd;j='shin_'+sd;e='shoe_'+sd;hi=self.hips+pp+hp.apply(P[k]-self.hips);at,rfoot=feet[sd];rr,err=self.solve(k,j,e,hi,hp,at,vec([.016*s,.01,-1.]),rfoot);r.update(rr);errs.append(('leg',err))
  # Carrying the sample with a relaxed bend of the elbow, never waving it in the face.
  left=P['grip_l']+vec([1.37,2.10,-2.31]);right=P['grip_r']+vec([-.58,.80,-.48])
  left+=vec([.05*w*math.cos(a),.22*w*math.sin(a-.66),-.64*w*math.sin(a-.18)])
  right+=vec([-.06*w*math.sin(a+.13),.40*w*math.cos(a+.27),2.02*w*math.sin(a+.20)])
  left+=vec([.06*idle,.12*idle,-.10*idle]);right+=vec([-.06*idle,.06*idle,.12*idle])
  left+=vec([.36*vb, .20*vb,-.25*vb]);right+=vec([-.37*ib,.12*ib,-.24*ib])
  lrot=rot([-9+7*w*math.cos(a-.36)-8*ia+11*second, 4-23*ia+17*focus-8*second, -8-11*ia+5*focus])
  rrot=rot([-5+12*w*math.sin(a+.16)+15*va+6*press, -8-88*va-9*twist, 4-36*va-4*press])
  # Lens-aim constraint: specimen's actual top leaf at a distance along the moving eye/loupe axis.
  # Work in torso space; use exact head orientation (not approximate neck direction).
  H=rot(head);lamp=self.P['head']+H.apply(self.lens+vec([0,0,-4.65+.35*focus-.22*second]))
  aimpt=lamp-lrot.apply(self.sprig);left=mix(left,aimpt,ia)
  left[2]-=2.10*math.sin(math.pi*ia)
  # Rotate hand around its lowest surface contact. Align this real skin contact to cork's upper face.
  from itertools import product
  corners=vec(self.thumb['c'])-P['grip_r']+rot(self.thumb.get('r',[0,0,0])).apply(vec(list(product([-1,1],repeat=3)))*vec(self.thumb['s'])/2)
  # The grip palm remains above the cap when checking it, with a little forward offset to clear other vials.
  palm_points=rrot.apply(corners); contact=palm_points[np.argmax(palm_points@unit(vec([.42,-.45,.78])))]
  touch=self.cap+vec([-.21,.06-.045*press,-.25])
  grip=touch-contact
  right=mix(right,grip,va);right[2]-=2.65*math.sin(math.pi*va)
  right[0]-=.75*math.sin(math.pi*va)
  for sd,s,pt,des in [('r',-1,right,rrot),('l',1,left,lrot)]:
   sh=torigin+tor.apply(P['upper_'+sd]-self.torso);ta=torigin+tor.apply(pt-self.torso);pol=tor.apply(vec([s*.62,-.25,.98]));rr,err=self.solve('upper_'+sd,'lower_'+sd,'grip_'+sd,sh,tor,ta,pol,tor*des);r.update(rr);errs.append(('arm',err))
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
 app=Apothecary(json.loads(Path(sys.argv[1]).read_text()));out=app.export();Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print('stride',app.D,'clips',len(out['clips']),'frames',sum(len(c['frames']) for c in out['clips'].values()),'errors',len(app.errors),sorted(app.errors,key=lambda x:-x[2])[:6])
