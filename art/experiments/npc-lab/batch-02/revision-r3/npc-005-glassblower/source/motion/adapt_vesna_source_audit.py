from pathlib import Path
import ast
D=Path(__file__).resolve().parent
src=D.parents[1]/'marek-R3-recovery-20270102'/'motion'/'audit_marek_support_work_edge.py'
b=src.read_text('utf8').replace('LAB-004','LAB-005').replace('actual optical/cork/grip landmarks','actual glass/pipe/grip clearance landmarks').replace('support-predeclared-edge.json','support-predeclared.json').replace('len(M)>=223','len(M)>=379')
a=b.index('def top_contact(');z=b.index('R={}\n',a)
b=b[:a]+"""BOTTLE=('bottle_foot','bottle_body','bottle_shoulder','bottle_neck','bottle_rim','bottle_east','bottle_west')
HAIR=('hair_bun','hair_crown','hair_side_part','hair_nape','hairpin','hair_bun_fold')
BACK=('back_blowpipe','back_mouthpiece_0','back_punty','back_mouthpiece_1')
PIPE=('pipe_wrap','pipe_shaft','pipe_throat','pipe_hot_gather','pipe_hot_collar','pipe_tip_ferrule','pipe_glass_facet')
RAILS=tuple('mouth_rail_'+str(i) for i in range(4))
def pair_min(p,A,B):
 return np.stack([sat_many(corners_many(p,a),corners_many(p,b)) for a in A for b in B]).min(axis=0)
def summary(v):return {'sampleCount':len(v),'minSignedSeparation':float(v.min()),'maxSignedSeparation':float(v.max()),'intersectingSamples':int((v< -1e-6).sum())}
def window_summary(p,t,a,b):
 v=(t>=a-1e-8)&(t<=b+1e-8);assert v.any()
 openp=p[:,index('open_mouthpiece')];lip=p[:,index('lips')]
 axis=p[:,index('mouthpiece_forward_1D')]-openp;axis/=np.linalg.norm(axis,axis=1)[:,None]
 out=p[:,index('lips_forward_1D')]-lip;out/=np.linalg.norm(out,axis=1)[:,None]
 delta=np.linalg.norm(openp-lip,axis=1);dot=(axis*out).sum(axis=1)
 rails=np.concatenate([corners_many(p,r)[:,[2,3,6,7],:] for r in RAILS],axis=1)
 hole=rails.mean(axis=1);holeError=np.linalg.norm(hole-openp,axis=1)
 plane=np.einsum('nki,ni->nk',rails-lip[:,None,:],out).min(axis=1)
 return {'samples':int(v.sum()),'openingToLipMin':float(delta[v].min()),'openingToLipMax':float(delta[v].max()),'axisDotMin':float(dot[v].min()),'axisDotMax':float(dot[v].max()),'actualRailTopCenterErrorMax':float(holeError[v].max()),'closestRailRimPlaneMin':float(plane[v].min()),'closestRailRimPlaneMax':float(plane[v].max()),'passes':bool(delta[v].max()<=C['blow']['maxOpeningToLipsBlocks'] and dot[v].max()<=C['blow']['maximumNormalDot'] and plane[v].min()>=-C['blow']['maxShallowRimFacePlanePenetrationBlocks'] and plane[v].max()<=C['blow']['maximumRimPlaneGapBlocks'])}
"""+b[z:]
a=b.index(' grip=np.stack');z=b.index('\nbad=[',a)
b=b[:a]+""" L=pair_min(m,('left_palm','left_thumb','left_fingers'),('bottle_neck','bottle_rim'))
 G=pair_min(m,('right_palm','right_thumb','right_glove'),('pipe_wrap',))
 glassHead=pair_min(m,BOTTLE,('face','nose')+HAIR)
 backHair=pair_min(m,BACK,HAIR)
 pipeHead=pair_min(m,PIPE,('face','nose')+HAIR)
 railsNose=pair_min(m,RAILS,('nose',)+HAIR)
 pipeFloor=np.concatenate([corners_many(m,k) for k in PIPE+RAILS],axis=1)[:,:,1].min(axis=1)
 R[n]=dict(samples=len(ts),allMarksFinite=True,maxPairedJointPivotMismatch=float(max(paired)),minSoleY=float(min(np.min(floor[0]),np.min(floor[1]))),maxLowestSupportY=float(np.max(np.minimum(floor[0],floor[1]))),rootStart=rr[0].tolist(),rootEnd=rr[-1].tolist(),windows=W,actualHeldVesselGripSAT=summary(L),actualRightGlovePipeWrapSAT=summary(G),actualBottleHeadClearance=summary(glassHead),actualBackTubesHairClearance=summary(backHair),actualPipeNonMouthHeadClearance=summary(pipeHead),actualMouthRailsNoseHairClearance=summary(railsNose),actualPipeMinimumVertexYBlocks=float(pipeFloor.min()))
 if n=='inspect_glass':
  R[n]['heldGlassFocus']={}
  for k in ('primary','secondary'):
   a,b=C['inspect'][k];v=(ts>=a-1e-8)&(ts<=b+1e-8);R[n]['heldGlassFocus'][k]=summary(glassHead[v])
 if n=='blow_test':
  R[n]['mouthpieceContact']={k:window_summary(m,ts,*C['blow'][k]) for k in ('contact','breath','roll')}
"""+b[z:]
a=b.index('out.write_text(')
b=b[:a]+"""out.write_text(json.dumps(result,indent=2),'utf8')
print(json.dumps({k:v for k,v in result.items() if k!='clips'}));print(json.dumps({n:{k:v for k,v in rr.items() if k not in ('windows',)} for n,rr in R.items()}));print('SHA256',sha(out))
"""
ast.parse(b);(D/'audit_vesna_support_work.py').write_text(b,'utf8')
