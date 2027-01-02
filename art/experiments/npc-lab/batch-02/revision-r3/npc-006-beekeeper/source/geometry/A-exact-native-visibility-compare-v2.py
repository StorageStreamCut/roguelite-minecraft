import sys,json,csv,math,re,numpy as n
from pathlib import Path
from PIL import Image
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3'); p=q/'scratch/ada-R2-native-baseline-20270102'; P=json.loads((p/'runtime/pose.json').read_bytes()); S=json.loads(next((p/'git-exact').rglob('inputs/shape-uv.json')).read_bytes()); B={v['n']:v for v in S['B']}; aw,ah=Image.open(p/'runtime/atlas.png').size
d=q/'evidence'/('Ada-R2-d26ff060-'+sys.argv[1]); fn=int(sys.argv[2]); r=next(v for v in csv.DictReader(open(d/'frames.csv')) if int(v['frame'])==fn); im=Image.open(d/f'{fn:05}.png').convert('RGB'); W,H=im.size
root=n.array([float(r['root_'+u]) for u in 'xyz']); eye=n.array([float(r['cam_'+u]) for u in 'xyz']); unit=lambda a:a/n.linalg.norm(a); ct=(d/'camera.txt').read_text(); yy,pp=[math.radians(float(x)) for x in re.search(r'yaw=([-+\d.eE]+) pitch=([-+\d.eE]+)',ct).groups()]; F=n.array([-math.sin(yy)*math.cos(pp),-math.sin(pp),math.cos(yy)*math.cos(pp)]);X=unit(n.cross(F,[0,1,0]));Y=n.cross(X,F);f=H/(2*math.tan(math.radians(22.5)))
yaw=math.radians(float(r['root_yaw'])); c,s=math.cos(yaw),math.sin(yaw); rot=n.array([[c,0,s],[0,1,0],[-s,0,c]])
T=float(r['clip_sec']); frames=P['clips'][r['clip']]['frames']; ts=n.array([v['t'] for v in frames]); i=int(n.clip(n.searchsorted(ts,T,'right')-1,0,len(ts)-2)); k=n.clip((T-ts[i])/(ts[i+1]-ts[i]),0,1); N=P['bones']; skin=(n.array(frames[i]['skin'])+(n.array(frames[i+1]['skin'])-n.array(frames[i]['skin']))*k).reshape(len(N),3,4)

from scipy.ndimage import binary_propagation
side=sys.argv[4];cuff='waxed_sleeve_'+side;sleeve='sleeve_'+side; bind='sleeve_binding_'+side
x0,x1,y0,y1=map(int,sys.argv[3].split(',')); Xq,Yq=n.meshgrid(n.arange(x0,x1+1),n.arange(y0,y1+1));D=F+(Xq[:,:,None]+.5-W/2)/f*X+(H/2-Yq[:,:,None]-.5)/f*Y
pA=q/'scratch/ada-R3-recovery-20270102/stage-ada-r3-A-b52'; PA=json.loads((pA/'runtime/pose.json').read_bytes()); SA=json.loads((pA/'inputs/shape-uv.json').read_bytes()); BA={v['n']:v for v in SA['B']}
dA=q/'evidence'/('Ada-R3-A-c2ed94b4-'+sys.argv[5]); fnA=int(sys.argv[6]); ra=next(v for v in csv.DictReader(open(dA/'frames.csv')) if int(v['frame'])==fnA); assert r['clip']==ra['clip'] and abs(float(r['clip_sec'])-float(ra['clip_sec']))<1e-6
print('camera/world max delta',max(abs(float(r[k])-float(ra[k])) for k in ('root_x','root_y','root_z','root_yaw','cam_x','cam_y','cam_z')))
assert max(abs(float(r[k])-float(ra[k])) for k in ('root_x','root_y','root_z','root_yaw','cam_x','cam_y','cam_z'))<1e-6 and re.search(r'yaw=([-+\d.eE]+) pitch=([-+\d.eE]+)',(d/'camera.txt').read_text()).groups()==re.search(r'yaw=([-+\d.eE]+) pitch=([-+\d.eE]+)',(dA/'camera.txt').read_text()).groups()
assert PA['clips'][r['clip']]==P['clips'][r['clip']]
def mesh(t):
 Q=[];names=[];pm,bm=(P,B) if t==0 else (PA,BA)
 for m in pm['parts']:
  nm=m['name'];b=bm[nm]
  for v in m['quads']:
   a=n.array(v);xyz=(a[:,:3]@skin[m['bone'],:,:3].T+skin[m['bone'],:,3])@rot.T+root;uv=a[:,3:5].mean(axis=0)*[aw,ah];face=next((k for k,g in b['uv'].items() if g[0]-1<=uv[0]<=g[2]+1 and g[1]-1<=uv[1]<=g[3]+1),'?')
   Q.extend([xyz[[0,1,2]],xyz[[0,2,3]]]);names.extend([(nm,face)]*2)
 return n.array(Q),names
def raster(t):
 Q,names=mesh(t); ids=n.full(Xq.shape,-1);dep=n.full(Xq.shape,1e9); V=Q-eye; z=V@F; sx=W/2+f*(V@X)/z-.5;sy=H/2-f*(V@Y)/z-.5
 for i in range(len(Q)):
  if n.any(z[i]<=0):continue
  xa=max(0,int(n.floor(sx[i].min()))-x0);xb=min(Xq.shape[1],int(n.ceil(sx[i].max()))-x0+1);ya=max(0,int(n.floor(sy[i].min()))-y0);yb=min(Xq.shape[0],int(n.ceil(sy[i].max()))-y0+1)
  if xa>=xb or ya>=yb:continue
  a=V[i,0];u=Q[i,1]-Q[i,0];v=Q[i,2]-Q[i,0]; C=n.cross(u,v); den=D[ya:yb,xa:xb]@C; tt=n.divide(C@a,den,out=n.ones_like(den)*1e9,where=abs(den)>1e-10); R=tt[:,:,None]*D[ya:yb,xa:xb]-a;uu=u@u;vv=v@v;uv=u@v;det=uu*vv-uv*uv;ru=R@u;rv=R@v;bb=(ru*vv-rv*uv)/det;cc=(rv*uu-ru*uv)/det; ok=(tt>0)&(bb>=-.00001)&(cc>=-.00001)&(bb+cc<=1.00001)&(tt<dep[ya:yb,xa:xb]);dep[ya:yb,xa:xb][ok]=tt[ok];ids[ya:yb,xa:xb][ok]=i
 names=n.array(names+[('MISS','')],dtype=object);return names[ids]
old=raster(0);cur=raster(1); oldn=old[:,:,0];nm=cur[:,:,0];fa=cur[:,:,1];oldf=old[:,:,1];miss=nm=='MISS';oldmiss=oldn=='MISS';edge=n.zeros(miss.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True; exterior=binary_propagation(edge&miss,mask=miss);added=miss&~oldmiss;inner=added&~exterior;newbound=(nm==bind)&(oldn!=bind);oldbound=oldn==bind
print('take',d.name,dA.name,'oldBinding',oldbound.sum(),'newBinding',(nm==bind).sum(),'newExposedBinding',newbound.sum(),'from',dict(zip(*n.unique(oldn[newbound],return_counts=True))),'addedMiss',added.sum(),'innerMiss',inner.sum(),'newCoverage',((~miss)&oldmiss).sum())
print('oldWaxed', (oldn==cuff).sum(),'newWaxed',(nm==cuff).sum())
