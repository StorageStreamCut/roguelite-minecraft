import sys,json,csv,math,re,numpy as n
from pathlib import Path
from PIL import Image
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3'); p=q/'scratch/ada-R2-native-baseline-20270102'; P=json.loads((p/'runtime/pose.json').read_bytes()); S=json.loads(next((p/'git-exact').rglob('inputs/shape-uv.json')).read_bytes()); B={v['n']:v for v in S['B']}; aw,ah=Image.open(p/'runtime/atlas.png').size
d=q/'evidence'/('Ada-R2-d26ff060-'+sys.argv[1]); fn=int(sys.argv[2]); r=next(v for v in csv.DictReader(open(d/'frames.csv')) if int(v['frame'])==fn); im=Image.open(d/f'{fn:05}.png').convert('RGB'); W,H=im.size
root=n.array([float(r['root_'+u]) for u in 'xyz']); eye=n.array([float(r['cam_'+u]) for u in 'xyz']); unit=lambda a:a/n.linalg.norm(a); ct=(d/'camera.txt').read_text(); yy,pp=[math.radians(float(x)) for x in re.search(r'yaw=([-+\d.eE]+) pitch=([-+\d.eE]+)',ct).groups()]; F=n.array([-math.sin(yy)*math.cos(pp),-math.sin(pp),math.cos(yy)*math.cos(pp)]);X=unit(n.cross(F,[0,1,0]));Y=n.cross(X,F);f=H/(2*math.tan(math.radians(22.5)))
yaw=math.radians(float(r['root_yaw'])); c,s=math.cos(yaw),math.sin(yaw); rot=n.array([[c,0,s],[0,1,0],[-s,0,c]])
T=float(r['clip_sec']); frames=P['clips'][r['clip']]['frames']; ts=n.array([v['t'] for v in frames]); i=int(n.clip(n.searchsorted(ts,T,'right')-1,0,len(ts)-2)); k=n.clip((T-ts[i])/(ts[i+1]-ts[i]),0,1); N=P['bones']; skin=(n.array(frames[i]['skin'])+(n.array(frames[i+1]['skin'])-n.array(frames[i]['skin']))*k).reshape(len(N),3,4)
Q=[]; names=[]
for m in P['parts']:
 for v in m['quads']:
  a=n.array(v); xyz=(a[:,:3]@skin[m['bone'],:,:3].T+skin[m['bone'],:,3])@rot.T+root; uv=a[:,3:5].mean(axis=0)*[aw,ah]; b=B[m['name']]; face=next((k for k,g in b['uv'].items() if g[0]-1<=uv[0]<=g[2]+1 and g[1]-1<=uv[1]<=g[3]+1),'?'); Q.extend([xyz[[0,1,2]],xyz[[0,2,3]]]); names.extend([(m['name'],face)]*2)
Q=n.array(Q); A=Q[:,0]-eye; U=Q[:,1]-Q[:,0]; V=Q[:,2]-Q[:,0]; C=n.cross(U,V); dd=n.einsum('ij,ij->i',C,A); uu=(U*U).sum(axis=1);vv=(V*V).sum(axis=1);uv=(U*V).sum(axis=1); det=uu*vv-uv*uv
def hit(x,y):
 D=F+(x+.5-W/2)/f*X+(H/2-y-.5)/f*Y; den=C@D; t=n.divide(dd,den,out=n.ones_like(dd)*1e9,where=abs(den)>1e-10); R=t[:,None]*D-A; ru=(R*U).sum(axis=1);rv=(R*V).sum(axis=1); b=(ru*vv-rv*uv)/det; c=(rv*uu-ru*uv)/det; t=n.where((t>0)&(b>=-.00001)&(c>=-.00001)&(b+c<=1.00001),t,1e9); z=t.argmin(); nm,fa=names[z]; wp=eye+t[z]*D; mp=next(m for m in P['parts'] if m['name']==nm); sk=skin[mp['bone']]; loc=n.linalg.solve(sk[:,:3],(wp-root)@rot-sk[:,3])*[-16,16,-16]; return (nm,fa,n.round(loc,5)) if t[z]<1e8 else ('MISS','')
for line in sys.argv[3].split(';'):
 x,y=map(int,line.split(',')); print(x,y,im.getpixel((x,y)),*hit(x,y),sep=' | ')
