import sys,json,csv,math,re,numpy as n
from pathlib import Path
from PIL import Image
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3'); p=q/'scratch/marek-R2-native-baseline-20270102'; P=json.loads((p/'runtime/pose.json').read_bytes()); S=json.loads(next((p/'git-exact').rglob('inputs/shape-uv.json')).read_bytes()); B={v['n']:v for v in S['B']}; aw,ah=Image.open(p/'runtime/atlas.png').size
d=q/'evidence'/('Marek-R2-d0e3d0e7-'+sys.argv[1]); fn=int(sys.argv[2]); r=next(v for v in csv.DictReader(open(d/'frames.csv')) if int(v['frame'])==fn); im=Image.open(d/f'{fn:05}.png').convert('RGB'); W,H=im.size
root=n.array([float(r['root_'+u]) for u in 'xyz']); eye=n.array([float(r['cam_'+u]) for u in 'xyz']); unit=lambda a:a/n.linalg.norm(a); ct=(d/'camera.txt').read_text(); yy,pp=[math.radians(float(x)) for x in re.search(r'yaw=([-\d.]+) pitch=([-\d.]+)',ct).groups()]; F=n.array([-math.sin(yy)*math.cos(pp),-math.sin(pp),math.cos(yy)*math.cos(pp)]);X=unit(n.cross(F,[0,1,0]));Y=n.cross(X,F);f=H/(2*math.tan(math.radians(22.5)))
yaw=math.radians(float(r['root_yaw'])); c,s=math.cos(yaw),math.sin(yaw); rot=n.array([[c,0,s],[0,1,0],[-s,0,c]])
T=float(r['clip_sec']); frames=P['clips'][r['clip']]['frames']; ts=n.array([v['t'] for v in frames]); i=int(n.clip(n.searchsorted(ts,T,'right')-1,0,len(ts)-2)); k=n.clip((T-ts[i])/(ts[i+1]-ts[i]),0,1); N=P['bones']; skin=(n.array(frames[i]['skin'])+(n.array(frames[i+1]['skin'])-n.array(frames[i]['skin']))*k).reshape(len(N),3,4)
Q=[]; names=[]
for m in P['parts']:
 for v in m['quads']:
  a=n.array(v); xyz=(a[:,:3]@skin[m['bone'],:,:3].T+skin[m['bone'],:,3])@rot.T+root; uv=a[:,3:5].mean(axis=0)*[aw,ah]; b=B[m['name']]; face=next((k for k,g in b['uv'].items() if g[0]-1<=uv[0]<=g[2]+1 and g[1]-1<=uv[1]<=g[3]+1),'?'); Q.extend([xyz[[0,1,2]],xyz[[0,2,3]]]); names.extend([(m['name'],face)]*2)
Q=n.array(Q); tri=n.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
x0,x1,y0,y1,ss=map(int,sys.argv[3].split(',')); xy=n.array([(x,y) for y in range(y0,y1+1,ss) for x in range(x0,x1+1,ss)]); D=F+(xy[:,0,None]+.5-W/2)/f*X+(H/2-xy[:,1,None]-.5)/f*Y
def ray(Q):
 A=Q[:,0]-eye; U=Q[:,1]-Q[:,0]; V=Q[:,2]-Q[:,0]; C=n.cross(U,V); dd=(C*A).sum(1); uu=(U*U).sum(1);vv=(V*V).sum(1);uv=(U*V).sum(1);det=uu*vv-uv*uv; den=D@C.T; t=n.divide(dd[None,:],den,out=n.ones_like(den)*1e9,where=abs(den)>1e-10); ru=t*(D@U.T)-(A*U).sum(1);rv=t*(D@V.T)-(A*V).sum(1);b=(ru*vv-rv*uv)/det;c=(rv*uu-ru*uv)/det;return n.where((t>0)&(b>=-.00001)&(c>=-.00001)&(b+c<=1.00001),t,1e9).min(1)
base=ray(Q); opts=[('shoe',1.8,1.3,2.2,2.2,0),('shoe',1.85,1.4,2.3,2.3,0),('shoe',1.9,1.6,2.4,2.4,0),('shoe',1.9,1.8,2.4,2.4,0),('shoe',1.85,1.4,2.3,2.3,.12),('shoe',1.9,1.6,2.4,2.4,.15),('shin',1.55,1.4,2.3,2.3,0)]
side='r' if '-r-' in sys.argv[1] else 'l'; xc=-1.82 if side=='r' else 1.82
for b,cy,h,sx,sz,cz in opts:
 z=n.array([[-a,b0,-c] for a in [-sx/2,sx/2] for b0 in [-h/2,h/2] for c in [-sz/2,sz/2]])/16+n.array([-xc,cy,-cz])/16
 t=skin[N.index(b+'_'+side)]; v=(z@t[:,:3].T+t[:,3])@rot.T+root; d=ray(v[tri]); vis=d<base-1e-6; miss=vis&(base>1e8); print((b,cy,h,sx,sz,cz),'visible',int(vis.sum()),'miss fill',int(miss.sum()),'vis bounds',str([xy[vis].min(0).tolist(),xy[vis].max(0).tolist()]) if vis.any() else '-', 'fill coords',xy[miss].tolist()[:20])
