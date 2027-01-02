"""LastCitadel NPC 008 R2. Model-space choreography for the approved shape contract.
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
T=1.10; ST=.565
CLIPS=dict(idle=2.85,start=.95,walk=T,stop=1.0,turn=2.05,sight_flue=4.10,test_brush=4.45)
PLAY=[{'clip':'idle','duration':1.425},{'clip':'start'},{'clip':'walk','repeat':3},{'clip':'stop'},{'clip':'turn'},{'clip':'sight_flue'},{'clip':'test_brush'},{'clip':'idle','duration':1.425}]
class ChimneySweep:
 def __init__(self,j):
  self.N=j.get('nodes',j.get('N'));self.B=j.get('boxes',j.get('B'));self.P={n:vec(v['p']) for n,v in self.N.items()}
  self.D=min(12.8,1.08*(self.P['thigh_r'][1]-self.P['shoe_r'][1]));self.hips=self.P['pelvis'];self.torso=self.P['torso'];self.shoulder=self.P['upper_l'][1]
  self.steps={};self.soles={}
  for sd in ('r','l'):
   shoe=self.P['shoe_'+sd];boxes=[b for b in self.B if b['b']=='shoe_'+sd];box0=min(vec(b['c'])[1]-vec(b['s'])[1]*.5 for b in boxes)
   boxes=[b for b in boxes if vec(b['c'])[1]-vec(b['s'])[1]*.5<box0+.10];low=min(b['c'][2]-b['s'][2]*.5 for b in boxes);high=max(b['c'][2]+b['s'][2]*.5 for b in boxes);self.soles[sd]=(box0,low-shoe[2],high-shoe[2])
  def find(pred,desc):
   hits=[b for b in self.B if pred(b)];assert hits,desc;return hits
  props=find(lambda b:b['b']=='flue_brush','brush')
  from itertools import product
  def corners(b):return vec(b['c'])-self.P['grip_r']+rot(b.get('r',[0,0,0])).apply(vec(list(product([-1,1],repeat=3)))*vec(b['s'])/2)
  self.tool_pts=np.concatenate([corners(b) for b in self.B if b['b'] in ('flue_brush','spring_test')])
  spine=find(lambda b:b['b']=='flue_brush' and 'spine' in b['n'].lower(),'brush spine')[0]
  self.brush_center=vec(spine['c'])-self.P['grip_r'];self.axis=unit(self.brush_center)
  check=[b for b in props if any(x in b['n'].lower() for x in ('collar','ferrule','spring hub','shaft hub'))]
  self.brush_contact=(vec(check[0]['c'])-self.P['grip_r'] if check else self.brush_center-self.axis*.85)
  self.spring_box=next((b for b in self.B if b['b']=='spring_test' and 'tip' in b['n'].lower()),None)
  if self.spring_box:self.brush_contact=vec(self.spring_box['c'])-self.P['grip_r']
  visor=find(lambda b:b['b'] in ('head','cap') and any(x in b['n'].lower() for x in ('peak','visor','brim','bill')),'visor')[0]
  self.visor=vec([2.3668,29.194799,-4.140526])
  palm=find(lambda b:b['b']=='grip_l' and ('glove' in b['n'].lower() or 'palm' in b['n'].lower() or 'mitten' in b['n'].lower() or 'gauntlet' in b['n'].lower()),'left hand')[0]
  self.palm=palm;self.palm_c=vec(palm['c'])-self.P['grip_l'];self.palm_h=vec(palm['s'])*.5
  self.hand_pts=np.concatenate([vec(b['c'])-self.P['grip_l']+rot(b.get('r',[0,0,0])).apply(vec(list(product([-1,1],repeat=3)))*vec(b['s'])/2) for b in self.B if b['b']=='grip_l'])
  self.errors=[];self.last={}
 def travel(self,n,t):
  d=CLIPS[n];u=clamp(t/d);D=self.D
  if n=='walk':return vec([0,0,-D*u]),0.
  if n=='start':
   dist=D*(.5-ST/2);return vec([0,0,-dist*u**(d*D/(T*dist))]),0.
  if n=='stop':
   dist=D*ST/2;return vec([0,0,-dist*(1-(1-u)**(d*D/(T*dist)))]),0.
  if n=='turn':return vec([0,0,0]),88*ease(u,.06,.96)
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
   if sd=='l':
    s1=ease(u,.10,.34);s2=ease(u,.68,.93);fyaw=45*s1+43*s2; swing=1.08*math.sin(math.pi*s1)**1.4+.98*math.sin(math.pi*s2)**1.4;pitch=-5*math.sin(2*math.pi*s1)-4*math.sin(2*math.pi*s2)
   else:
    s1=ease(u,.39,.66);fyaw=88*s1;swing=1.35*math.sin(math.pi*s1)**1.3;pitch=-7*math.sin(2*math.pi*s1)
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
  elif n=='stop':p=.5*ease(u,0,.92);w=1-ease(u,0,.95)
  a=p*2*math.pi;idle=math.sin(2*math.pi*t/CLIPS['idle']) if n=='idle' else 0.;scan=math.sin(2*math.pi*t/CLIPS['idle'])**3 if n=='idle' else 0.
  ia=hump(t,.49,1.31,2.88,3.98) if n=='sight_flue' else 0.
  ib=hump(t,.02,.56,3.08,4.08) if n=='sight_flue' else 0.
  scan1=hump(t,1.27,1.72,2.19,2.72) if n=='sight_flue' else 0.
  scan2=hump(t,2.04,2.43,2.65,3.03) if n=='sight_flue' else 0.
  ta=hump(t,.37,1.31,3.43,4.34) if n=='test_brush' else 0.
  tb=hump(t,.06,.65,3.62,4.43) if n=='test_brush' else 0.
  hold=hump(t,.67,1.40,3.07,4.05) if n=='test_brush' else 0.
  press=hump(t,1.58,1.82,2.01,2.25) if n=='test_brush' else 0.
  rebound=hump(t,2.32,2.52,2.75,3.05) if n=='test_brush' else 0.
  tr=n=='turn';swayturn=(-.44*hump(u,.02,.14,.27,.39)+.40*hump(u,.28,.42,.61,.74)-.44*hump(u,.60,.72,.84,.97)) if tr else 0.
  lead=(13.4*hump(u,.01,.24,.68,.98)) if tr else 0.
  # He carries long ash rods: a brisk compact stride and restrained, asymmetric counterbalance.
  hips=vec([-1.0+w*4.3*math.cos(a-.10)+.24*idle+2.7*ib-3.1*tb,w*6.6*math.cos(a-.09)+1.2*ia-3.1*ta+.15*lead, -1.0+w*3.1*math.sin(a-.49)+2.4*swayturn-.9*ib+1.6*ta])
  chest=vec([-5.0-2.4*w+11.5*ib-8.3*tb-1.6*press+1.1*idle,-w*12.3*math.cos(a-.24)+10.8*ia-8.1*ta+.43*lead+4.0*scan1-3.1*scan2,1.8-w*4.75*math.sin(a-.40)+3.0*ia-2.3*ta-3*swayturn])
  head=vec([1.2+.65*idle+1.2*w*math.sin(2*a+.13)+8.2*ib+3.1*scan1-2.0*scan2-17.0*tb-2.0*press,-2+5.6*scan+4.8*w*math.cos(a-.34)-10.0*ib+3.6*scan1-3.1*scan2-15*tb+lead*.95,1.1+w*2.7*math.sin(a-.13)-1.9*ib+2.7*tb])
  dy=-.27+w*(-.42-.16*math.cos(2*a+.23))+.10*ib-.26*tb-.07*press
  pp=vec([-w*.54*math.sin(a-.28)+swayturn-.24*ib+.25*tb,dy,.21*ib-.31*tb+.08*w*math.sin(2*a-.10)])
  hp=rot(hips);tor=hp*rot(chest)
  for sd in ('r','l'):
   hip=self.hips+pp+hp.apply(P['thigh_'+sd]-self.hips);ank,_=feet[sd];L=norm(P['thigh_'+sd]-P['shin_'+sd])+norm(P['shin_'+sd]-P['shoe_'+sd])-.075;v=hip-ank;dycap=math.sqrt(max(.01,L*L-v[0]**2-v[2]**2));pp[1]-=max(0.,v[1]-dycap)
  torigin=self.hips+pp+hp.apply(self.torso-self.hips);r={'pelvis':hips,'torso':chest,'head':head};errs=[]
  for sd,s in [('r',-1),('l',1)]:
   k='thigh_'+sd;j='shin_'+sd;e='shoe_'+sd;hi=self.hips+pp+hp.apply(P[k]-self.hips);at,rfoot=feet[sd];rr,err=self.solve(k,j,e,hi,hp,at,vec([.020*s,.008,-1.]),rfoot);r.update(rr);errs.append(('leg',err))
  # Mild weighted accessories, not independent float. Rodcase remains attached to back.
  if 'rodcase' in P:r['rodcase']=[0,0,0]
  if 'scarf' in P:r['scarf']=[1.55*w*math.sin(a-.43)+.65*idle,.74*w*math.cos(a-.60),1.2*w*math.sin(a-.29)]
  H=rot(head)
  def arm(sd,pt,des):
   sign=1 if sd=='l' else -1
   sh=torigin+tor.apply(P['upper_'+sd]-self.torso);pol=tor.apply(mix(vec([sign*.73,-.29,.94]),vec([sign*.82,-.24,.57]),ta+ia if sd=='l' else .7*ta))
   return self.solve('upper_'+sd,'lower_'+sd,'grip_'+sd,sh,tor,pt,pol,des)
  # Right tool is shorter than Mara's ground brush. Carry fixed tool with a small diagonal counterbalance.
  rb=P['grip_r']+vec([-1.69,1.12,-1.82])+vec([-.10*w*math.sin(a+.1),.31*w*math.cos(a+.13),1.20*w*math.sin(a+.28)])
  rb+=vec([-.05*idle,.08*idle,.09*idle]);rb+=vec([-.23*ib,.12*ib,-.12*ib])
  right0=torigin+tor.apply(rb-self.torso);q0,_=arm('r',right0,tor);FR=tor*rot(q0['upper_r'])*rot(q0['lower_r'])
  baseR=FR*rot([-12+2.6*w*math.sin(a+.27)-3*ib,3-3*w*math.cos(a+.18),-10-2*ib])
  right0[1]=max(right0[1],1.45-float(np.min(baseR.apply(self.tool_pts)[:,1])))
  # Work-head position lies below/aside face; natural right arm lays the radial spring across the workspace.
  from scipy.spatial.transform import Slerp
  Daxis=tor.apply(unit(vec([.89,.12,-.44])));Rtest=aim(self.axis,Daxis)
  # Orient roll using a stable transverse basis, then actual small twist while palpating.
  # aim from the true original direction, not an assumed global shaft.
  Rtest=SO.from_rotvec(Daxis*math.radians(11*press-19*rebound))*Rtest
  target_tip=torigin+tor.apply(vec([3.05,self.shoulder-4.20,-8.25])-self.torso)
  targetRight=target_tip-Rtest.apply(self.brush_center)
  right=mix(right0,targetRight,ta)+tor.apply(vec([-.92*math.sin(math.pi*ta),0,-1.95*math.sin(math.pi*ta)]))
  R=Slerp([0.,1.],SO.concatenate([baseR,Rtest]))([ta])[0]
  right[1]=max(right[1],.25-float(np.min(R.apply(self.tool_pts)[:,1])))
  rr,e=arm('r',right,R);r.update(rr);errs.append(('arm_r',e))
  RU=tor*rot(rr['upper_r']);RL=RU*rot(rr['lower_r']);RG=RL*rot(rr['grip_r']);right_actual=torigin+tor.apply(P['upper_r']-self.torso)+RU.apply(P['lower_r']-P['upper_r'])+RL.apply(P['grip_r']-P['lower_r'])
  # Left free arm keeps a genuinely different swing than burdened right.
  lb=P['grip_l']+vec([.82,1.05,-1.27])+vec([.08*w*math.cos(a),.33*w*math.cos(a-.13),1.85*w*math.sin(a+.14)])
  lb+=vec([.05*idle,.11*idle,-.05*idle])+vec([1.04*tb,.75*tb,-2.10*tb]);leftbase=torigin+tor.apply(lb-self.torso);left=leftbase.copy()
  q,_=arm('l',left,tor);Lfore=tor*rot(q['upper_l'])*rot(q['lower_l']);LR=Lfore*rot([-5,5,-4])
  # Open visor-side shade: move from forehead-facing palm to actual cap rim above the eyes.
  visor=torigin+tor.apply(P['head']-self.torso)+tor.apply(H.apply(self.visor-P['head']))
  capR=tor*H*rot([0,5,-68])
  from itertools import product
  palm_corners=self.palm_c+vec(list(product([-1,1],repeat=3)))*self.palm_h
  points=capR.apply(self.hand_pts);inward=tor.apply(H.apply(vec([0,0,1.])));capUp=tor.apply(H.apply(vec([0,1,0.])))
  pidx=np.argmax(points@inward);capGrip=visor-inward*.52+capUp*.32-points[pidx]
  left=mix(left,capGrip,ia)+tor.apply(vec([1.10*math.sin(math.pi*ia),.33*math.sin(math.pi*ia),-2.0*math.sin(math.pi*ia)]))
  LR=Slerp([0.,1.],SO.concatenate([LR,capR]))([ia])[0]
  # Test actual spring/ferrule with left working hand; optional one-tine flex uses the real parent pivot.
  local_test=self.brush_contact.copy()
  if 'spring_test' in P:
   SPR=rot([0,0,-8*press-4.5*rebound]);local_test=P['spring_test']-P['grip_r']+SPR.apply(local_test-(P['spring_test']-P['grip_r']));r['spring_test']=[0,0,-8*press-4.5*rebound]
   if self.spring_box:
    B=self.spring_box;pts=local_test+(SPR*rot(B['r'])).apply(vec(list(product([-1,1],repeat=3)))*vec(B['s'])/2);local_test=pts[np.argmax(pts@unit(vec([.88,.48,0])))]
  contact=right_actual+RG.apply(local_test)
  left0=left.copy()
  passout=(hump(t,1.08,1.22,1.29,1.40)+hump(t,3.08,3.20,3.30,3.41)+hump(t,3.38,3.47,3.55,3.69)) if n=='test_brush' else 0.
  for ii in range(10 if hold>.00001 else 0):
   q,_=arm('l',left,tor);Lfore=tor*rot(q['upper_l'])*rot(q['lower_l']);testR=Lfore*rot([-10.,35.,-5.])
   # Use the actual nearest exposed surface of glove, from above/side; left hand stays beyond radial spring.
   corners=testR.apply(self.hand_pts);d=unit(RG.apply(vec([-.88,-.48,0]))) if self.spring_box else unit(tor.apply(vec([-.14,-.82,-.44])));point=corners[np.argmax(corners@d)]
   pt=contact-point-d*.012
   target=mix(left0,pt,hold)-d*(.66*math.sin(math.pi*hold)+.52*passout)+tor.apply(vec([1.34*math.sin(math.pi*hold)+.19*passout,.40*math.sin(math.pi*hold)+.20*passout,-2.35*math.sin(math.pi*hold)-.25*passout]))
   left=mix(left,target,.58)
  if hold>.00001:
   q,_=arm('l',left,tor);Lfore=tor*rot(q['upper_l'])*rot(q['lower_l']);testR=Lfore*rot([-10.,35.,-5.]);LR=Slerp([0.,1.],SO.concatenate([LR,testR]))([hold])[0]
  rr,e=arm('l',left,LR);r.update(rr);errs.append(('arm_l',e))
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
 app=ChimneySweep(json.loads(Path(sys.argv[1]).read_text()));out=app.export();Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print('stride',app.D,'clips',len(out['clips']),'frames',sum(len(c['frames']) for c in out['clips'].values()),'errors',len(app.errors),sorted(app.errors,key=lambda x:-x[2])[:6])
