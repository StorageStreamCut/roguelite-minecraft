import sys,json,csv,math,re,numpy as n
from pathlib import Path
from PIL import Image
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3'); p=q/'scratch/marek-R2-native-baseline-20270102'; P=json.loads((p/'runtime/pose.json').read_bytes()); S=json.loads(next((p/'git-exact').rglob('inputs/shape-uv.json')).read_bytes()); B={v['n']:v for v in S['B']}; aw,ah=Image.open(p/'runtime/atlas.png').size
d=q/'evidence'/('Marek-R2-d0e3d0e7-'+sys.argv[1]); fn=int(sys.argv[2]); r=next(v for v in csv.DictReader(open(d/'frames.csv')) if int(v['frame'])==fn); im=Image.open(d/f'{fn:05}.png').convert('RGB'); W,H=im.size
root=n.array([float(r['root_'+u]) for u in 'xyz']); eye=n.array([float(r['cam_'+u]) for u in 'xyz']); unit=lambda a:a/n.linalg.norm(a); ct=(d/'camera.txt').read_text(); yy,pp=[math.radians(float(x)) for x in re.search(r'yaw=([-\d.]+) pitch=([-\d.]+)',ct).groups()]; F=n.array([-math.sin(yy)*math.cos(pp),-math.sin(pp),math.cos(yy)*math.cos(pp)]);X=unit(n.cross(F,[0,1,0]));Y=n.cross(X,F);f=H/(2*math.tan(math.radians(22.5)))
yaw=math.radians(float(r['root_yaw'])); c,s=math.cos(yaw),math.sin(yaw); rot=n.array([[c,0,s],[0,1,0],[-s,0,c]])
T=float(r['clip_sec']); frames=P['clips'][r['clip']]['frames']; ts=n.array([v['t'] for v in frames]); i=int(n.clip(n.searchsorted(ts,T,'right')-1,0,len(ts)-2)); k=n.clip((T-ts[i])/(ts[i+1]-ts[i]),0,1); N=P['bones']; skin=(n.array(frames[i]['skin'])+(n.array(frames[i+1]['skin'])-n.array(frames[i]['skin']))*k).reshape(len(N),3,4)
# exact cuff trial; replace only cuff vertex y position, optionally x/z scale around source box center.
side='l' if 'assess' in sys.argv[1] else 'r'; cuff='lower_'+side+' rolled layered cuff'; linen='lower_'+side+' linen shirt'; x0,x1,y0,y1,ss=map(int,sys.argv[3].split(',')); xy=n.array([(x,y) for y in range(y0,y1+1,ss) for x in range(x0,x1+1,ss)]); D=F+(xy[:,0,None]+.5-W/2)/f*X+(H/2-xy[:,1,None]-.5)/f*Y
def getQ(dy,scale,trim,ls):
 Q=[]; nm=[]
 for m in P['parts']:
  for v in m['quads']:
   a=n.array(v)[:,:3]
   if m['name']==cuff:
    c=n.array(B[cuff]['c'])*[-1,1,-1]/16; t=math.radians(-B[cuff]['r'][2]); R=n.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]]); a=((a-c)@R*[scale,1,scale])@R.T+c; a[:,1]-=dy/16
   if m['name']==linen:
    c=n.array(B[linen]['c'])*[-1,1,-1]/16; a=(a-c)*[ls,1-trim/B[linen]['s'][1],ls]+c; a[:,1]-=trim/32
   xyz=(a@skin[m['bone'],:,:3].T+skin[m['bone'],:,3])@rot.T+root;Q.extend([xyz[[0,1,2]],xyz[[0,2,3]]]);nm.extend([m['name']]*2)
 return n.array(Q),n.array(nm)
def ray(Q):
 A=Q[:,0]-eye;U=Q[:,1]-Q[:,0];V=Q[:,2]-Q[:,0];C=n.cross(U,V); dd=(C*A).sum(1);uu=(U*U).sum(1);vv=(V*V).sum(1);uv=(U*V).sum(1);det=uu*vv-uv*uv;den=D@C.T;t=n.divide(dd[None,:],den,out=n.ones_like(den)*1e9,where=abs(den)>1e-10);ru=t*(D@U.T)-(A*U).sum(1);rv=t*(D@V.T)-(A*V).sum(1);b=(ru*vv-rv*uv)/det;c=(rv*uu-ru*uv)/det;z=n.where((t>0)&(b>=-.00001)&(c>=-.00001)&(b+c<=1.00001),t,1e9);return z.argmin(1),z.min(1)
Q,nm=getQ(0,1,0,1);idx,dep=ray(Q); old=nm[idx];old[dep>1e8]='MISS'; orig=old==cuff;print('original cuff pixels in ROI',int(orig.sum()))
for dy,sc,tr,ls in [(.45,.93,.2,.93),(.5,.92,.25,.92),(.5,.9,.3,.92),(.55,.91,.3,.9),(.6,.91,.3,.9),(.55,.9,.35,.9),(.6,.9,.35,.9),(.6,.9,.4,.9),(.55,.88,.35,.92),(.6,.88,.4,.92),(.6,.88,.4,.9)]:
 Q,nm=getQ(dy,sc,tr,ls); idx,dep=ray(Q); new=nm[idx];new[dep>1e8]='MISS'; rem=orig&(new==cuff);cover=orig&(new!=cuff);print(dy,sc,tr,ls,'cuff left',int(rem.sum()),'new cuff',int(((new==cuff)&~orig).sum()),'old cuff replaced',dict(zip(*n.unique(new[cover],return_counts=True))),'new MISSES',int(((new=='MISS')&(old!='MISS')).sum()))
