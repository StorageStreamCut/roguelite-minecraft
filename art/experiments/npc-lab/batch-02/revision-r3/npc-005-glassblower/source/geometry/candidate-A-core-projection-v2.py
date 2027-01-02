import sys,json,csv,math,re,numpy as n
from pathlib import Path
from PIL import Image
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3'); p=q/'scratch/vesna-R2-native-baseline-20270102'; P=json.loads((p/'runtime/pose.json').read_bytes()); S=json.loads(next((p/'git-exact').rglob('inputs/shape-uv.json')).read_bytes()); B={v['n']:v for v in S['B']}; aw,ah=Image.open(p/'runtime/atlas.png').size
d=q/'evidence'/('Vesna-R2-5d0da9de-'+sys.argv[1]); fn=int(sys.argv[2]); r=next(v for v in csv.DictReader(open(d/'frames.csv')) if int(v['frame'])==fn); im=Image.open(d/f'{fn:05}.png').convert('RGB'); W,H=im.size
root=n.array([float(r['root_'+u]) for u in 'xyz']); eye=n.array([float(r['cam_'+u]) for u in 'xyz']); unit=lambda a:a/n.linalg.norm(a); ct=(d/'camera.txt').read_text(); yy,pp=[math.radians(float(x)) for x in re.search(r'yaw=([-+\d.eE]+) pitch=([-+\d.eE]+)',ct).groups()]; F=n.array([-math.sin(yy)*math.cos(pp),-math.sin(pp),math.cos(yy)*math.cos(pp)]);X=unit(n.cross(F,[0,1,0]));Y=n.cross(X,F);f=H/(2*math.tan(math.radians(22.5)))
yaw=math.radians(float(r['root_yaw'])); c,s=math.cos(yaw),math.sin(yaw); rot=n.array([[c,0,s],[0,1,0],[-s,0,c]])
T=float(r['clip_sec']); frames=P['clips'][r['clip']]['frames']; ts=n.array([v['t'] for v in frames]); i=int(n.clip(n.searchsorted(ts,T,'right')-1,0,len(ts)-2)); k=n.clip((T-ts[i])/(ts[i+1]-ts[i]),0,1); N=P['bones']; skin=(n.array(frames[i]['skin'])+(n.array(frames[i+1]['skin'])-n.array(frames[i]['skin']))*k).reshape(len(N),3,4)

from scipy.ndimage import binary_propagation
side=sys.argv[4]; cuff='rolled_linen_cuff' if side=='l' else 'upper_r rolled_linen_cuff'; seam='seam_on_cuff' if side=='l' else 'upper_r seam_on_cuff'; fore='forearm' if side=='l' else 'lower_r forearm'; sleeve='rolled_work_sleeve' if side=='l' else 'upper_r rolled_work_sleeve'
x0,x1,y0,y1=map(int,sys.argv[3].split(',')); Xq,Yq=n.meshgrid(n.arange(x0,x1+1),n.arange(y0,y1+1));D=F+(Xq[:,:,None]+.5-W/2)/f*X+(H/2-Yq[:,:,None]-.5)/f*Y
def mesh(t):
 dy,sy,sc,tr,st,ch=t; Q=[]; names=[]
 for m in P['parts']:
  nm=m['name'];b=B[nm]
  for v in m['quads']:
   a=n.array(v); xyz=a[:,:3].copy();c0=n.array(b['c'])*[-1,1,-1]/16
   if nm==cuff:
    xyz=(xyz-c0)*[sc,sy,sc]+c0;xyz[:,1]+=dy/16
   if nm==sleeve:
    xyz=(xyz-c0)*[1,1-st/b['s'][1],1]+c0;xyz[:,1]+=st/32
   if nm==seam:
    xyz=(xyz-c0)*[sc,1,1]+c0;xyz[:,1]+=(dy+(1-sy)*B[cuff]['s'][1]/2)/16
    xyz[:,2]+=(-1)*(1-sc)*B[cuff]['s'][2]/32
   if nm==fore:
    xyz=(xyz-c0)*[1,1-tr/b['s'][1],1]+c0;xyz[:,1]-=tr/32
   xyz=(xyz@skin[m['bone'],:,:3].T+skin[m['bone'],:,3])@rot.T+root;uv=a[:,3:5].mean(axis=0)*[aw,ah];face=next((k for k,g in b['uv'].items() if g[0]-1<=uv[0]<=g[2]+1 and g[1]-1<=uv[1]<=g[3]+1),'?')
   Q.extend([xyz[[0,1,2]],xyz[[0,2,3]]]);names.extend([(nm,face)]*2)
 if ch:
  from itertools import product
  c=n.array(S['N']['lower_'+side]['p'])*[-1,1,-1]/16; half=n.array([1.7,ch,1.9])/32
  verts=n.array(list(product((-1,1),repeat=3)))*half+c; bi=N.index('upper_'+side); xyz=(verts@skin[bi,:,:3].T+skin[bi,:,3])@rot.T+root
  for f0 in ([0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]):
   a=xyz[list(f0)];Q.extend([a[[0,1,2]],a[[0,2,3]]]);names.extend([('elbow inner bridge '+side,'core')]*2)
 return n.array(Q),names
def raster(t):
 Q,names=mesh(t); ids=n.full(Xq.shape,-1);dep=n.full(Xq.shape,1e9); V=Q-eye; z=V@F; sx=W/2+f*(V@X)/z-.5;sy=H/2-f*(V@Y)/z-.5
 for i in range(len(Q)):
  if n.any(z[i]<=0):continue
  xa=max(0,int(n.floor(sx[i].min()))-x0);xb=min(Xq.shape[1],int(n.ceil(sx[i].max()))-x0+1);ya=max(0,int(n.floor(sy[i].min()))-y0);yb=min(Xq.shape[0],int(n.ceil(sy[i].max()))-y0+1)
  if xa>=xb or ya>=yb:continue
  a=V[i,0];u=Q[i,1]-Q[i,0];v=Q[i,2]-Q[i,0]; C=n.cross(u,v); den=D[ya:yb,xa:xb]@C; tt=n.divide(C@a,den,out=n.ones_like(den)*1e9,where=abs(den)>1e-10); R=tt[:,:,None]*D[ya:yb,xa:xb]-a;uu=u@u;vv=v@v;uv=u@v;det=uu*vv-uv*uv;ru=R@u;rv=R@v;bb=(ru*vv-rv*uv)/det;cc=(rv*uu-ru*uv)/det; ok=(tt>0)&(bb>=-.00001)&(cc>=-.00001)&(bb+cc<=1.00001)&(tt<dep[ya:yb,xa:xb]);dep[ya:yb,xa:xb][ok]=tt[ok];ids[ya:yb,xa:xb][ok]=i
 names=n.array(names+[('MISS','')],dtype=object);return names[ids]
base=raster((0,1,1,0,0,0)); old=raster((.20,.80,.76,0,.8,0)); oldn=base[:,:,0]; oldf=base[:,:,1]; oldmiss=oldn=='MISS'; olddown=(oldn==cuff)&(oldf=='down'); orig=n.array(im.crop((x0,y0,x1+1,y1+1))).copy(); 
trials=[(.20,.80,.76,0,.8,0),(.20,.80,.76,0,.8,1.0),(.20,.80,.76,0,.8,1.2)]
out=Image.new('RGB',(3*(orig.shape[1]+4),((len(trials)+2)//3)*(orig.shape[0]+22)),'#111111');from PIL import ImageDraw; draw=ImageDraw.Draw(out)
for i,t in enumerate(trials):
 cur=raster(t); nm=cur[:,:,0];fa=cur[:,:,1];miss=nm=='MISS';edge=n.zeros(miss.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True; exterior=binary_propagation(edge&miss,mask=miss);added=miss&~oldmiss;inner=added&~exterior;newdown=(nm==cuff)&(fa=='down');replaced=olddown&~newdown; newpix=(nm!=oldn)|(fa!=oldf);palette={'elbow inner bridge '+side:(140,130,111),cuff:(170,157,127),fore:(184,127,95),seam:(67,52,70),sleeve:(36,59,68),'MISS':(255,60,30)};img=orig.copy()
 for k,rgb in palette.items():img[newpix&(nm==k)]=rgb
 img[newpix&~n.isin(nm,list(palette))]=(110,90,74)
 im2=Image.fromarray(img);x=(i%3)*(orig.shape[1]+4);y=(i//3)*(orig.shape[0]+22);out.paste(im2,(x,y+20));draw.text((x+1,y+2),str(t),fill='white')
 print(t,'outsideR2',int(((nm!='MISS')&(base[:,:,0]=='MISS')).sum()),'coreOutsideR2',int(((nm=='elbow inner bridge '+side)&(base[:,:,0]=='MISS')).sum()),'coreVisible',int((nm=='elbow inner bridge '+side).sum()),'addedSilhouette',int(((nm!='MISS')&oldmiss).sum()),'tealWedge',int(((nm==sleeve)&(Xq>=420)&(Xq<=465)&(Yq>=414)&(Yq<=438)).sum()),'cuffDown',newdown.sum(),'cuffAll',(nm==cuff).sum(),'forearm',(nm==fore).sum(),'oldDownRep',dict(zip(*n.unique(nm[replaced],return_counts=True))),'newMiss',added.sum(),'inner',inner.sum())
outpath=Path(sys.argv[5]); assert not outpath.exists();out.save(outpath)
