"""Independent Vesna A actual native telemetry/source bank and real contact verification."""
from pathlib import Path
import numpy as np,csv,json,hashlib,sys
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
S=R/'scratch/vesna-R3-recovery-20270102';stage=S/'stage-vesna-r3-A-b52'
P=json.loads((stage/'runtime/pose.json').read_text());C=json.loads((S/'motion/support-predeclared.json').read_text())
H=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
M=list(P['landmarks']);idx={k:i for i,k in enumerate(M)}
pts=np.array([v['point']+[1.]for v in P['landmarks'].values()]);bi=[v['bone']for v in P['landmarks'].values()]
A='Vesna-R3-A-7ee65658-'
ids={'asset':A[:-1],'source_blend_sha256':P['sourceBlendSHA256'],'motion_sha256':P['motionSHA256'],'pose_sha256':H(stage/'runtime/pose.json'),'atlas_sha256':H(stage/'runtime/atlas.png')}
def arr(rows,keys):return np.array([[float(r[k])for k in keys]for r in rows])
def xyz(rows):return arr(rows,[k+'_'+a for k in M for a in 'xyz']).reshape(-1,len(M),3)
def pred(rows):
 W=np.zeros((len(rows),len(M),3))
 for k in set(r['clip']for r in rows):
  ix=np.array([i for i,r in enumerate(rows)if r['clip']==k]);V=P['clips'][k];F=V['frames']
  t=np.array([x['t']for x in F]);T=arr([rows[i]for i in ix],['clip_sec'])[:,0]
  j=np.clip(np.searchsorted(t,T)-1,0,len(t)-2);u=np.clip((T-t[j])/(t[j+1]-t[j]),0,1)
  mat=np.array([x['skin']for x in F]).reshape(-1,len(P['bones']),3,4)
  mat=mat[j]*(1-u[:,None,None,None])+mat[j+1]*u[:,None,None,None]
  local=np.einsum('fmij,mj->fmi',mat[:,bi],pts)
  root=arr([rows[i]for i in ix],['root_x','root_y','root_z','root_yaw'])
  co=np.cos(np.deg2rad(root[:,3]))[:,None];si=np.sin(np.deg2rad(root[:,3]))[:,None]
  W[ix]=np.stack([local[:,:,0]*co+local[:,:,2]*si,local[:,:,1],-local[:,:,0]*si+local[:,:,2]*co],axis=-1)+root[:,None,:3]
 return W
def corners(W,k):return W[:,[idx[k+'_corner_'+str(i)]for i in range(8)]]
def box(v):
 c=v.mean(1);e=np.stack([v[:,4]-v[:,0],v[:,2]-v[:,0],v[:,1]-v[:,0]],1)/2
 n=np.stack([np.cross(e[:,1],e[:,2]),np.cross(e[:,2],e[:,0]),np.cross(e[:,0],e[:,1])],1)
 return c,e,n
def sat(a,b):
 c,e,n=box(a);d,f,m=box(b);ax=np.concatenate([n,m,np.cross(e[:,:,None,:],f[:,None,:,:]).reshape(len(a),9,3)],1)
 l=np.linalg.norm(ax,axis=2);v=l>1e-10;ax/=np.where(v,l,1)[:,:,None]
 g=np.abs(np.einsum('tai,ti->ta',ax,d-c))-np.abs(np.einsum('tai,tei->tae',ax,e)).sum(2)-np.abs(np.einsum('tai,tei->tae',ax,f)).sum(2);g[~v]=-1e8
 return g.max(1)
bottles=['bottle_foot','bottle_body','bottle_shoulder','bottle_neck','bottle_rim','bottle_east','bottle_west'];pipes=['pipe_wrap','pipe_shaft','pipe_throat','pipe_hot_gather','pipe_hot_collar','pipe_tip_ferrule','pipe_glass_facet']+['mouth_rail_'+str(i)for i in range(4)]
backs=['back_blowpipe','back_mouthpiece_0','back_punty','back_mouthpiece_1'];hair=['hair_bun','hair_crown','hair_side_part','hair_nape','hairpin','hair_bun_fold']
def analyze(d):
 F=list(csv.DictReader((d/'frames.csv').open()));SV=list(csv.DictReader((R/'evidence'/(d.name+'-server.csv')).open()))
 I=json.loads((d/'identity.json').read_text());K=json.loads((d/'capture-metrics.json').read_text())
 assert len(F)>1 and all(len(r)==1163 and all(r[k]==v for k,v in ids.items()) and r['variant']==I['variant']for r in F)
 assert all(all(r[k]==v for k,v in ids.items())and r['variant']==I['variant']for r in SV)
 assert set(r['entity_id']for r in F)==set(r['id']for r in SV) and set(r['epoch']for r in F)==set(r['epoch']for r in SV)
 W=xyz(F);assert np.isfinite(W).all()
 T=arr(F,['source_sec'])[:,0];cs=arr(F,['clip_sec'])[:,0];wall=arr(F,['wall_ms'])[:,0]/1000
 assert (np.diff(T)>0).all()and(np.diff(wall)>0).all()and K['writerErrors']==0
 root=arr(F,['root_x','root_y','root_z','root_yaw']);server=arr(SV,['x','y','z','yaw','sec'])
 err=float(np.abs(W-pred(F)).max());assert err<1e-5
 cl=np.array([r['clip']for r in F]);split=np.r_[0,np.flatnonzero((cl[1:]!=cl[:-1])|(cs[1:]<cs[:-1]))+1,len(F)];windows=[]
 for start,end in zip(split[:-1],split[1:]):
  k=cl[start];dur=P['clips'][k]['duration'];tc=cs[start:end];w=W[start:end]
  for decl in C['windows'].get(k,[]):
   a,b=np.array(decl['normalized'])*dur;ix=(tc>=a-1e-7)&(tc<=b+1e-7)
   if not ix.any():continue
   q=w[ix][:,[idx[x]for x in C['marks'][decl['foot']][decl['kind']]]]
   floor=float(np.abs(q[:,:,1]-91).max());drift=float(np.linalg.norm(q-q[0],axis=2).max());assert floor<=.00125 and drift<=.003125,(d.name,k,decl,floor,drift)
   windows.append(dict(clip=k,foot=decl['foot'],kind=decl['kind'],samples=int(ix.sum()),first=float(tc[ix][0]),last=float(tc[ix][-1]),range=[float(a),float(b)],floor=floor,drift=drift))
 X=lambda k:W[:,idx[k]]
 foot=np.stack([X('welt_bottom_'+f+'_'+str(i))[:,1]-91 for f in ('r','l')for i in range(4)],1)
 gl=np.stack([sat(corners(W,x),corners(W,y))for x in ('left_palm','left_thumb','left_fingers')for y in ('bottle_neck','bottle_rim','bottle_shoulder')]).min(0)
 gr=np.stack([sat(corners(W,x),corners(W,y))for x in ('right_palm','right_thumb','right_glove')for y in ('pipe_wrap','pipe_shaft')]).min(0)
 assert (gl<=0).all() and (gr<=0).all()
 O=dict(frames=len(F),firstSource=float(T[0]),lastSource=float(T[-1]),wallSeconds=float(wall[-1]),maxSourceGap=float(np.diff(T).max()),medianSourceGap=float(np.median(np.diff(T))),speed=float(I['speed']),variant=I['variant'],maxLandmarkAbsError=err,rootDelta=(root[-1]-root[0]).tolist(),serverDelta=(server[-1]-server[0]).tolist(),cameraDelta=(arr(F,['cam_x','cam_y','cam_z'])[-1]-arr(F,['cam_x','cam_y','cam_z'])[0]).tolist(),minFloor=float(foot.min()),maxLowestSupport=float(foot.min(1).max()),windows=windows,gripOverlapSamples=[int((gl<=0).sum()),int((gr<=0).sum())],maxGripSignedSATGap=[float(gl.max()),float(gr.max())])
 O['pipeMinimumFloor']=min(float(corners(W,x)[:,:,1].min()-91)for x in pipes);assert O['pipeMinimumFloor']>0
 O['glassHeadMin']=float(np.stack([sat(corners(W,x),corners(W,y))for x in bottles for y in ('face','nose')]).min());assert O['glassHeadMin']>0
 O['backTubeHairMin']=float(np.stack([sat(corners(W,x),corners(W,y))for x in backs for y in hair]).min());assert O['backTubeHairMin']>0
 O['pipeNonRimHeadMin']=float(np.stack([sat(corners(W,x),corners(W,y))for x in pipes if not x.startswith('mouth_rail')for y in ('face','nose')]).min());assert O['pipeNonRimHeadMin']>0
 O['pipeRimNoseMin']=float(np.stack([sat(corners(W,'mouth_rail_'+str(i)),corners(W,'nose'))for i in range(4)]).min());assert O['pipeRimNoseMin']>0
 ra=X('mouthpiece_forward_1D')-X('open_mouthpiece');ra/=np.linalg.norm(ra,axis=1)[:,None];la=X('lips_forward_1D')-X('lips');la/=np.linalg.norm(la,axis=1)[:,None];dot=(ra*la).sum(1);gap=np.linalg.norm(X('open_mouthpiece')-X('lips'),axis=1)
 rails=np.concatenate([corners(W,'mouth_rail_'+str(i))for i in range(4)],1);plane=np.einsum('tmi,ti->tm',rails-X('lips')[:,None],la).min(1)
 for k in ('contact','breath','roll'):
  a,b=C['blow'][k];v=(cl=='blow_test')&(cs>=a-1e-8)&(cs<=b+1e-8)
  if v.any():
   O[k]=[int(v.sum()),float(gap[v].min()),float(gap[v].max()),float(dot[v].max()),float(plane[v].min()),float(plane[v].max())]
   assert gap[v].max()<=C['blow']['maxOpeningToLipsBlocks'] and dot[v].max()<=C['blow']['maximumNormalDot'] and plane[v].min()>=-C['blow']['maxShallowRimFacePlanePenetrationBlocks'] and plane[v].max()<=C['blow']['maximumRimPlaneGapBlocks']
 if 'path-' in d.name and 'feet-' not in d.name:
  assert abs(O['rootDelta'][2]-2.352)<.00001 and abs(abs(O['rootDelta'][3])-82)<.00001 and max(abs(x)for x in O['cameraDelta'])<1e-9
  O['serverPhase']={}
  for k,a,b in [('start',1.45,2.4),('walk',2.4,6),('stop',6,7.05),('turn',7.05,9.25)]:
   ar=server[np.flatnonzero((server[:,4]>=a-1e-6)&(server[:,4]<=b+1e-6))];sec,ix=np.unique(ar[:,4],return_index=True);ar=ar[ix];v=np.diff(ar[:,2])/np.diff(sec)
   O['serverPhase'][k]={'samples':len(ar),'secRange':[float(sec[0]),float(sec[-1])],'distance':float(ar[-1,2]-ar[0,2]),'velocityFirst':float(v[0]),'velocityLast':float(v[-1]),'velocityMax':float(v.max())}
 return O
if __name__=='__main__':
 root=R/'evidence';names=sorted(d for d in root.glob(A+'*')if d.is_dir()and('1x' in d.name or '025x' in d.name)and(d/'frames.csv').exists())
 results={}
 for d in names:
  o=analyze(d);results[d.name]=o;print(d.name,o['frames'],o['maxLandmarkAbsError'],o['rootDelta'],o.get('contact'),flush=True)
 if len(sys.argv)>1:
  assert len(results)==15,len(results)
  out=Path(sys.argv[1]);assert not out.exists();out.write_text(json.dumps({'scope':'native actual CSV independent parity, stance, double grip, pipe floor/head and actual hole/rail face contact','poseSHA256':ids['pose_sha256'],'results':results},indent=2),'utf8');print('SHA256',H(out),flush=True)
