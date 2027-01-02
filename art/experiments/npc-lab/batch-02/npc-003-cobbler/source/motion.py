exec((__import__('pathlib').Path(__file__).parent/'model.py').read_text())
R=lambda a: RR.from_euler('xyz',a,degrees=True)
deg=lambda q:q.as_euler('xyz',degrees=True).tolist()
def shortest(v):
 a=np.array([0.,-1.,0.]);b=np.array(v)/np.linalg.norm(v);c=np.cross(a,b);n=np.linalg.norm(c);return RR.identity() if n<1e-8 else RR.from_rotvec(c/n*math.atan2(n,np.dot(a,b)))
def sstep(v):v=max(0,min(1,v));return v*v*(3-2*v)
def env(t,a,b,c,d):return sstep((t-a)/(b-a))*(1-sstep((t-c)/(d-c)))
pi=math.pi;D=13.7;ST=.56;durwalk=1.125;clips={'idle':3,'walk':durwalk,'inspect_welt':3.7,'buff_heel':3.6,'start_to_walk':.75,'walk_to_rest':.78}
def travel(n,t):
 if n=='walk':return D*t/durwalk
 if n=='start_to_walk':
  u=t/clips[n];m=D*(.5-ST/2);return m*u**(clips[n]*D/(durwalk*m))
 if n=='walk_to_rest':
  u=t/clips[n];m=D*ST/2;return m*(1-(1-u)**(clips[n]*D/(durwalk*m)))
 return 0
def pose(n,t):
 wi=1 if n=='walk' else sstep(t/clips[n]) if n=='start_to_walk' else 1-sstep(t/clips[n]) if n=='walk_to_rest' else 0
 p=(.5+.5*sstep(t/clips[n])) if n=='start_to_walk' else .5*sstep(t/clips[n]) if n=='walk_to_rest' else travel(n,t)/D; p%=1;a=2*pi*p;ph=t*2*pi/3
 ir=env(t,.1,1,2.52,3.54) if n=='inspect_welt' else 0;wax=env(t,.12,.87,2.78,3.55) if n=='buff_heel' else 0
 pp=np.array([wi*.31*math.sin(a-.55),(-.72+.22*math.cos(2*a+.2))*wi-.10*(ir+wax),0.])
 rot={'torso':[-1.8-1.6*wi-3.5*ir-5*wax,1.8+3.4*wi*math.sin(a)-5*ir+3*wax,-1.2+1.6*wi*math.cos(a)+1.2*ir], 'head':[-1+.65*math.sin(ph)*(1-wi)-13.5*ir-18*wax,-3.2-1.75*wi*math.sin(a)+8*ir+5*wax,1.3+.64*wi*math.cos(a)+2.5*ir]}
 for sd,s in [('r',-1),('l',1)]:
  x=s*1.86;q=(p+(.5 if s>0 else 0))%1;hp=np.array(N['thigh_'+sd]['p'])+pp
  if q<ST:fz=D*(q-ST/2);lf=pt=0
  else:
   u=(q-ST)/(1-ST);fz=D*(ST/2-ST*sstep(u)+(1-ST)*u*(1-u)*(1-2*u));lf=2.03*math.sin(pi*u)**1.5;pt=10*math.sin(2*pi*u)*math.sin(pi*u)
  target=np.array([x+.065*s*wi*max(0,lf),1.45+wi*lf,wi*fz])
  if n in ('start_to_walk','walk_to_rest'):
   u=t/clips[n];sw=sstep((u-.10)/.82);dist=travel(n,t);lead=D*ST/2;trail=D*(.5-ST/2)
   z=dist+(-D*.5*sw if s<0 else 0) if n=='start_to_walk' else dist+(-lead if s<0 else trail-D*.5*sw)
   moving=(s<0) if n=='start_to_walk' else (s>0); lf=1.86*math.sin(pi*sw)**1.35 if moving else 0;target=np.array([x,1.45+lf,z]);pt=0
  dx,dy,dz=target-hp;dy=-dy;phz=math.atan2(dx,dy);yy=math.hypot(dx,dy);ld=min(11.3499,math.hypot(yy,dz));l1=5.8;l2=5.55;al=math.atan2(-dz,yy)+math.acos(np.clip((l1*l1+ld*ld-l2*l2)/(2*l1*ld),-1,1));be=-math.acos(np.clip((ld*ld-l1*l1-l2*l2)/(2*l1*l2),-1,1));r1=RR.from_euler('z',phz)*RR.from_euler('x',al);r2=RR.from_euler('x',be);rot['thigh_'+sd]=deg(r1);rot['shin_'+sd]=deg(r2);rot['shoe_'+sd]=deg((r1*r2).inv()*R([wi*pt,0,0]))
 sw=math.sin(2*pi*(t-.92)/.72)*env(t,.8,1.16,2.52,2.83)
 for sd,s,rs,ai,aw in [('r',-1,[-4.93,13.83,-1.37],[-5.27,14.44,-1.45],[-.96,16.84,-5.36+.65*sw]),('l',1,[4.99,14.24,-1.77],[3.35,19.41,-5.60],[2.5,17.46,-5.13])]:
  sh=np.array(N['upper_'+sd]['p']);ta=np.array(rs)+[.055*s*wi*math.cos(a),.25*wi*(1+math.sin(a)*s),wi*(1.18 if s<0 else .60)*s*math.sin(a+.50)];ta=(1-ir-wax)*ta+ir*np.array(ai)+wax*np.array(aw)
  v=ta-sh;d=min(np.linalg.norm(v),7.365);q=v/np.linalg.norm(v);l1=3.7;l2=3.68;h=(l1*l1+d*d-l2*l2)/(2*d);po=np.array([s*.62,-.13,1.]);po=po-q*np.dot(q,po);po/=np.linalg.norm(po);el=sh+h*q+math.sqrt(max(0,l1*l1-h*h))*po;wu=shortest(el-sh);wl=shortest(sh+d*q-el);rot['upper_'+sd]=deg(wu);rot['lower_'+sd]=deg(wu.inv()*wl)
  wc=R([(-4 if s==1 else -7)+wi*s*3*math.sin(a)-9*ir+(-6 if s==1 else 2)*wax,(8 if s==1 else -16)+(62 if s==1 else -8)*ir+(14 if s==1 else -76)*wax,(4 if s==1 else -5)+(-15 if s==1 else 2)*ir+(-3 if s==1 else -7)*wax]);rot['grip_'+sd]=deg(wl.inv()*wc)
 return {k:[round(float(a),4) for a in v] for k,v in rot.items()},pp.round(4).tolist()
U=lambda s:str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel/npc-lab/003/'+s))
G={k:dict(name=k,origin=j['p'],rotation=[0,0,0],uuid=U(k),export=True,isOpen=False,visibility=True,children=[]) for k,j in N.items()}
for k,j in N.items():
 if j['parent']:G[j['parent']]['children'].append(G[k])
els=[]
for i,b in enumerate(B):
 c=np.array(b['c']);s=np.array(b['s']);uid=U('cube'+str(i));G[b['b']]['children'].append(uid);els.append({'name':b['n'],'uuid':uid,'type':'cube','box_uv':False,'origin':b['c'],'rotation':b['r'],'visibility':True,'from':(c-s/2).round(5).tolist(),'to':(c+s/2).round(5).tolist(),'faces':{f:{'uv':uv,'texture':0} for f,uv in b['uv'].items()}})
A=[]; raw={}
for name,d in clips.items():
 steps=round(d*32);ticks=[d*i/steps for i in range(steps+1)];frames=[pose(name,t) for t in ticks];raw[name]={'duration':d,'frames':[[round(t,7),r,p] for t,(r,p) in zip(ticks,frames)],'travel':round(travel(name,d),5)};aa={}
 for k in list(frames[0][0])+['pelvis']:
  f=[];seq=np.asarray([r[k] if k!='pelvis' else p for r,p in frames]);seq=np.rad2deg(np.unwrap(np.deg2rad(seq),axis=0)) if k!='pelvis' else seq
  for i,(t,v) in enumerate(zip(ticks,seq)):
   f.append({'channel':'rotation' if k!='pelvis' else 'position','data_points':[dict(zip(('x','y','z'),[str(round(float(z),4)) for z in v]))],'uuid':U(f'{name}:{k}:{i}'),'time':round(t,7),'color':-1,'interpolation':'linear'})
  aa[U(k)]={'name':k,'type':'bone','keyframes':f}
 A.append({'name':name,'uuid':U('clip'+name),'loop':'loop' if name in ('idle','walk') else 'once','override':False,'length':d,'snapping':32,'animators':aa,'selected':False})
tex={'name':'cobbler-atlas.png','id':'0','uuid':U('atlas'),'mode':'bitmap','source':'data:image/png;base64,'+base64.b64encode((OUT/'cobbler-atlas.png').read_bytes()).decode()}
bb={'meta':{'format_version':'4.10','model_format':'free','box_uv':False},'name':'Ruta · cobbler of Tidewatch','resolution':{'width':512,'height':512},'elements':els,'outliner':[G['root']],'textures':[tex],'animations':A}
(OUT/'ruta-cobbler.bbmodel').write_text(json.dumps(bb,ensure_ascii=False,separators=(',',':')));(W/'scene-data.json').write_text(json.dumps({'nodes':N,'boxes':B,'clips':raw},separators=(',',':')));print('exported',len(B),len(N),len(A))
