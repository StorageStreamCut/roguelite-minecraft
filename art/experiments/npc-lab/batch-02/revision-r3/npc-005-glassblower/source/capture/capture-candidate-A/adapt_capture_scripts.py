from pathlib import Path
import ast
D=Path(__file__).resolve().parent
P=D.parents[2]/'marek-R3-recovery-20270102'/'motion'/'capture-candidate-A'
src=(P/'audit_native_motion.py').read_text('utf8')
src=src.replace('support-predeclared-edge.json','support-predeclared.json').replace("('start',1.7,2.75),('walk',2.75,6.8),('brake',6.8,7.85),('turn',7.85,10)","('start',1.45,2.4),('walk',2.4,6),('brake',6,7.05),('turn',7.05,9.25)")
a=src.index('  grip=np.stack');z=src.index("  d['root']",a)
block="""  BOTTLE=('bottle_foot','bottle_body','bottle_shoulder','bottle_neck','bottle_rim','bottle_east','bottle_west')
  HAIR=('hair_bun','hair_crown','hair_side_part','hair_nape','hairpin','hair_bun_fold')
  BACK=('back_blowpipe','back_mouthpiece_0','back_punty','back_mouthpiece_1')
  PIPE=('pipe_wrap','pipe_shaft','pipe_throat','pipe_hot_gather','pipe_hot_collar','pipe_tip_ferrule','pipe_glass_facet')
  RAILS=tuple('mouth_rail_'+str(i) for i in range(4))
  cache={}
  def mesh(name):
   if name not in cache:cache[name]=corners(name)
   return cache[name]
  def pair_min(A,B):
   return np.stack([sat_many(mesh(a),mesh(b)) for a in A for b in B]).min(axis=0)
  def summary(v):return {'sampleCount':len(v),'minSignedSeparation':float(v.min()),'maxSignedSeparation':float(v.max()),'intersectingSamples':int((v< -1e-6).sum())}
  L=pair_min(('left_palm','left_thumb','left_fingers'),('bottle_neck','bottle_rim'));G=pair_min(('right_palm','right_thumb','right_glove'),('pipe_wrap',))
  glassHead=pair_min(BOTTLE,('face','nose')+HAIR);backHair=pair_min(BACK,HAIR);pipeHead=pair_min(PIPE,('face','nose')+HAIR);railsNose=pair_min(RAILS,('nose',)+HAIR)
  pipeFloor=np.concatenate([mesh(k) for k in PIPE+RAILS],axis=1)[:,:,1].min(axis=1)-91
  d['actualHeldVesselGripSAT']=summary(L);d['actualRightGlovePipeWrapSAT']=summary(G);d['actualBottleHeadClearance']=summary(glassHead);d['actualBackTubesHairClearance']=summary(backHair);d['actualPipeNonMouthHeadClearance']=summary(pipeHead);d['actualMouthRailsNoseHairClearance']=summary(railsNose);d['actualPipeMinimumVertexYBlocks']=float(pipeFloor.min())
  tm=np.array([float(f['clip_sec']) for f in fs]);af=np.array([f['clip']=='inspect_glass' for f in fs]);bf=np.array([f['clip']=='blow_test' for f in fs])
  if af.any():
   d['heldGlassFocus']={}
   for k in ('primary','secondary'):
    a0,b0=C['inspect'][k];valid=af&(tm>=a0-1e-8)&(tm<=b0+1e-8)
    if valid.any():d['heldGlassFocus'][k]=summary(glassHead[valid])
  if bf.any():
   openp=xyz('open_mouthpiece');lip=xyz('lips');axis=xyz('mouthpiece_forward_1D')-openp;axis/=np.linalg.norm(axis,axis=1)[:,None];outward=xyz('lips_forward_1D')-lip;outward/=np.linalg.norm(outward,axis=1)[:,None]
   delta=np.linalg.norm(openp-lip,axis=1);dot=(axis*outward).sum(axis=1);rails=np.concatenate([mesh(k)[:,[2,3,6,7],:] for k in RAILS],axis=1);holeError=np.linalg.norm(rails.mean(axis=1)-openp,axis=1)
   plane=np.einsum('nki,ni->nk',rails-lip[:,None,:],outward).min(axis=1)
   d['mouthpieceContact']={}
   for k in ('contact','breath','roll'):
    a0,b0=C['blow'][k];valid=bf&(tm>=a0-1e-8)&(tm<=b0+1e-8)
    if valid.any():d['mouthpieceContact'][k]={'sampleCount':int(valid.sum()),'openingToLipMin':float(delta[valid].min()),'openingToLipMax':float(delta[valid].max()),'axisDotMin':float(dot[valid].min()),'axisDotMax':float(dot[valid].max()),'actualRailTopCenterErrorMax':float(holeError[valid].max()),'closestRailRimPlaneMin':float(plane[valid].min()),'closestRailRimPlaneMax':float(plane[valid].max()),'passes':bool(delta[valid].max()<=C['blow']['maxOpeningToLipsBlocks'] and dot[valid].max()<=C['blow']['maximumNormalDot'] and plane[valid].min()>=-C['blow']['maxShallowRimFacePlanePenetrationBlocks'] and plane[valid].max()<=C['blow']['maximumRimPlaneGapBlocks'])}
"""
src=src[:a]+block+src[z:]
src=src.replace("'optical',vv.get('optical'),'cork',vv.get('actualThumbCork1TopContact')","'glass',vv.get('heldGlassFocus'),'pipe',vv.get('mouthpieceContact')")
for name in ('audit_native_motion.py','audit_native_target.py'):
 b=src if 'motion' in name else src.replace('native-motion-audit.json','native-target-audit.json');ast.parse(b);(D/name).write_text(b,'utf8')
print('Prepared native actual support, both grips, vessel/head/back tubes/hot distal, hollow opening/axis/rim plane audits. No launch.')
