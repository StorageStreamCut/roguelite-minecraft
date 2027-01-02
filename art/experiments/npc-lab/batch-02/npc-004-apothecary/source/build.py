from paint import *
def r(x):return RR.from_euler('xyz',x,degrees=True)
def e(r):return list(r.as_euler('xyz',degrees=True))
def rot(direction):
 x,y,z=direction/np.linalg.norm(direction);return r([degrees(math.asin(max(-1,min(1,-z)))),0,degrees(atan2(x,-y))])
def smooth(t):return max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
def mix(a,b,u):return np.array(a)*(1-u)+np.array(b)*u
def getpose(name,t):
 D={k:np.zeros(3) for k in bones};pos={k:np.zeros(3) for k in bones}
 L1,L2=6,5.35;arm1,arm2=4.6,4.15;cycle=1.28;step=7.65;ph=t/cycle; S=2*pi*ph
 walk=name in ('walk','arrival');sniff=name=='assess_specimen';idles=sin(S) if name=='walk' else sin(2*pi*t/3.2)
 sn=(smooth(t/.94)*(1-smooth((t-2.27)/1.01))) if sniff else 0
 look=sn*(.88+.12*sin(2*pi*t/1.94))
 if name=='walk':
  rootz=0.;spd=2*step/cycle;px=.37*sin(2*pi*(ph+.016));dy=-.90+.19*cos(2*pi*(2*ph+.10));targets=[]
  for j in (0,1):
   q=(ph+j*.5)%1; dur=.59;length=2*step*dur
   if q<dur:
    u=q/dur;z0=-length/2+2*step*q;h=0;tw=6*(1-smooth(u/.15))-12*smooth((u-.77)/.23)
   else:
    u=(q-dur)/(1-dur);h=1.88*sin(pi*u)**1.5;z0=length/2-2*step*(smooth(u)*.88+u*.12)*dur;tw=-12*(1-smooth(u/.50))+6*smooth((u-.56)/.42)
   targets.append((z0,h,tw))
  moving=1
 elif name=='arrival':
  tt=max(0,min(5,(t-.38)/.62));idx=min(4,int(tt));u=tt-idx;eu=smooth(u);world=[0.,0.]
  for k in range(idx):world[k%2]=-min(k+1,4)*step
  end=-min(idx+1,4)*step;start=world[idx%2];world[idx%2]=(1-eu)*start+eu*end
  rootz=sum(world)/2;pos['root'][2]=rootz;S=2*pi*(idx*.5+u*.5);moving=smooth(tt/.65)*smooth((5-tt)/.65)
  px=.36*(-1 if idx%2 else 1)*sin(pi*u);dy=-.12-.72*moving+.11*cos(2*pi*u)*moving
  targets=[(world[j]-rootz,1.65*sin(pi*u)**1.6 if j==idx%2 else 0,5*sin(2*pi*u) if j==idx%2 else 0) for j in (0,1)]
 else:rootz=0;px=.05*idles+.16*sn;dy=-.12+.035*idles-.23*sn;moving=0;targets=[(0,0,0),(0,0,0)]
 pos['pelvis']=np.array([px,dy,0])
 for j,(side,s) in enumerate([('r',-1),('l',1)]):
  z0,lift,pitch=targets[j];th=radians(pitch);contact=1.565 if pitch>=0 else -2.585;ankleY=1.65*cos(th)+contact*sin(th)+lift;z0+=contact*(1-cos(th))+1.65*sin(th)
  dx=-px;hy=13+dy-ankleY;v=sqrt(hy*hy+dx*dx);dist=min(sqrt(v*v+z0*z0),L1+L2-.0001)
  a=atan2(-z0,v)+acos(np.clip((L1*L1+dist*dist-L2*L2)/(2*L1*dist),-1,1));b=-acos(np.clip((dist*dist-L1*L1-L2*L2)/(2*L1*L2),-1,1))
  D['thigh_'+side]=np.array([degrees(a),0,degrees(atan2(dx,hy))]);D['shin_'+side]=np.array([degrees(b),0,0]);D['shoe_'+side]=np.array(e((r(D['thigh_'+side])*r(D['shin_'+side])).inv()*r([pitch,0,0])))
 D['torso']=np.array([-2.8-1.6*sn+.6*idles+moving*1.3*cos(2*S),1.2*idles+4*moving*sin(S)-8*look,-.7+1.6*moving*sin(S)+2.4*sn])
 D['head']=np.array([1.2+.65*idles-13.8*look,-2.8+2.6*idles-17*look-1.6*moving*sin(S),1.3+2.4*sn])
 for side,s in [('r',-1),('l',1)]:
  shoulder=np.array(bones['upper_'+side]['origin']);moving_z=1.7*moving*cos(S+.12)*s
  if s==1:dest=mix([5.98,14.05,-3.07+moving_z*.54],[3.25,22.64,-5.62],sn);pole=mix([1.3,0,1.9],[2.6,0,1.25],sn);wrist=[-5-8*sn,-8+12*sn,-6+19*sn]
  else:dest=mix([-5.82,13.41,-1.14+moving_z],[-4.34,15.46,-3.68],sn*.7);pole=[-1.10,-.5,1.95];wrist=[-1,2,-1]
  dest=np.array(dest);delta=dest-shoulder;dist=np.linalg.norm(delta);direction=delta/dist;dist=min(dist,arm1+arm2-.00002);pd=np.array(pole)-direction*np.dot(pole,direction);pd=pd/np.linalg.norm(pd)
  proj=(arm1**2-arm2**2+dist**2)/(2*dist);elbow=shoulder+direction*proj+pd*sqrt(max(.0000001,arm1**2-proj**2))
  R1=rot(elbow-shoulder);R2=rot(shoulder+direction*dist-elbow);D['upper_'+side]=np.array(e(R1));D['lower_'+side]=np.array(e(R1.inv()*R2));D['grip_'+side]=np.array(e(R2.inv()*r(wrist)))
 return D,pos
clips={'idle':3.2,'walk':1.28,'assess_specimen':3.40,'arrival':3.92}
dmeta={'id':'lastcitadel:npc/lab/apothecary','schema':1,'units':16,'facing':'-Z','atlas':[width,height],'bones':bones,'parts':parts,'clips':{}}
for name,dur in clips.items():
 samples=[];N=round(dur*25)
 for i in range(N+1):
  t=dur*i/N; D,T=getpose(name,t)
  if name=='walk' and i==N:D,T=getpose(name,0)
  samples.append({'t':round(t,6),'r':{k:[round(float(a),4) for a in v] for k,v in D.items() if np.linalg.norm(v)>.0001},'p':{k:[round(float(a),5) for a in v] for k,v in T.items() if np.linalg.norm(v)>.0001}})
 dmeta['clips'][name]=dict(duration=dur,loop=name in ('walk','idle'),samples=samples)
tree={k:{'name':k,'origin':v['origin'],'uuid':uid('node/'+k),'rotation':[0,0,0],'children':[],'export':True,'visibility':True,'isOpen':False} for k,v in bones.items()}
for k,v in bones.items():
 if v['parent']:tree[v['parent']]['children'].append(tree[k])
elems=[]
for i,p in enumerate(parts):
 id=uid('cuboid/'+str(i));tree[p['b']]['children'].append(id);c=np.array(p['c']);s=np.array(p['s'])
 elems.append(dict(name=p['n'],uuid=id,type='cube',box_uv=False,origin=list(c),rotation=p['r'],visibility=True,**{'from':list(c-s/2),'to':list(c+s/2)},faces={n:{'uv':uv,'texture':0} for n,uv in p['uv'].items()}))
anims=[]
for name,cl in dmeta['clips'].items():
 anim={}
 for k in bones:
  keys=[]
  for ch,letter in [('rotation','r'),('position','p')]:
   arr=[sm[letter].get(k,[0,0,0]) for sm in cl['samples']]
   if not any(a!=[0,0,0] for a in arr):continue
   for idx,frame in enumerate(cl['samples']):
    v=arr[idx];v=[-v[0],-v[1],v[2]] if letter=='r' else [-v[0],v[1],v[2]]
    keys.append(dict(channel=ch,data_points=[dict(zip("xyz",[str(round(float(x),4)) for x in v]))],uuid=uid(f"{name}/{k}/{ch}/{idx}"),time=frame['t'],color=-1,interpolation='linear'))
  if keys:anim[uid('node/'+k)]=dict(name=k,type='bone',keyframes=keys)
 anims.append(dict(uuid=uid('clip/'+name),name=name,loop='loop' if cl['loop'] else 'once',override=False,length=cl['duration'],snapping=25,selected=name=='idle',animators=anim))
bb=dict(meta=dict(format_version='4.10',model_format='free',box_uv=False),name='Marek · field apothecary',resolution=dict(width=width,height=height),elements=elems,outliner=[tree['root']],textures=[{'name':'apothecary-atlas.png','uuid':uid('atlas'),'id':'0','particle':True,'visible':True,'mode':'bitmap','saved':False,'source':'data:image/png;base64,'+base64.b64encode((OUT/'apothecary-atlas.png').read_bytes()).decode()}],animations=anims)
json.dump(bb,open(OUT/'apothecary.bbmodel','w'),separators=(',',':'),ensure_ascii=False)
json.dump(dmeta,open(W/'scene.json','w'),separators=(',',':'),ensure_ascii=False)
nodes={k:dict(parent=v['parent'],offset=list(np.array(v['origin'])-np.array(bones[v['parent']]['origin'] if v['parent'] else [0,0,0])),boxes=[]) for k,v in bones.items()}
for p in parts:nodes[p['b']]['boxes'].append(dict(name=p['n'],center=list(np.array(p['c'])-np.array(bones[p['b']]['origin'])),size=p['s'],rotation=p['r'],uv=p['uv']))
json.dump(dict(id=dmeta['id'],units=16,texture='apothecary-atlas.png',atlas=dmeta['atlas'],nodes=nodes,poses={'neutral':{},'presentation':dmeta['clips']['idle']['samples'][0]['r']}),open(OUT/'lab-004.geometry.json','w'),default=float,separators=(',',':'))
json.dump(dict(schema=1,coordinateSystem='Y up, -Z forward, degrees Rz Ry Rx, scale 1/16',rig='humanoid_v1 + pelvis/toe/heel/sole; see README',figureId=dmeta['id'],clips=dmeta['clips']),open(OUT/'lab-004.motion.json','w'),separators=(',',':'))
print(len(parts),'cuboids',len(bones),'joints',atlas.size,'clips',[(n,len(c['samples'])) for n,c in dmeta['clips'].items()])
